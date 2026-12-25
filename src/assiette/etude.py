"""Analyses de l'article, dans l'ordre du protocole (docs/protocole.md).

    python -m assiette.etude --etapes donnees principal bootstrap sensibilite courbe
"""

from __future__ import annotations

import argparse
import itertools
import json
import time
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import pandas as pd
from scipy.stats import t as student

from . import config, etude_donnees as D, etude_modele as M

ARTICLE = config.RACINE / "article"
SORTIES = ARTICLE / "resultats"
JEUX, TIRAGES = 20, 500
CAUSES = {"cvd": (1, 5), "accident": (4,), "flu_pneumonia": (8,), "respiratory": (3,), "controls": (3, 4, 8)}
VIANDES = ["rouge", "charcuterie"]
PORTIONS = {"rouge": 100, "charcuterie": 50}
INCOMPLETES = ["etudes", "revenu", "fumeur", "ancien_fumeur", "paquets_annees", "annees_arret", "verres", "actif", "imc"]
BLOCS = {
    "demographic": ["femme", "kcal", "cycle", "origine"],
    "+ socioeconomic": ["etudes", "revenu"],
    "+ smoking, alcohol, activity": ["fumeur", "ancien_fumeur", "paquets", "paquets2", "arret", "alcool_l", "verres_l", "actif", "actif_recent"],
    "+ rest of diet": ["fruits", "legumes", "cereales", "sucres", "noix"],
    "+ BMI and chronic disease": ["imc", "imc2", "diabete", "hypertension", "maladie_cardiaque", "cancer_ancien"],
}
PRINCIPAL = "+ rest of diet"


# --- Préparation ------------------------------------------------------------------------------------


def densites(t: pd.DataFrame) -> pd.DataFrame:
    """Apports de chaque jour pour 2 000 kcal, puis moyenne des jours disponibles."""
    s = t.copy()
    for k in D.ASSIETTE:
        d = pd.DataFrame({j: t[f"{k}_{j}"] * config.KCAL_REFERENCE / t[f"kcal_{j}"] for j in (1, 2)})
        s[f"d_{k}_1"], s[f"d_{k}_2"], s[k] = d[1], d[2], d.mean(axis=1)
    s["kcal"] = t[["kcal_1", "kcal_2"]].mean(axis=1) / 1000
    s["alcool"] = t[["alcool_1", "alcool_2"]].mean(axis=1)
    s["entree"], s["sortie"] = t["age"] * 12, t["age"] * 12 + t["mois"]
    return s


def charger() -> pd.DataFrame:
    return densites(pd.read_parquet(D.COHORTE))


def charger_iii() -> pd.DataFrame:
    t = pd.read_parquet(D.COHORTE_III)
    for c in ("volaille", "poisson", "legumineuses", "noix", "fruits", "legumes", "cereales", "sucres"):
        t[c] = t[c].fillna(t[c].median())       # moins de 1 % de réponses manquantes
    return t.assign(entree=t["age"] * 12, sortie=t["age"] * 12 + t["mois"])


def imputations(t: pd.DataFrame, jeux: int = JEUX) -> list[pd.DataFrame]:
    """Jeux complétés ; l'issue et le suivi font partie des prédicteurs, sinon les liens s'affadissent."""
    aliments = [k for k in D.ASSIETTE if k in t]
    aux = t[["age", "femme", *aliments]].assign(
        age2=t["age"] ** 2, poids=np.log(t["poids"]), risque=M.risque_cumule(t["entree"], t["sortie"], t["deces"]), deces=t["deces"],
        cvd=t["cause"].isin(CAUSES["cvd"]), accident=t["cause"].isin(CAUSES["accident"]),
        **{c: t[c] for c in ("diabete", "hypertension", "maladie_cardiaque", "cancer_ancien")},
        **({"kcal": t["kcal"], "alcool": np.log1p(t["alcool"])} if "kcal" in t else {}))
    aux = aux.join(pd.get_dummies(t["origine"], prefix="o", drop_first=True)).join(pd.get_dummies(t["cycle"], prefix="c", drop_first=True))
    sortie = []
    for j in M.imputer(t, INCOMPLETES, aux.astype(float), jeux, tours=5, graine=config.GRAINE):
        jamais = (j["fumeur"] == 0) & (j["ancien_fumeur"] == 0)
        j.loc[j["fumeur"] == 1, "ancien_fumeur"] = 0
        j["paquets_annees"] = j["paquets_annees"].mask(jamais, 0)
        j["annees_arret"] = j["annees_arret"].where(j["ancien_fumeur"] == 1, 0)
        sortie.append(j)
    return sortie


