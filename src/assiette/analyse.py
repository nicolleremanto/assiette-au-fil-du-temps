"""Les quatre analyses : régime, micronutriments, viande rouge et mortalité, discours."""

from __future__ import annotations

import numpy as np
import pandas as pd
from scipy.stats import pearsonr

from . import config, cox, features

# --- 1. Le régime depuis 1961 -----------------------------------------------------------------


def familles(regime: pd.DataFrame, lieu: str) -> pd.DataFrame:
    """kcal par personne et par jour, familles en colonnes, années en lignes."""
    t = regime[regime["lieu"] == lieu].pivot_table(index="annee", columns="poste", values="valeur")
    return pd.DataFrame({f: t.reindex(columns=p).sum(axis=1) for f, p in config.FAMILLES.items()})


def bilan_regime(regime: pd.DataFrame, fenetre: int = 3) -> pd.DataFrame:
    """Début et fin de période, en moyenne sur trois ans pour amortir les à-coups annuels."""
    lignes = []
    for lieu in config.PAYS:
        f = familles(regime, lieu)
        a, b = f.iloc[:fenetre].mean(), f.iloc[-fenetre:].mean()
        for nom in f:
            lignes.append({"lieu": lieu, "famille": nom, "kcal_avant": a[nom], "kcal_apres": b[nom],
                           "part_avant": 100 * a[nom] / a.sum(), "part_apres": 100 * b[nom] / b.sum(),
                           "de": int(f.index[0]), "a": int(f.index[-1])})
    return pd.DataFrame(lignes)


def viande_par_an(viande: pd.DataFrame, lieu: str) -> pd.DataFrame:
    """kg par personne et par an : viande rouge (bœuf, porc, ovins) et volaille."""
    t = viande[viande["lieu"] == lieu].pivot_table(index="annee", columns="poste", values="valeur")
    return pd.DataFrame({"boeuf": t["Beef and buffalo"], "porc": t["Pigmeat"], "ovins": t["Sheep and goat"],
                         "volaille": t["Poultry"],
                         "rouge": t[["Beef and buffalo", "Pigmeat", "Sheep and goat"]].sum(axis=1)})


# --- 2. Micronutriments -----------------------------------------------------------------------


def _par_denree(t: pd.DataFrame, mesure: str) -> pd.DataFrame:
    """Une ligne par denrée et niveau : 1 700 découpes de viande ne doivent pas peser 1 700 fois."""
    return t.groupby(["famille", "niveau", "denree"], observed=True)[mesure].median().reset_index()


def par_famille(t: pd.DataFrame, mesure: str = "densite_kcal", minimum: int = 8) -> pd.DataFrame:
    d = _par_denree(t, mesure)
    g = d.groupby(["famille", "niveau"])[mesure].agg(["median", "size"]).reset_index()
    return g[g["size"] >= minimum]


def ecart_transformation(t: pd.DataFrame, mesure: str = "densite_kcal", tirages: int = 1000,
                         graine: int = config.GRAINE) -> pd.DataFrame:
    """Écart de densité avec le peu transformé, à famille égale (effets fixes, en log).

    Comparer toutes les denrées en vrac comparerait surtout des légumes à des biscuits. On
    rééchantillonne les denrées pour l'intervalle.
    """
    d = _par_denree(t, mesure)
    d = d[d[mesure] > 0]
    # Seules les familles présentes à plusieurs niveaux renseignent la comparaison.
    d = d[d.groupby("famille")["niveau"].transform("nunique") > 1]
    y = np.log(d[mesure].to_numpy())
    fam = pd.get_dummies(d["famille"]).to_numpy(float)
    niv = np.column_stack([d["niveau"] == n for n in features.NIVEAUX[1:]]).astype(float)
    x = np.column_stack([niv, fam])
    rng = np.random.default_rng(graine)

    def estimer(i):
        return np.linalg.lstsq(x[i], y[i], rcond=None)[0][:2]
    b = estimer(np.arange(len(y)))
    boot = np.array([estimer(rng.integers(0, len(y), len(y))) for _ in range(tirages)])
    bas, haut = np.quantile(boot, [0.025, 0.975], axis=0)
    return pd.DataFrame({"niveau": features.NIVEAUX[1:], "ecart_pct": 100 * (np.exp(b) - 1),
                         "bas": 100 * (np.exp(bas) - 1), "haut": 100 * (np.exp(haut) - 1), "denrees": len(d)})


