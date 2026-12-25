"""La conclusion survit-elle à d'autres choix, tout aussi défendables ?"""

from __future__ import annotations

from concurrent.futures import ProcessPoolExecutor

import numpy as np
import pandas as pd
from scipy.stats import binomtest

from . import analyse, config, features


def mortalite(p: pd.DataFrame, causes=("toutes causes", "cœur", "cardiovasculaire", "accident")) -> pd.DataFrame:
    """Le modèle principal refait de douze façons, sur les mêmes issues."""
    x = analyse.exposition(p).join(analyse.covariables(p))
    base = analyse.covariables(p)
    sain = (p["maladie_cardiaque"] == 0) & (p["cancer_ancien"] == 0) & (p["diabete"] == 0)
    absolu = p.assign(rouge=p["rouge"] * p["kcal"] / config.KCAL_REFERENCE,
                      charcuterie=p["charcuterie"] * p["kcal"] / config.KCAL_REFERENCE)
    plafond = p.assign(**{c: p[c].clip(upper=p[c].quantile(0.99)) for c in ("rouge", "charcuterie")})
    tout = pd.Series(True, index=p.index)
    variantes = {
        "modèle principal": (x, tout, True),
        "sans pondération ni plan de sondage": (x, tout, False),
        "sans les deux premières années de suivi": (x, tout, True),
        "sans maladie déclarée au départ": (x, sain, True),
        "deux jours de rappel seulement": (x, p["deux_jours"], True),
        "jamais fumeurs": (x.drop(columns=["fumeur", "ancien_fumeur"]),
                           (p["fumeur"] == 0) & (p["ancien_fumeur"] == 0), True),
        "50 ans et plus": (x, p["age"] >= 50, True),
        # L'enquête code « 80 » toute personne de 80 ans et plus : leur âge exact est inconnu.
        "sans les 80 ans et plus": (x, p["age"] < 80, True),
        "grammes bruts, sans rapporter à l'énergie": (analyse.exposition(absolu).join(base), tout, True),
        "consommations extrêmes ramenées au 99ᵉ centile": (analyse.exposition(plafond).join(base), tout, True),
        "sans ajuster sur le reste de l'assiette": (
            analyse.exposition(p).join(analyse.covariables(p, "+ tabac, alcool, activité")), tout, True),
        "avec corpulence et maladies": (
            analyse.exposition(p).join(analyse.covariables(p, "+ corpulence et maladies")), tout, True),
    }
    lignes = []
    for nom, (xv, garde, plan) in variantes.items():
        for cause in causes:
            m = analyse.mortalite(p[garde], xv[garde], cause, plan=plan,
                                   delai=24 if "deux premières" in nom else 0)
            for a in ("rouge", "charcuterie"):
                lignes.append({"variante": nom, "cause": cause, "aliment": a, **m.rapport(a)})
    return pd.DataFrame(lignes)


def densite(sr: pd.DataFrame, tirages: int = 1000) -> pd.DataFrame:
    """L'écart entre aliments bruts et transformés, selon la façon de le mesurer."""
    t = features.aliments(sr)
    propres = [n for n in features.NOMS_NUTRIMENTS if n not in features.ENRICHIS]
    sans_plafond = t.copy()
    part = t[features.NOMS_NUTRIMENTS].astype(float).div(t["energie"], axis=0) * 100 / pd.Series(features.REFERENCES)
    sans_plafond["densite_kcal"] = 100 * part.mean(axis=1)
    mediane = t.assign(densite_kcal=100 * part.median(axis=1))
    jus = t["description"].str.contains("juice", case=False) & ~t["description"].str.contains("sweetened|added", case=False)
    farine = t["description"].str.contains("rice, white|flour, white|pasta", case=False)
    nova = t.assign(niveau=t["niveau"].where(~(jus | farine), features.BRUT))
    variantes = {
        "mesure principale (pour 100 kcal)": (t, "densite_kcal"), "pour 100 g": (t, "densite_g"),
        "minéraux jamais ajoutés seulement": (t, "densite_propre"),
        "sans les aliments enrichis": (t[~t["enrichi"]], "densite_kcal"),
        "sans plafond à 100 %": (sans_plafond, "densite_kcal"),
        "nutriment médian au lieu du moyen": (mediane, "densite_kcal"),
        "farine, riz blanc et jus classés bruts (NOVA)": (nova, "densite_kcal"),
        "sans les légumes": (t[t["famille"] != "Légumes"], "densite_kcal"),
        "sans les viandes": (t[t["famille"] != "Viandes"], "densite_kcal"),
    }
    return pd.concat([analyse.ecart_transformation(d, m, tirages).assign(variante=nom)
                      for nom, (d, m) in variantes.items()], ignore_index=True)


def _simuler(p, x, dose, attendue, lam, effet, graine) -> tuple[float, bool, int]:
    rng = np.random.default_rng(graine)
    # Régression vers la moyenne des gens comparables : l'habitude la plus probable sachant deux jours de rappel.
    ecart = dose - attendue
    habitude = attendue + lam * ecart + rng.normal(0, np.sqrt(lam * (1 - lam)) * ecart.std(), len(dose))
    age = p["age"].to_numpy(float)
    b, a = 0.087, 6e-5         # loi de Gompertz : le risque de décès double tous les huit ans environ
    duree = np.log1p(-np.log(rng.random(len(age))) * b / (a * np.exp(b * age + np.log(effet) * habitude))) / b * 12
    simule = p.assign(deces=(duree <= p["mois"]).astype(int), mois=np.maximum(np.minimum(duree, p["mois"]), 0.01))
    v = analyse.mortalite(simule, x).rapport("rouge")
    return v["rr"], v["bas"] > 1, v["evenements"]


def injection(p: pd.DataFrame, effets=(1.0, 1.10, 1.3, 1.6, 2.0), repetitions: int = 12,
              graine: int = config.GRAINE, processus: int | None = None) -> pd.DataFrame:
    """Si la viande rouge avait vraiment cet effet, l'enquête le verrait-elle ?

    On garde les vraies personnes, on tire leur consommation habituelle (inconnue) autour de ce
    qu'elles ont déclaré, et on simule des décès avec un effet choisi. Le modèle ajusté est le modèle
    principal, avec poids, grappes et covariables : sans eux, l'erreur serait sous-estimée et la
    puissance surestimée. « bas » et « haut » donnent l'incertitude due au nombre de simulations.
    """
    x = analyse.exposition(p).join(analyse.covariables(p))
    dose, avec_age = (p["rouge"] / config.PORTION_ROUGE).to_numpy(), analyse.covariables(p).join(p["age"])
    lam = analyse.attenuation(p, "rouge", avec_age)
    z = np.column_stack([np.ones(len(p)), avec_age.to_numpy(float)])
    attendue = z @ np.linalg.lstsq(z, dose, rcond=None)[0]
    lignes = []
    with ProcessPoolExecutor(processus) as pool:
        for i, effet in enumerate(effets):
            taches = [pool.submit(_simuler, p, x, dose, attendue, lam, effet, (graine, i, r)) for r in range(repetitions)]
            rr, vu, deces = (np.array(v) for v in zip(*(t.result() for t in taches)))
            ic = binomtest(int(vu.sum()), repetitions).proportion_ci(method="wilson")
            lignes.append({"effet_reel": effet, "rr_retrouve": rr.mean(), "part_detectee": vu.mean(), "bas": ic.low,
                           "haut": ic.high, "deces": deces.mean(), "simulations": repetitions})
    return pd.DataFrame(lignes)