def covariables(t: pd.DataFrame, jeu: pd.DataFrame, jusqua: str = PRINCIPAL) -> pd.DataFrame:
    s = t.drop(columns=INCOMPLETES).join(jeu)
    s = s.assign(paquets=s["paquets_annees"] / 10, paquets2=(s["paquets_annees"] / 10) ** 2, arret=s["annees_arret"] / 10,
                 verres_l=np.log1p(s["verres"]), actif_recent=s["actif"] * (s["cycle"] >= 2007), imc2=((s["imc"] - 28) / 10) ** 2,
                 noix=s["noix"] / 28, **({"alcool_l": np.log1p(s["alcool"])} if "alcool" in s else {}))
    x = {}
    for nom, colonnes in BLOCS.items():
        for c in colonnes:
            if c in ("cycle", "origine", "etudes"):
                v = np.sort(s[c].unique())
                reference = 3 if c == "origine" and "kcal" in s else v[0]
                x |= {f"{c}_{k:g}": (s[c] == k).astype(float) for k in v if k != reference}
            elif c in s:
                x[c] = s[c].astype(float)
        if nom == jusqua:
            break
    x = pd.DataFrame(x)
    return x.loc[:, x.std() > 0]


def expositions(t: pd.DataFrame, jours=(1, 2), aliments=VIANDES) -> list[pd.DataFrame]:
    return [pd.DataFrame({k: t[f"d_{k}_{j}"] / PORTIONS.get(k, 1) for k in aliments}) for j in jours]


def brute(t: pd.DataFrame) -> pd.DataFrame:
    return pd.DataFrame({k: t[k] / PORTIONS[k] for k in VIANDES})


def z_calibration(t: pd.DataFrame, x: pd.DataFrame) -> pd.DataFrame:
    return x.assign(age=t["age"], age2=t["age"] ** 2 / 100)


def issues(t: pd.DataFrame, causes) -> dict:
    return {c: (t["deces"] == 1).to_numpy() if c == "all_cause" else t["cause"].isin(CAUSES[c] if c in CAUSES else (1,)).to_numpy()
            for c in causes}


def ajuster(t: pd.DataFrame, x: pd.DataFrame, causes, garder=VIANDES, delai: float = 0, poids="poids") -> M.Joint:
    g = (t["mois"] > delai).to_numpy()
    t, x = t[g], x[g]
    x = x.loc[:, x.std() > 0]
    return M.joint(x, t["entree"] + delai, t["sortie"], issues(t, causes), t[poids], t["strate"], t["grappe"], list(garder))


def lectures(joints: list[M.Joint], facteurs=None) -> dict:
    """Rubin sur chaque coefficient, puis sur chaque contraste cœur − témoin."""
    m = joints[0]
    r = {"deaths": m.evenements}
    for cause, v in m.noms:
        c = [j.combinaison({(cause, v): 1}) for j in joints]
        r.setdefault("hr", {}).setdefault(v, {})[cause] = M.rubin(*zip(*c), m.ddl)
        if cause not in ("cvd", "heart", "all_cause"):
            for coeur in [k for k in ("cvd", "heart") if (k, v) in m.noms]:
                c = [j.combinaison({(coeur, v): 1, (cause, v): -1}) for j in joints]
                r.setdefault("contrast", {}).setdefault(v, {})[f"{coeur} - {cause}"] = M.rubin(*zip(*c), m.ddl)
    return r


def ecrire(nom: str, d) -> None:
    SORTIES.mkdir(parents=True, exist_ok=True)
    (SORTIES / f"{nom}.json").write_text(json.dumps(d, indent=1, ensure_ascii=False, default=float), encoding="utf-8")


def lire(nom: str) -> dict:
    return json.loads((SORTIES / f"{nom}.json").read_text(encoding="utf-8"))


# --- 1. Analyse principale -----------------------------------------------------------------------------


ECHANTILLONS = {"pooled_1999_2014": D.DETAILLES, "exploratory_2005_2014": [a for a in D.DETAILLES if a >= 2005],
                "replication_1999_2004": D.NOUVEAUX}


def _principal(args) -> dict:
    t, jeu = args
    x = covariables(t, jeu)
    c, habitude = M.calibrer(*expositions(t), z_calibration(t, x), t["poids"])
    sortie = {"lambda": {str(j): c.fiabilite(j) for j in (1, 2)}}
    for nom, cycles in ECHANTILLONS.items():
        g = t["cycle"].isin(cycles)
        for version, e in (("observed", brute(t)), ("calibrated", habitude)):
            sortie[nom, version] = ajuster(t[g], e[g].join(x[g]), [*CAUSES, "all_cause"], [*VIANDES, "fumeur"])
    return sortie