def pertes_par_nutriment(paires: pd.DataFrame) -> pd.DataFrame:
    """Teneur après / avant, par nutriment, médiane des paires sans enrichissement."""
    p = paires[paires["procede"] != "raffinage puis enrichissement"]
    r = p[[f"ratio_{n}" for n in features.NOMS_NUTRIMENTS]]
    return pd.DataFrame({"nutriment": features.NOMS_NUTRIMENTS, "ratio": r.median().to_numpy(),
                         "part_en_baisse": (r < 1).sum().to_numpy() / r.notna().sum().to_numpy(),
                         "paires": r.notna().sum().to_numpy()}).sort_values("ratio", ignore_index=True)


def bilan_evolution(evo: pd.DataFrame, colonne: str = "ratio", tirages: int = 2000,
                    graine: int = config.GRAINE) -> pd.DataFrame:
    """Ratio médian 2018 / 1997 des seules teneurs réanalysées, rééchantillonné par aliment."""
    rng = np.random.default_rng(graine)
    lignes = []
    for nom, g in evo.groupby("nutriment"):
        r = g.loc[~g["inchange"], colonne].dropna().to_numpy()
        if len(r) < 10:
            continue
        boot = np.median(r[rng.integers(0, len(r), (tirages, len(r)))], axis=1)
        lignes.append({"nutriment": nom, "aliments": len(g), "inchanges": float(g["inchange"].mean()),
                       "reanalyses": len(r), "ratio": float(np.median(r)),
                       "bas": np.quantile(boot, 0.025), "haut": np.quantile(boot, 0.975)})
    return pd.DataFrame(lignes).sort_values("ratio", ignore_index=True)


# --- 3. Viande rouge et mortalité ---------------------------------------------------------------

BLOCS = {
    "âge, sexe, énergie": ["femme", "kcal_e", "cycle_e"],
    "+ milieu social": ["origine_1", "origine_2", "origine_4", "origine_5", "etudes_1", "etudes_2", "etudes_3",
                        "etudes_4", "revenu", "revenu_manquant"],
    "+ tabac, alcool, activité": ["fumeur", "ancien_fumeur", "alcool_l", "actif"],
    "+ reste de l'assiette": ["f_total_e", "v_total_e", "g_whole_e", "add_sugars_e", "noix"],
    "+ corpulence et maladies": ["imc", "imc2", "diabete", "hypertension", "maladie_cardiaque", "cancer_ancien"],
}
COMPLET = "+ reste de l'assiette"     # modèle principal : le dernier bloc contient des effets
#                                       possibles de l'alimentation, l'ajouter masquerait sa voie


def covariables(p: pd.DataFrame, jusqua: str = COMPLET) -> pd.DataFrame:
    x = pd.DataFrame(index=p.index)
    prepare = p.assign(kcal_e=p["kcal"] / 1000, cycle_e=(p["cycle"] - 2011) / 2, alcool_l=np.log1p(p["alcool_g"]),
                       imc2=((p["imc"] - 28) / 10) ** 2,
                       **{f"origine_{k}": (p["origine"] == k).astype(int) for k in (1, 2, 4, 5)},
                       **{f"etudes_{k}": (p["etudes"] == k).astype(int) for k in (1, 2, 3, 4)})
    for nom, colonnes in BLOCS.items():
        x[colonnes] = prepare[colonnes]
        if nom == jusqua:
            return x
    raise KeyError(jusqua)


def comparable(p: pd.DataFrame, cause: str) -> pd.Series:
    """Les personnes dont le fichier public dirait qu'elles sont mortes de cette cause."""
    codes = config.CAUSES[cause]
    if codes is None or set(codes) <= config.CODES_TOUS_CYCLES:
        return pd.Series(True, index=p.index)
    return p["cycle"] <= config.DERNIER_CYCLE_DETAILLE


def evenement(p: pd.DataFrame, cause: str) -> pd.Series:
    """Décès par cette cause. Refuse les cycles où elle n'est pas codée, au lieu d'y compter zéro."""
    if not comparable(p, cause).all():
        raise ValueError(f"« {cause} » n'est pas codée après le cycle {config.DERNIER_CYCLE_DETAILLE} : "
                         "restreindre la population avec comparable()")
    codes = config.CAUSES[cause]
    return (p["deces"] == 1) & (True if codes is None else p["cause"].isin(codes))


def exposition(p: pd.DataFrame) -> pd.DataFrame:
    """Par 100 g/j de viande rouge et 50 g/j de charcuterie, pour 2 000 kcal."""
    return pd.DataFrame({"rouge": p["rouge"] / config.PORTION_ROUGE,
                         "charcuterie": p["charcuterie"] / config.PORTION_CHARCUTERIE})


