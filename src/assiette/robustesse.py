"""La conclusion survit-elle à d'autres choix, tout aussi défendables ?"""

from __future__ import annotations

import numpy as np
import pandas as pd

from . import analyse, config, features


def mortalite(p: pd.DataFrame, causes=("toutes causes", "cardiovasculaire", "accident")) -> pd.DataFrame:
    """Le modèle principal refait de onze façons, sur les mêmes issues."""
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
        "sans les deux premières années de suivi": (x, p["mois"] > 24, True),
        "sans maladie déclarée au départ": (x, sain, True),
        "deux jours de rappel seulement": (x, p["deux_jours"], True),
        "jamais fumeurs": (x.drop(columns=["fumeur", "ancien_fumeur"]),
                           (p["fumeur"] == 0) & (p["ancien_fumeur"] == 0), True),
        "50 ans et plus": (x, p["age"] >= 50, True),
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
            m = analyse.mortalite(p[garde], xv[garde], cause, plan=plan)
            for a in ("rouge", "charcuterie"):
                lignes.append({"variante": nom, "cause": cause, "aliment": a, **m.rapport(a)})
    return pd.DataFrame(lignes)


def densite(sr: pd.DataFrame, tirages: int = 400) -> pd.DataFrame:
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


def injection(p: pd.DataFrame, effets=(1.0, 1.10, 1.3, 1.6, 2.0), repetitions: int = 12,
              graine: int = config.GRAINE) -> pd.DataFrame:
    """Si la viande rouge avait vraiment cet effet, l'enquête le verrait-elle ?

    On garde les vraies personnes, on tire leur consommation habituelle (inconnue) autour de ce
    qu'elles ont déclaré, et on simule des décès avec un effet choisi. L'estimation retrouvée
    mesure ce que l'erreur de déclaration efface.
    """
    rng = np.random.default_rng(graine)
    lam = analyse.attenuation(p, "rouge")
    dose = (p["rouge"] / config.PORTION_ROUGE).to_numpy()
    # Régression vers la moyenne : l'habitude la plus probable sachant deux jours de rappel.
    residu = np.sqrt(lam * (1 - lam)) * dose.std()
    x = pd.DataFrame({"rouge": dose, "femme": p["femme"]})
    age = p["age"].to_numpy(float)
    lignes = []
    for effet in effets:
        for r in range(repetitions):
            habitude = dose.mean() + lam * (dose - dose.mean()) + rng.normal(0, residu, len(dose))
            # Loi de Gompertz : le risque de décès double tous les huit ans environ.
            b, a = 0.087, 6e-5
            h = a * np.exp(b * age + np.log(effet) * habitude)
            duree = np.log1p(-np.log(rng.random(len(age))) * b / h) / b * 12
            sortie = np.minimum(duree, p["mois"])
            m = analyse.cox.ajuster(x, age * 12, age * 12 + np.maximum(sortie, 0.01), duree <= p["mois"].to_numpy())
            v = m.rapport("rouge")
            lignes.append({"effet_reel": effet, "rr": v["rr"], "detecte": v["bas"] > 1, "deces": v["evenements"]})
    return (pd.DataFrame(lignes).groupby("effet_reel")
            .agg(rr_retrouve=("rr", "mean"), part_detectee=("detecte", "mean"), deces=("deces", "mean")).reset_index())