def principal(pool) -> dict:
    t = charger()
    t = t[t["cycle"].isin(D.DETAILLES)].reset_index(drop=True)
    r = list(pool.map(_principal, [(t, j) for j in imputations(t)]))
    sortie = {"reliability": {j: {k: float(np.mean([i["lambda"][j][k] for i in r])) for k in VIANDES} for j in ("1", "2")}}
    for nom, cycles in ECHANTILLONS.items():
        g = t["cycle"].isin(cycles)
        sortie[nom] = {"n": int(g.sum()), "deaths_total": int(t.loc[g, "deces"].sum()), "ddl": M.ddl_plan(t.loc[g, "strate"], t.loc[g, "grappe"]),
                       "median_followup_years": float(t.loc[g, "mois"].median() / 12),
                       **{v: lectures([i[nom, v] for i in r]) for v in ("observed", "calibrated")}}
    # κ : part de la confusion des accidents que subirait aussi le cœur.
    joints = [i["pooled_1999_2014", "observed"] for i in r]
    sortie["kappa"] = [{"kappa": float(k), **M.rubin(*zip(*[j.combinaison({("cvd", "rouge"): 1, ("accident", "rouge"): -k}) for j in joints]), joints[0].ddl)}
                       for k in np.round(np.arange(0, 2.01, 0.1), 1)]
    principal_ = sortie["pooled_1999_2014"]["observed"]
    cv = principal_["hr"]["rouge"]["cvd"]
    sortie["e_value"] = {"estimate": M.valeur_e(cv["rr"]), "ci_bound": M.valeur_e(cv["bas"]) if cv["bas"] > 1 else 1.0}
    contrastes = {("charcuterie", "cvd - accident"), ("rouge", "cvd - flu_pneumonia"), ("rouge", "cvd - respiratory"), ("rouge", "cvd - controls")}
    p = {f"{v} | {c}": principal_["contrast"][v][c]["p"] for v, c in sorted(contrastes)}
    sortie["holm"] = {k: {"p": v, "p_holm": h} for (k, v), h in zip(p.items(), M.holm(list(p.values())))}
    return sortie


# --- 2. NHANES III -----------------------------------------------------------------------------------------


def _iii(args) -> dict:
    t, jeu = args
    x = covariables(t, jeu)
    e = t[VIANDES]
    court = t.assign(deces=t["deces"].where(t["mois"] <= 180, 0), cause=t["cause"].where(t["mois"] <= 180, 0), mois=t["mois"].clip(upper=180))
    court["sortie"] = court["entree"] + court["mois"]
    plafond = e.clip(upper=e.quantile(0.99), axis=1)
    return {"main": ajuster(t, e.join(x), [*CAUSES, "all_cause", "heart"], [*VIANDES, "fumeur"]),
            "first_15_years": ajuster(court, e.join(x), ["cvd", "accident"]),
            "truncated_p99": ajuster(t, plafond.join(x), ["cvd", "accident"]),
            "no_first_2_years": ajuster(t, e.join(x), ["cvd", "accident"], delai=24)}


def nhanes_iii(pool) -> dict:
    t = charger_iii()
    r = list(pool.map(_iii, [(t, j) for j in imputations(t)]))
    return {"n": len(t), "deaths_total": int(t["deces"].sum()), "ddl": M.ddl_plan(t["strate"], t["grappe"]),
            "median_followup_years": float(t["mois"].median() / 12), "mean_times_per_day": {k: float(np.average(t[k], weights=t["poids"])) for k in VIANDES},
            **{k: lectures([i[k] for i in r]) for k in r[0]}}


def replication(p: dict, iii: dict) -> dict:
    """H2 : l'alarme des accidents se retrouve-t-elle dans deux échantillons neufs ?"""
    a = [p["replication_1999_2004"]["observed"], iii["main"]]
    l = [i["hr"]["rouge"]["accident"] for i in a]
    # Le t de chaque étude est converti en z de même probabilité avant d'être combiné.
    from scipy.stats import norm
    z = [float(np.sign(i["beta"]) * norm.isf(i["p"] / 2)) for i in l]
    n = [i["deaths"]["accident"] for i in a]
    return {"z": z, "deaths": n, **{f"combined_{k}": v for k, v in M.stouffer(z, np.sqrt(n)).items()}}


# --- 3. Bootstrap de grappes ---------------------------------------------------------------------------------