def mortalite(p: pd.DataFrame, x: pd.DataFrame, cause: str = "toutes causes", plan: bool = True,
              delai: float = 0) -> cox.Ajustement:
    """Modèle de Cox sur l'échelle de l'âge, limité aux cycles où la cause est codée.

    « delai » écarte les premiers mois de suivi : seuls les survivants restent, et ils n'entrent dans
    l'ensemble à risque qu'après ce délai. Les y laisser dès l'examen leur prêterait un temps où, par
    construction, ils ne pouvaient pas mourir.
    """
    garde = comparable(p, cause) & (p["mois"] > delai)
    p, x = p[garde], x[garde]
    age = p["age"] * 12
    return cox.ajuster(x, age + delai, age + p["mois"], evenement(p, cause),
                       **({"poids": p["poids"], "strates": p["strate"], "grappes": p["grappe"]} if plan else {}))


def ajustements_progressifs(p: pd.DataFrame, causes=("toutes causes", "cardiovasculaire", "cancer")) -> pd.DataFrame:
    lignes = []
    for cause in causes:
        for bloc in BLOCS:
            m = mortalite(p, exposition(p).join(covariables(p, bloc)), cause)
            lignes += [{"cause": cause, "modele": bloc, "aliment": a, **m.rapport(a)} for a in ("rouge", "charcuterie")]
    return pd.DataFrame(lignes)


def temoins(p: pd.DataFrame) -> pd.DataFrame:
    """Témoins : le tabac (effet connu, doit ressortir) et les accidents (la viande n'y peut rien)."""
    lignes = []
    for cause in config.CAUSES:
        m = mortalite(p, exposition(p).join(covariables(p)), cause)
        lignes += [{"cause": cause, "variable": v, **m.rapport(v)} for v in ("rouge", "charcuterie", "fumeur")]
    return pd.DataFrame(lignes)


def attenuation(p: pd.DataFrame, colonne: str, x: pd.DataFrame | None = None) -> float:
    """Part de la variance d'une moyenne de deux jours qui reflète l'habitude, non le menu du jour.

    Un seul repas de la veille décrit mal ce qu'on mange d'ordinaire. Si l'erreur est aléatoire,
    un effet réel β n'apparaît dans les données que sous la forme λβ. Dans un modèle ajusté, c'est la
    part *à covariables égales* qui compte (x) : l'ajustement retire du signal, pas du bruit.
    """
    j = p[[f"{colonne}_j1", f"{colonne}_j2"]].replace([np.inf, -np.inf], np.nan).dropna()
    if x is not None:
        z = np.column_stack([np.ones(len(j)), x.loc[j.index].to_numpy(float)])
        j = j - z @ np.linalg.lstsq(z, j.to_numpy(), rcond=None)[0]
    entre = np.cov(j.to_numpy().T)[0, 1]
    dedans = np.var(j.iloc[:, 0] - j.iloc[:, 1], ddof=1) / 2
    return float(entre / (entre + dedans / 2))


def puissance(erreur: float, lam: float = 1.0) -> float:
    """Plus petit rapport de risque réel détectable huit fois sur dix (test à 5 %)."""
    return float(np.exp((1.96 + 0.8416) * erreur / lam))


REMPLACANTS = {"volaille": "volaille", "poisson_g": "poisson", "legumineuses": "légumineuses", "noix": "noix"}


def substitutions(p: pd.DataFrame, cause: str = "toutes causes") -> pd.DataFrame:
    """Remplacer 50 g de viande rouge par autant d'équivalents d'un autre aliment, à énergie égale.

    L'USDA compte en « équivalents » de 28 g de viande : 28 g de volaille ou de poisson, un quart
    de tasse de légumineuses cuites, 14 g de noix. L'échange se fait donc portion pour portion.
    """
    autres = list(REMPLACANTS)
    x = (p[["rouge", "charcuterie", *autres]] / 50).join(covariables(p).drop(columns="noix"))
    m = mortalite(p, x, cause)
    return pd.DataFrame([{"cause": cause, "remplacant": REMPLACANTS[a], **m.contraste(a, "rouge")} for a in autres])