def _tirage(args) -> dict:
    t, jeu, b, version = args
    f = M.tirage_grappes(t["strate"], t["grappe"], np.random.default_rng((config.GRAINE, b)))
    g = f > 0
    t = t[g].assign(poids=t["poids"][g] * f[g])
    x = covariables(t, jeu[g])
    c, h = M.calibrer(*expositions(t), z_calibration(t, x), t["poids"])
    n = t["cycle"].isin(ECHANTILLONS[version]).to_numpy()
    s = {"lambda_1": c.fiabilite(1)["rouge"], "lambda_2": c.fiabilite(2)["rouge"]}
    for nom, e in (("observed", brute(t)), ("calibrated", h)):
        m = {}
        for cause, d in issues(t[n], ("cvd", "accident")).items():
            xc = e[n].join(x[n])
            xc = xc.loc[:, xc.std() > 0]
            try:
                from . import cox
                m[cause] = cox.ajuster(xc, t["entree"][n], t["sortie"][n], d, t["poids"][n]).rapport("rouge")["beta"]
            except (RuntimeError, np.linalg.LinAlgError):
                m[cause] = np.nan
        s |= {f"{nom}_{k}": v for k, v in m.items()} | {f"{nom}_contrast": m["cvd"] - m["accident"]}
    return s


def bootstrap(pool, tirages: int = TIRAGES, version="pooled_1999_2014") -> dict:
    t = charger()
    t = t[t["cycle"].isin(D.DETAILLES)].reset_index(drop=True)
    jeux = imputations(t)
    b = pd.DataFrame(pool.map(_tirage, [(t, jeux[i % JEUX], i, version) for i in range(tirages)], chunksize=5))
    b.round(6).to_csv(SORTIES / f"bootstrap_{version}.csv", index=False)
    ok = b.dropna()
    q = lambda c: {"median": float(ok[c].median()), "low": float(ok[c].quantile(0.025)), "high": float(ok[c].quantile(0.975)), "se": float(ok[c].std())}
    return {"draws": len(b), "converged": len(ok), **{c: q(c) for c in b}}


# --- 4. Sensibilité ---------------------------------------------------------------------------------------------


def _variantes(args) -> dict:
    t, jeu, lourd = args
    x = covariables(t, jeu)
    z = z_calibration(t, x)
    detail = t["cycle"].isin(D.DETAILLES)
    j1, j2 = expositions(t)
    c, h = M.calibrer(j1[detail], j2[detail], z[detail], t["poids"][detail])
    r, causes = {}, ("cvd", "accident")

    def v(nom, g, xv, garder=("rouge",), qui=causes, **k):
        r[nom] = ajuster(t[g], xv[g] if len(xv) == len(t) else xv.loc[t.index[g]], qui, garder, **k)

    b = brute(t)
    v("main", detail, b.join(x))
    v("no_first_2_years", detail, b.join(x), delai=24)
    v("under_80", detail & (t["age"] < 80), b.join(x))
    sain = (t[["diabete", "maladie_cardiaque", "cancer_ancien"]] == 0).all(axis=1)
    v("no_disease_at_baseline", detail & sain, b.join(x))
    v("never_smokers", detail & (jeu["fumeur"] == 0) & (jeu["ancien_fumeur"] == 0), b.join(x))
    v("bmi_and_disease_added", detail, b.join(covariables(t, jeu, "+ BMI and chronic disease")))
    v("no_dietary_covariates", detail, b.join(covariables(t, jeu, "+ smoking, alcohol, activity")))
    v("no_processed_meat", detail, b[["rouge"]].join(x))
    dix = t["mois"] > 120
    u = t.assign(deces=t["deces"].mask(dix, 0), cause=t["cause"].mask(dix, 0), mois=t["mois"].clip(upper=120))
    u["sortie"] = u["entree"] + u["mois"]
    r["first_10_years"] = ajuster(u[detail], b[detail].join(x[detail]), causes, ("rouge",))
    deux = detail & t["d_rouge_2"].notna() & (t["poids_2j"] > 0)
    v("two_recalls_day2_weights", deux, b.join(x), poids="poids_2j")
    v("two_recalls_day1_weights", deux, b.join(x))
    v("heart_only_1999_2018", pd.Series(True, index=t.index), b.join(x), qui=("heart",))
    v("heart_vs_accident_1999_2014", detail, b.join(x), qui=("heart", "accident"))
    # Autres façons de calibrer l'erreur de mesure.
    v("calibrated_main", detail, h.join(x[detail]))
    v("calibrated_half_reliability", detail, M.calibrer(j1[detail], j2[detail], z[detail], t["poids"][detail], 0.5)[1].join(x[detail]))
    tout = [*VIANDES, "fruits", "legumes", "cereales", "sucres", "noix"]
    k1, k2 = expositions(t[detail], aliments=tout)
    k1["noix"], k2["noix"] = k1["noix"] / 28, k2["noix"] / 28
    reste = x[detail].drop(columns=tout[2:])
    v("calibrated_whole_diet", detail, M.calibrer(k1, k2, z_calibration(t[detail], reste), t["poids"][detail])[1].join(reste))
    courbe = M.calibrer_courbe(j1.loc[detail, "rouge"], j2.loc[detail, "rouge"], z[detail], t["poids"][detail])
    v("calibrated_nonparametric", detail, pd.DataFrame({"rouge": courbe}).join(b[["charcuterie"]]).join(x[detail]))
    if lourd:
        q, nci = M.deux_parties(j1.loc[detail, "rouge"], j2.loc[detail, "rouge"], z[detail], t["poids"][detail])
        v("calibrated_two_part", detail, pd.DataFrame({"rouge": nci}).join(b[["charcuterie"]]).join(x[detail]))
        r["two_part_parameters"] = q | {"sd_usual": float(nci.std()), "mean_usual": float(np.average(nci, weights=t["poids"][detail]))}
    # Risques proportionnels : un effet avant 70 ans, un autre après.
    p = M.decouper(t[detail].assign(ligne=np.flatnonzero(detail)), 70)
    xp = b.join(x).iloc[p["ligne"]].reset_index(drop=True)
    xp["rouge_tardif"] = xp["rouge"] * p["tardif"]
    r["age_split_70"] = ajuster(p.assign(mois=1), xp, ("cvd", "accident", "all_cause"), ("rouge", "rouge_tardif"))
    # Panneau d'expositions, chacune par écart-type, avec la viande dans l'ajustement.
    panneau = {}
    for e in D.ASSIETTE:
        ex = (t[e].clip(upper=t.loc[detail, e].quantile(0.99)) / t.loc[detail, e].std()).rename("exposition")
        autres = b.drop(columns=e, errors="ignore").join(x.drop(columns=e, errors="ignore"))
        panneau[e] = ajuster(t[detail], autres[detail].join(ex[detail]), ("cvd", "accident", "flu_pneumonia", "respiratory", "all_cause"), ("exposition",))
    r["panel"] = panneau
    # Substitution isocalorique : toute l'énergie est répartie, le reste est la référence.
    kcal = pd.read_csv(D.KCAL).set_index("aliment")["kcal_par_g"]
    e = pd.DataFrame({k: t[[f"{k}_1", f"{k}_2"]].mean(axis=1) * kcal[k] / 100 for k in D.EN_GRAMMES})
    r["substitution"] = ajuster(t[detail], e[detail].add_prefix("e_").join(x[detail].drop(columns="noix")), ("cvd", "accident", "all_cause"),
                                [f"e_{k}" for k in e])
    return r


def sensibilite(pool) -> dict:
    t = charger()
    r = list(pool.map(_variantes, [(t, j, i < 5) for i, j in enumerate(imputations(t, 10))]))
    simples = [k for k, v in r[0].items() if isinstance(v, M.Joint) and k not in ("age_split_70", "substitution")]
    sortie = {"imputations": len(r), "variants": {k: lectures([i[k] for i in r]) for k in simples if k != "calibrated_two_part"}}
    sortie["variants"]["calibrated_two_part"] = lectures([i["calibrated_two_part"] for i in r if "calibrated_two_part" in i])
    sortie["two_part_parameters"] = [i["two_part_parameters"] for i in r if "two_part_parameters" in i]
    s = [i["age_split_70"] for i in r]
    sortie["proportional_hazards"] = {c: {"before_70": M.rubin(*zip(*[j.combinaison({(c, "rouge"): 1}) for j in s]), s[0].ddl),
                                          "after_70": M.rubin(*zip(*[j.combinaison({(c, "rouge"): 1, (c, "rouge_tardif"): 1}) for j in s]), s[0].ddl),
                                          "interaction": M.rubin(*zip(*[j.combinaison({(c, "rouge_tardif"): 1}) for j in s]), s[0].ddl)}
                                      for c in ("cvd", "accident", "all_cause")}
    sortie["panel"] = {e: lectures([i["panel"][e] for i in r]) for e in r[0]["panel"]}
    s = [i["substitution"] for i in r]
    sortie["substitution"] = {}
    for k in D.EN_GRAMMES[1:]:
        sortie["substitution"][k] = {c: M.rubin(*zip(*[j.combinaison({(c, f"e_{k}"): 1, (c, "e_rouge"): -1}) for j in s]), s[0].ddl) for c in ("cvd", "accident", "all_cause")}
        d = [j.combinaison({("cvd", f"e_{k}"): 1, ("cvd", "e_rouge"): -1, ("accident", f"e_{k}"): -1, ("accident", "e_rouge"): 1}) for j in s]
        sortie["substitution"][k]["contrast"] = M.rubin(*zip(*d), s[0].ddl)
    sortie["complete_cases"] = cas_complets(t)
    return sortie