def profil(p: pd.DataFrame, groupes: int = 4) -> pd.DataFrame:
    """Qui mange beaucoup de viande rouge ? Moyennes pondérées, standardisées sur l'âge et le sexe."""
    q = np.where(p["rouge"] == 0, 0, 1 + pd.qcut(p["rouge"].where(p["rouge"] > 0), groupes - 1, labels=False))
    q = pd.Series(q.astype(int), index=p.index)
    classe = pd.cut(p["age"], [0, 30, 40, 50, 60, 70, 120], labels=False).astype(str) + p["femme"].astype(str)
    cible = p["poids"].groupby(classe).sum()
    w = p["poids"] * classe.map(cible) / p["poids"].groupby([classe, q]).transform("sum")
    variables = {"fumeur": 100, "actif": 100, "etudes_sup": 100, "imc": 1, "fibres_g_e": 1, "satures_pct": 1,
                 "revenu": 1, "f_total_e": 1}
    d = p.assign(etudes_sup=(p["etudes"] == 5).astype(int))
    t = pd.DataFrame({v: (d[v] * w).groupby(q).sum() / w.groupby(q).sum() * k for v, k in variables.items()})
    t["rouge"] = (p["rouge"] * w).groupby(q).sum() / w.groupby(q).sum()
    t["effectif"] = q.value_counts()
    return t.rename_axis("groupe").reset_index()


def satures(p: pd.DataFrame) -> dict:
    """Graisses saturées, par tranche de 5 % de l'énergie : cholestérol sanguin et mortalité."""
    s = pd.DataFrame({"satures": p["satures_pct"] / 5})
    x = s.join(covariables(p))
    ok = p["cholesterol"].notna() & (p["hypolipemiant"] == 0)
    b, e = cox.regression(p.loc[ok, "cholesterol"], x[ok].join(p.loc[ok, ["age", "imc"]]), p.loc[ok, "poids"],
                          p.loc[ok, "strate"], p.loc[ok, "grappe"])
    return {"cholesterol_mg_dl": float(b["satures"]), "erreur": float(e["satures"]), "effectif": int(ok.sum()),
            **{c: mortalite(p, x, c).rapport("satures") for c in ("toutes causes", "cardiovasculaire")}}


# Besoin moyen estimé (National Academies), adultes : (femmes, hommes).
BESOINS = {"fer_mg": (8.1, 6.0), "zinc_mg": (6.8, 9.4), "b12_ug": (2.0, 2.0)}
ALIMENTS_ECHANGE = {
    "viande rouge": "Beef, ground, 80% lean meat / 20% fat, patty, cooked, broiled",
    "volaille": "Chicken, broilers or fryers, breast, meat only, cooked, roasted",
    "poisson": "Fish, salmon, Atlantic, wild, cooked, dry heat",
    "légumineuses": "Lentils, mature seeds, cooked, boiled, without salt",
}
# Autres représentants des mêmes rayons : le résultat dépend du morceau et du poisson choisis.
ALIMENTS_MAIGRES = ALIMENTS_ECHANGE | {
    "viande rouge": "Beef, ground, 95% lean meat / 5% fat, patty, cooked, broiled",
    "poisson": "Fish, cod, Atlantic, cooked, dry heat",
}


def compositions(sr: pd.DataFrame, choix: dict | None = None) -> pd.DataFrame:
    """Teneurs pour 100 g des aliments échangés dans la simulation."""
    colonnes = {"energie": "kcal", "proteines": "proteines_g", "satures": "satures_g", "fer": "fer_mg",
                "zinc": "zinc_mg", "vitamine B12": "b12_ug", "fibres": "fibres_g"}
    t = pd.DataFrame({k: features._trouver(sr, v)[list(colonnes)] for k, v in (choix or ALIMENTS_ECHANGE).items()}).T
    return t.rename(columns=colonnes).astype(float).rename_axis("aliment").reset_index()


def echange(p: pd.DataFrame, compo: pd.DataFrame, part: float = 0.5) -> pd.DataFrame:
    """Et si l'on remplaçait la moitié de la viande rouge, gramme pour gramme ? (femmes de 20 à 50 ans)"""
    c = compo.set_index("aliment")
    f = p[(p["femme"] == 1) & p["age"].between(20, 50) & p["deux_jours"]]
    w = f["poids"] / f["poids"].sum()
    grammes = f["rouge"] * f["kcal"] / config.KCAL_REFERENCE * part / 100

    def situation(nom, delta):
        ligne = {"scenario": nom}
        kcal = f["kcal"] + grammes * delta["kcal"]
        sat = f["satures_g"] + grammes * delta["satures_g"]
        ligne["satures_pct"] = float((w * 900 * sat / kcal).sum())
        ligne["satures_sup_10"] = float((w * (900 * sat / kcal > 10)).sum())
        for n, (besoin, _) in BESOINS.items():
            v = f[n] + grammes * delta[n]
            ligne[n], ligne[f"{n}_sous_besoin"] = float((w * v).sum()), float((w * (v < besoin)).sum())
        ligne["fibres_g"] = float((w * (f["fibres_g"] + grammes * delta["fibres_g"])).sum())
        return ligne

    lignes = [situation("régime actuel", c.loc["viande rouge"] * 0)]
    lignes += [situation(a, c.loc[a] - c.loc["viande rouge"]) for a in c.index if a != "viande rouge"]
    lignes.append(situation("rien à la place", -c.loc["viande rouge"]))
    return pd.DataFrame(lignes).assign(effectif=len(f), grammes_retires=float((w * grammes * 100).sum()))