def cas_complets(t: pd.DataFrame) -> dict:
    g = t["cycle"].isin(D.DETAILLES) & t[[c for c in INCOMPLETES if c != "imc"]].notna().all(axis=1)
    c = t[g].reset_index(drop=True)
    x = covariables(c, c[INCOMPLETES])
    return {"n": len(c), **lectures([ajuster(c, brute(c).join(x), ("cvd", "accident"), ("rouge",))])}


# --- 5. Courbe de spécifications ------------------------------------------------------------------------------------


def _specification(args) -> dict:
    t, jeu, (bloc, echelle, extreme, population, delai) = args
    x = covariables(t, jeu, bloc)
    if echelle == "density":
        e = brute(t)
    else:
        g = pd.DataFrame({k: t[[f"{k}_1", f"{k}_2"]].mean(axis=1) for k in VIANDES})
        if echelle == "residual":      # résidu de la viande sur l'énergie (Willett)
            z = M._avec_constante(t[["kcal"]])
            g = g - z @ np.column_stack([M._coefs(z, g[k].to_numpy(), t["poids"].to_numpy()) for k in VIANDES])
        e = g / pd.Series(PORTIONS)
    if extreme == "truncated":
        e = e.clip(upper=e.quantile(0.99), axis=1)
    g = {"all": pd.Series(True, index=t.index), "under 80": t["age"] < 80,
         "no baseline disease": (t[["diabete", "maladie_cardiaque", "cancer_ancien"]] == 0).all(axis=1)}[population]
    m = ajuster(t[g], e[g].join(x[g]), ("cvd", "accident"), ("rouge",), delai=delai)
    s = {"adjustment": bloc, "scale": echelle, "extremes": extreme, "population": population, "delay_months": delai,
         "deaths_cvd": m.evenements["cvd"], "deaths_accident": m.evenements["accident"]}
    for nom, c in (("cvd", {("cvd", "rouge"): 1}), ("accident", {("accident", "rouge"): 1}), ("contrast", {("cvd", "rouge"): 1, ("accident", "rouge"): -1})):
        b, v = m.combinaison(c)
        q = M.resume(b, np.sqrt(v), m.ddl)
        s |= {f"{nom}_rr": q["rr"], f"{nom}_low": q["bas"], f"{nom}_high": q["haut"], f"{nom}_p": q["p"]}
    return s


def courbe(pool) -> dict:
    t = charger()
    t = t[t["cycle"].isin(D.DETAILLES)].reset_index(drop=True)
    jeu = imputations(t, 1)[0]
    grille = list(itertools.product(["+ socioeconomic", "+ smoking, alcohol, activity", PRINCIPAL, "+ BMI and chronic disease"],
                                    ["density", "residual", "absolute"], ["as reported", "truncated"], ["all", "under 80", "no baseline disease"], [0, 24]))
    r = pd.DataFrame(pool.map(_specification, [(t, jeu, g) for g in grille], chunksize=4))
    r.round(5).to_csv(SORTIES / "specifications.csv", index=False)
    return {"specifications": len(r),
            **{k: {"median": float(r[f"{k}_rr"].median()), "min": float(r[f"{k}_rr"].min()), "max": float(r[f"{k}_rr"].max()),
                   "share_above_1": float((r[f"{k}_rr"] > 1).mean()), "share_p05": float((r[f"{k}_p"] < 0.05).mean())} for k in ("cvd", "accident", "contrast")},
            "share_accident_larger": float((r["accident_rr"] > r["cvd_rr"]).mean()),
            "rank_correlation": float(r["cvd_rr"].corr(r["accident_rr"], method="spearman"))}


# --- 6. Description et conclusion -----------------------------------------------------------------------------------------