def hemoglobine(p: pd.DataFrame) -> dict:
    """Écart d'hémoglobine par 100 g/j de viande rouge, femmes de 20 à 50 ans."""
    f = p[(p["femme"] == 1) & p["age"].between(20, 50) & p["hemoglobine"].notna()]
    x = exposition(f).join(covariables(f).drop(columns="femme")).join(f["age"])
    b, e = cox.regression(f["hemoglobine"], x, f["poids"], f["strate"], f["grappe"])
    return {"ecart_g_dl": float(b["rouge"]), "bas": float(b["rouge"] - 1.96 * e["rouge"]),
            "haut": float(b["rouge"] + 1.96 * e["rouge"]), "effectif": len(f)}


# --- 4. Le discours et l'assiette ----------------------------------------------------------------


def lisser(s: pd.Series, n: int = 5) -> pd.Series:
    return s.rolling(n, center=True, min_periods=3).mean()


def reperes(n: pd.DataFrame, viande: pd.DataFrame) -> pd.DataFrame:
    """Pour chaque série : année du sommet, et année où la moitié du sommet est atteinte."""
    lignes = []
    for (corpus, mot), g in n[~n["expression"].isin(config.NGRAMS_PLACEBO)].groupby(["corpus", "expression"]):
        s = lisser(g.set_index("annee")["frequence"])
        lignes.append({"serie": mot, "corpus": corpus, "sommet": int(s.idxmax()),
                       "mi_hauteur": int(s.index[(s >= s.max() / 2).to_numpy()][0])})
    for lieu, nom in (("United States", "bœuf consommé, États-Unis"), ("France", "bœuf consommé, France")):
        s = lisser(viande_par_an(viande, lieu)["boeuf"])
        lignes.append({"serie": nom, "corpus": "FAO", "sommet": int(s.idxmax()), "mi_hauteur": np.nan})
    return pd.DataFrame(lignes)


def correlations(n: pd.DataFrame, viande: pd.DataFrame) -> pd.DataFrame:
    """Corrélation entre un mot dans les livres et le bœuf consommé aux États-Unis.

    En niveau, tout ce qui monte se corrèle à ce qui baisse. Les mots témoins, sans rapport avec
    la viande, montrent ce que vaut cette corrélation ; les variations annuelles la corrigent.
    """
    boeuf = viande_par_an(viande, "United States")["boeuf"]
    lignes = []
    for mot, g in n[n["corpus"] == "en"].groupby("expression"):
        s = g.set_index("annee")["frequence"]
        t = pd.concat([lisser(s), lisser(boeuf)], axis=1, keys=["mot", "boeuf"]).dropna()
        dt = pd.concat([np.log(s.where(s > 0)).diff(), boeuf.diff()], axis=1, keys=["mot", "boeuf"]).dropna()
        r = pearsonr(dt["mot"], dt["boeuf"])
        lignes.append({"expression": mot, "temoin": mot in config.NGRAMS_PLACEBO,
                       "niveau": float(t["mot"].corr(t["boeuf"])), "variations": float(r.statistic),
                       "p_variations": float(r.pvalue), "annees": len(t)})
    t = pd.DataFrame(lignes)
    # Seize mots testés : on multiplie la probabilité par seize (Bonferroni) avant de s'étonner.
    t["p_corrige"] = (t["p_variations"] * len(t)).clip(upper=1)
    return t.sort_values("niveau", ignore_index=True)


def cadrage(pubmed: pd.DataFrame) -> pd.DataFrame:
    """Articles pour 100 000, et part de ceux qui parlent de risque ou de maladie dans leur résumé."""
    t = pubmed.pivot(index="annee", columns="requete", values="articles")
    s = pd.DataFrame(index=t.index)
    for c in ("viande_rouge", "satures", "poisson_consommation"):
        s[f"{c}_100k"] = 1e5 * t[c] / t["total"]
    parts = {"viande_rouge_risque": "viande_rouge", "poisson_consommation_risque": "poisson_consommation",
             "viande_rouge_cancer": "viande_rouge", "viande_rouge_coeur": "viande_rouge"}
    for partie, c in parts.items():
        s[partie] = (t[partie].rolling(5, center=True, min_periods=3).sum()
                     / t[c].rolling(5, center=True, min_periods=3).sum().where(lambda v: v >= 20))
    return s.reset_index()