def description() -> dict:
    """Tableau 1 : profil selon la viande rouge déclarée (aucune, puis tiers), pondéré."""
    t = charger()
    t = t[t["cycle"].isin(D.DETAILLES)].reset_index(drop=True)
    q = np.where(t["rouge"] == 0, 0, 1 + pd.qcut(t["rouge"].where(t["rouge"] > 0), 3, labels=False))
    v = {"age": t["age"], "women_pct": 100 * t["femme"], "college_pct": 100 * (t["etudes"] == 5), "income_ratio": t["revenu"],
         "current_smoker_pct": 100 * t["fumeur"], "pack_years": t["paquets_annees"], "drinks_per_day": t["verres"], "active_pct": 100 * t["actif"],
         "bmi": t["imc"], "kcal": 1000 * t["kcal"], "red_meat_g": t["rouge"], "processed_meat_g": t["charcuterie"], "fruit_cups": t["fruits"],
         "vegetable_cups": t["legumes"], "whole_grain_oz": t["cereales"], "added_sugar_tsp": t["sucres"], "diabetes_pct": 100 * t["diabete"],
         "heart_disease_pct": 100 * t["maladie_cardiaque"]}
    moyenne = lambda s, g: float(np.average(s[g & s.notna()], weights=t["poids"][g & s.notna()]))
    groupes = {"none": q == 0, "lower": q == 1, "middle": q == 2, "upper": q == 3, "all": np.ones(len(t), bool)}
    s = {k: {n: moyenne(serie, pd.Series(g)) for n, g in groupes.items()} for k, serie in v.items()}
    return {"n": {n: int(np.sum(g)) for n, g in groupes.items()}, "means": s,
            "deaths": {c: {n: int((t["cause"].isin(k) & g).sum()) for n, g in groupes.items()} for c, k in CAUSES.items()},
            "one_recall_pct": 100 * float(t["d_rouge_2"].isna().mean()), "zero_red_meat_pct": 100 * float((t["rouge"] == 0).mean()),
            "deaths_by_sample": {n: {c: int(t.loc[t["cycle"].isin(y), "cause"].isin(k).sum()) for c, k in CAUSES.items()} for n, y in ECHANTILLONS.items()},
            "effective_accident_deaths": float(t.loc[t["cause"] == 4, "poids"].sum() ** 2 / (t.loc[t["cause"] == 4, "poids"] ** 2).sum())}


def decision(p: dict, iii: dict, b: dict) -> dict:
    """La règle fixée dans le protocole, appliquée sans jugement."""
    d = p["pooled_1999_2014"]["calibrated"]["contrast"]["rouge"]["cvd - accident"]
    bas, haut = b["calibrated_contrast"]["low"], b["calibrated_contrast"]["high"]
    signes = [np.sign(i["contrast"]["rouge"]["cvd - accident"]["beta"]) for i in (p["replication_1999_2004"]["observed"], iii["main"])]
    exclut = bas > 0 or haut < 0
    if exclut and all(s == np.sign(d["beta"]) for s in signes):
        v = "distinguishable"
    elif np.exp(bas) >= 0.80 and np.exp(haut) <= 1.25:
        v = "equivalent"
    else:
        v = "uninformative"
    o = p["pooled_1999_2014"]["observed"]["contrast"]["rouge"]["cvd - accident"]
    k = (student.ppf(0.975, o["ddl"]) + student.ppf(0.8, o["ddl"]))
    return {"verdict": v, "calibrated_ratio": d["rr"], "bootstrap_low": float(np.exp(bas)), "bootstrap_high": float(np.exp(haut)),
            "ci_excludes_1": bool(exclut), "sign_replications": signes, "detectable_ratio_observed": float(np.exp(k * o["erreur"])),
            "size_factor_for_1_25": float((k * o["erreur"] / np.log(1.25)) ** 2),
            "size_factor_for_1_25_calibrated": float((k * b["calibrated_contrast"]["se"] / np.log(1.25)) ** 2),
            "detectable_ratio_calibrated": float(np.exp(k * b["calibrated_contrast"]["se"]))}


# --- 7. Compléments décidés après relecture, donc après avoir vu les résultats -----------------------------------------------


def _complement(args) -> dict:
    t, jeu = args
    x, b, causes = covariables(t, jeu), brute(t), ("cvd", "accident")
    _, h = M.calibrer(*expositions(t), z_calibration(t, x), t["poids"])
    deux = t["d_rouge_2"].notna()
    tiers = pd.qcut(t["rouge"].where(t["rouge"] > 0), 3, labels=["lower", "middle", "upper"])
    k = pd.DataFrame({n: (tiers == n).astype(float) for n in ("lower", "middle", "upper")})
    carre = b.assign(carre=(b["rouge"] - b["rouge"].mean()) ** 2)
    return {"categories": ajuster(t, k.join(b[["charcuterie"]]).join(x), causes, list(k)),
            "quadratic": ajuster(t, carre.join(x), causes, ["rouge", "carre"]),
            "all_observed": ajuster(t, b.join(x), causes, ["rouge"]), "all_calibrated": ajuster(t, h.join(x), causes, ["rouge"]),
            "two_recalls_observed": ajuster(t[deux], b[deux].join(x[deux]), causes, ["rouge"]),
            "two_recalls_calibrated": ajuster(t[deux], h[deux].join(x[deux]), causes, ["rouge"])}


def puissance(p: dict, iii: dict) -> dict:
    """Ce que la réplication pouvait voir : puissance si l'effet de 2005-2014 était le vrai, et désaccord réel."""
    from scipy.stats import norm
    e, a, b = (i["hr"]["rouge"]["accident"] for i in (p["exploratory_2005_2014"]["observed"], p["replication_1999_2004"]["observed"], iii["main"]))
    n = np.sqrt([p["replication_1999_2004"]["observed"]["deaths"]["accident"], iii["main"]["deaths"]["accident"]])
    attendu = float(n @ [e["beta"] / a["erreur"], e["beta"] / b["erreur"]] / np.sqrt((n ** 2).sum()))
    w = np.array([1 / a["erreur"] ** 2, 1 / b["erreur"] ** 2])
    m, s = float(w @ [a["beta"], b["beta"]] / w.sum()), float(w.sum() ** -0.5)
    return {"power_stouffer": float(norm.sf(1.96 - attendu) + norm.cdf(-1.96 - attendu)),
            "heterogeneity_p": float(2 * norm.sf(abs(e["beta"] - a["beta"]) / np.hypot(e["erreur"], a["erreur"]))),
            "inverse_variance": {"rr": float(np.exp(m)), "bas": float(np.exp(m - 1.96 * s)), "haut": float(np.exp(m + 1.96 * s))}}


def complements(pool) -> dict:
    t = charger()
    t = t[t["cycle"].isin(D.DETAILLES)].reset_index(drop=True)
    r = list(pool.map(_complement, [(t, j) for j in imputations(t)]))
    l = {k: lectures([i[k] for i in r]) for k in r[0]}
    facteur = lambda k: {**{c: l[f"{k}_calibrated"]["hr"]["rouge"][c]["beta"] / l[f"{k}_observed"]["hr"]["rouge"][c]["beta"] for c in ("cvd", "accident")},
                         "contrast": l[f"{k}_calibrated"]["contrast"]["rouge"]["cvd - accident"]["beta"] / l[f"{k}_observed"]["contrast"]["rouge"]["cvd - accident"]["beta"]}
    s = pd.read_csv(SORTIES / "specifications.csv")
    s["plus_fort"] = s["accident_rr"] > s["cvd_rr"]
    return {**l, "multipliers": {k: facteur(k) for k in ("all", "two_recalls")}, **puissance(lire("principal"), lire("nhanes3")),
            "accident_larger_by_choice": {c: {str(k): float(v) for k, v in s.groupby(c)["plus_fort"].mean().items()} for c in ("adjustment", "scale", "extremes", "population", "delay_months")}}


ETAPES = ["donnees", "principal", "bootstrap", "sensibilite", "courbe", "conclusion", "complements"]


def main(arguments=None) -> int:
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("--etapes", nargs="+", choices=ETAPES, default=ETAPES)
    a.add_argument("--processus", type=int, default=2)
    a = a.parse_args(arguments)
    with ProcessPoolExecutor(a.processus) as pool:
        for e in [e for e in ETAPES if e in a.etapes]:
            debut = time.perf_counter()
            if e == "donnees":
                D.collecter()
                D.construire()
            elif e == "principal":
                ecrire("description", description())
                p = principal(pool)
                ecrire("principal", p)
                iii = nhanes_iii(pool)
                ecrire("nhanes3", iii)
                ecrire("replication", replication(p, iii))
            elif e == "bootstrap":
                ecrire("bootstrap", bootstrap(pool))
            elif e == "sensibilite":
                ecrire("sensibilite", sensibilite(pool))
            elif e == "courbe":
                ecrire("courbe", courbe(pool))
            elif e == "conclusion":
                ecrire("decision", decision(lire("principal"), lire("nhanes3"), lire("bootstrap")))
            elif e == "complements":
                ecrire("complements", complements(pool))
            print(f"[{e}] {time.perf_counter() - debut:.0f} s", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
