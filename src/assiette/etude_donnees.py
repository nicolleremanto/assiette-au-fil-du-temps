"""Données de l'article : NHANES 1999-2018 et NHANES III, mises au même format.

Ce module ne remplace pas `features.adultes`, qui sert au rapport général. Il garde les réponses
manquantes comme telles (elles seront imputées), détaille le tabac et l'alcool, et sépare les deux
rappels alimentaires pour pouvoir mesurer leur erreur.
"""

from __future__ import annotations

import re

import numpy as np
import pandas as pd

from . import collect, config, parse

BRUT = config.RAW / "nhanes"
COHORTE = config.PROCESSED / "etude_nhanes.parquet"
COHORTE_III = config.PROCESSED / "etude_nhanes3.parquet"
KCAL = config.PROCESSED / "etude_kcal.csv"
VALIDATION = config.PROCESSED / "etude_validation_viande.csv"

SUFFIXES = {1999: "", 2001: "_B", 2003: "_C"} | {a: f"_{v}" for a, v in config.CYCLES.items()}
CYCLES = list(SUFFIXES)
DETAILLES = [a for a in CYCLES if a <= config.DERNIER_CYCLE_DETAILLE]     # causes détaillées
NOUVEAUX = [1999, 2001, 2003]                                             # réplication R1
URL = "https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/{annee}/DataFiles/{nom}{suffixe}.xpt"
URL_III = "https://wwwn.cdc.gov/nchs/data/nhanes3/1a/{nom}"
MORT_III = "https://ftp.cdc.gov/pub/health_statistics/NCHs/datalinkage/linked_mortality/NHANES_III_MORT_2019_PUBLIC.dat"
FPED_ALIMENTS = "https://www.ars.usda.gov/ARSUserFiles/80400530/apps/FPED_0506_sas.exe"

# Équivalents FPED repris dans l'étude : nom de sortie → colonnes à sommer.
FPED = {"rouge": ["PF_MEAT"], "charcuterie": ["PF_CUREDMEAT"], "volaille": ["PF_POULT"],
        "poisson": ["PF_SEAFD_HI", "PF_SEAFD_LOW"], "legumineuses": ["PF_LEGUMES"], "noix": ["PF_NUTSDS"],
        "fruits": ["F_TOTAL"], "legumes": ["V_TOTAL"], "cereales": ["G_WHOLE"], "sucres": ["ADD_SUGARS"]}
EN_GRAMMES = ["rouge", "charcuterie", "volaille", "poisson", "legumineuses", "noix"]
ASSIETTE = list(FPED)


# --- Collecte ----------------------------------------------------------------------------------


def fichiers() -> list[tuple[str, object]]:
    t = []
    for a, s in SUFFIXES.items():
        noms = ["DEMO", "SMQ", "BMX", "DIQ", "BPQ", "MCQ", "PAQ", "ALQ"]
        noms += {1999: ["DRXTOT", "DRXIFF"], 2001: ["DRXTOT", "DRXIFF"]}.get(a, ["DR1TOT", "DR2TOT"])
        noms += {2003: ["DR1IFF", "DR2IFF"], 2005: ["DR1IFF"], 2009: ["DR1IFF"]}.get(a, [])
        t += [(URL.format(annee=a, nom=n, suffixe=s), BRUT / f"{a}_{n}.xpt") for n in noms]
        t.append((config.MORTALITE.format(annee=a, fin=a + 1), BRUT / f"{a}_MORT.dat"))
    t += [(URL_III.format(nom=n), BRUT / f"III_{n}") for n in ("adult.dat", "adult.sas", "exam.dat", "exam.sas")]
    return t + [(MORT_III, BRUT / "III_MORT.dat"), (FPED_ALIMENTS, BRUT / "FPED_0506_sas.exe")]


def collecter() -> None:
    for url, chemin in fichiers():
        collect.telecharger(url, chemin)
    if not (BRUT / "FPED_0506").exists():
        collect.ouvrir_archive_usda((BRUT / "FPED_0506_sas.exe").read_bytes(), BRUT / "FPED_0506")


# --- Viande dérivée des aliments déclarés ---------------------------------------------------------


def table_fped() -> pd.DataFrame:
    """Équivalents pour 100 g, une ligne par code aliment (édition 2005-2006, sans les codes modifiés)."""
    import pyreadstat

    t, _ = pyreadstat.read_sas7bdat(str(next((BRUT / "FPED_0506").glob("*.sas7bdat"))))
    t = t[t["MODCODE"] == 0].drop_duplicates("FOODCODE")
    return pd.DataFrame({k: t[c].sum(axis=1).to_numpy() for k, c in FPED.items()}, index=t["FOODCODE"].astype(int))


def completer(table: pd.DataFrame, codes, minimum: int = 3) -> pd.DataFrame:
    """Un aliment absent reçoit la moyenne de ceux qui partagent le plus long début de code.

    Les codes de l'USDA sont hiérarchiques (21 = bœuf, 211 = steaks...) : le début dit la famille.
    """
    manque = sorted(set(map(int, codes)) - set(table.index))
    textes = table.index.astype(str)
    lignes = {}
    for code in manque:
        for n in range(7, minimum - 1, -1):
            m = textes.str.startswith(str(code)[:n])
            if m.any():
                lignes[code] = table[m].mean()
                break
        else:
            lignes[code] = table.iloc[0] * np.nan
    return pd.concat([table, pd.DataFrame(lignes).T]) if lignes else table


def deriver(aliments: pd.DataFrame, table: pd.DataFrame) -> pd.DataFrame:
    """Équivalents par personne et par jour, à partir des grammes de chaque aliment."""
    a = aliments[aliments["code"].notna()].copy()
    a["code"] = a["code"].astype(int)
    e = completer(table, a["code"].unique()).loc[a["code"]].fillna(0).to_numpy() * (a["grammes"].fillna(0).to_numpy() / 100)[:, None]
    return pd.DataFrame(e, columns=table.columns).groupby(a["SEQN"].to_numpy()).sum()


def _lire(annee: int, nom: str) -> pd.DataFrame:
    t = pd.read_sas(BRUT / f"{annee}_{nom}.xpt")
    n = t.select_dtypes("number").columns
    t[n] = t[n].mask(t[n].abs() < 1e-70, 0.0)      # zéro du format SAS transport
    return t


def aliments(annee: int, jour: int = 1) -> pd.DataFrame:
    if annee < 2003:
        t, code, g = _lire(annee, "DRXIFF"), "DRDIFDCD", "DRXIGRMS"
    else:
        t, code, g = _lire(annee, f"DR{jour}IFF"), f"DR{jour}IFDCD", f"DR{jour}IGRMS"
    return t[["SEQN", code, g]].set_axis(["SEQN", "code", "grammes"], axis=1)


def fped_officiel(annee: int, jour: int) -> pd.DataFrame:
    import pyreadstat

    t, _ = pyreadstat.read_sas7bdat(str(next((BRUT / f"{annee}_FPED{jour}").glob("*.sas7bdat"))))
    return pd.DataFrame({k: t[[f"DR{jour}T_{v}" for v in c]].sum(axis=1, min_count=1).to_numpy() for k, c in FPED.items()},
                        index=t["SEQN"].astype(int))


def valider_derivation() -> pd.DataFrame:
    """La dérivation contre les totaux officiels : même édition (2005), puis édition ultérieure (2009)."""
    table, lignes = table_fped(), []
    for annee in (2005, 2009):
        a = aliments(annee)
        absents = ~a["code"].dropna().astype(int).isin(table.index)
        d, o = deriver(a, table), fped_officiel(annee, 1)
        d.index = d.index.astype(int)
        communs = d.index.intersection(o.dropna().index)
        for k in FPED:
            x, y = d.loc[communs, k], o.loc[communs, k]
            lignes.append({"cycle": annee, "aliment": k, "personnes": len(communs), "correlation": float(np.corrcoef(x, y)[0, 1]),
                           "ecart_moyen_pct": 100 * float(x.mean() / y.mean() - 1),
                           "zero_concordant": float(((x > 0) == (y > 0)).mean()), "lignes_code_absent": float(absents.mean())})
    return pd.DataFrame(lignes)


# --- NHANES continu -------------------------------------------------------------------------------


def _col(t: pd.DataFrame, *noms: str) -> pd.Series:
    """Première colonne disponible ; vide si aucune (question non posée dans ce cycle)."""
    r = pd.Series(np.nan, index=t.index)
    for n in noms:
        if n in t:
            r = r.fillna(t[n])
    return r


def tabac(jamais, actuel, ancien, debut, cigarettes, arret_age, cigarettes_arret, age) -> pd.DataFrame:
    """Paquets-années (un paquet de vingt par jour pendant un an) et années depuis l'arrêt."""
    duree = (np.where(actuel, age, arret_age) - debut)
    duree = pd.Series(duree, index=age.index).clip(lower=0)
    par_jour = pd.Series(np.where(actuel, cigarettes, cigarettes_arret), index=age.index)
    pa = (par_jour * duree / 20).where(~jamais, 0.0)
    pa = pa.mask((debut == 0) & ~jamais, 0.0)            # « n'a jamais fumé régulièrement »
    depuis = (age - arret_age).clip(lower=0).where(ancien, 0.0)
    connu = jamais | actuel | ancien
    return pd.DataFrame({"fumeur": actuel.astype(float).where(connu), "ancien_fumeur": ancien.astype(float).where(connu),
                         "paquets_annees": pa.where(connu).clip(upper=150), "annees_arret": depuis.where(connu)})


def _tabac_continu(t: pd.DataFrame) -> pd.DataFrame:
    age = t["RIDAGEYR"]
    fume, encore = t["SMQ020"], _col(t, "SMQ040")
    unite = t["SMQ050U"].map({1: 1 / 365.25, 2: 1 / 52.18, 3: 1 / 12, 4: 1})
    q = t["SMQ050Q"]
    arret = age - (q.where(q < 66666) * unite)
    arret = arret.fillna(_col(t, "SMD055").where(lambda v: v < 777)).fillna(age.where(q == 66666) - 50)   # 66666 : 50 ans et plus
    jour = _col(t, "SMD070").fillna(_col(t, "SMD650")).where(lambda v: v < 777)
    jours_mois = _col(t, "SMD641").where(lambda v: v <= 30)
    jour = jour.where(_col(t, "SMD070").notna() | jours_mois.isna(), jour * jours_mois / 30)
    jour = jour.mask((_col(t, "SMQ040") == 2) & jour.isna() & (jours_mois == 0), 0.5)
    return tabac(fume == 2, (fume == 1) & encore.isin([1, 2]), (fume == 1) & (encore == 3),
                 t["SMD030"].where(t["SMD030"] < 777), jour, arret, t["SMD057"].where(t["SMD057"] < 777), age)


def _verres(t: pd.DataFrame) -> pd.Series:
    """Verres par jour, en moyenne sur l'année (fréquence × nombre de verres les jours où l'on boit)."""
    par_an = _col(t, "ALQ120Q").where(lambda v: v < 777) * t["ALQ120U"].map({1: 52, 2: 12, 3: 1}) if "ALQ120Q" in t \
        else t["ALQ121"].map({0: 0, 1: 365, 2: 300, 3: 182, 4: 104, 5: 52, 6: 30, 7: 12, 8: 9, 9: 4.5, 10: 1.5})
    if "ALQ120Q" in t:
        par_an = par_an.mask(t["ALQ120Q"] == 0, 0)
    nombre = t["ALQ130"].where(t["ALQ130"] < 77).clip(upper=20)
    v = (par_an.clip(upper=365) * nombre / 365).mask(par_an == 0, 0)
    abstinent = _col(t, "ALQ110", "ALQ111") == 2
    return v.mask(abstinent, 0)


def cycle(annee: int, table: pd.DataFrame) -> pd.DataFrame:
    t = _lire(annee, "DEMO")
    gardees = {"SMQ": ["SMQ020", "SMQ040", "SMD030", "SMQ050Q", "SMQ050U", "SMD055", "SMD057", "SMD070", "SMD641", "SMD650"],
               "BMX": ["BMXBMI"], "DIQ": ["DIQ010"], "BPQ": ["BPQ020"], "MCQ": ["MCQ160B", "MCQ160C", "MCQ160E", "MCQ160F", "MCQ220"],
               "PAQ": ["PAQ650", "PAQ665", "PAD200", "PAD320"],
               "ALQ": ["ALQ110", "ALQ111", "ALQ120Q", "ALQ120U", "ALQ121", "ALQ130"]}
    for nom, colonnes in gardees.items():
        b = _lire(annee, nom)
        t = t.merge(b[["SEQN"] + [c for c in colonnes if c in b]], on="SEQN", how="left", validate="one_to_one")
    s = pd.DataFrame({"seqn": t["SEQN"].astype(int), "cycle": annee, "age": t["RIDAGEYR"], "femme": (t["RIAGENDR"] == 2).astype(int),
                      "origine": t["RIDRETH1"].astype(int), "etudes": t["DMDEDUC2"].where(t["DMDEDUC2"] <= 5),
                      "revenu": t["INDFMPIR"], "enceinte": t["RIDEXPRG"] == 1, "strate": t["SDMVSTRA"], "grappe": t["SDMVPSU"]})
    s = s.join(_tabac_continu(t)).assign(verres=_verres(t))
    p = t[[c for c in ("PAQ650", "PAQ665", "PAD200", "PAD320") if c in t]]
    s["actif"] = p.eq(1).any(axis=1).astype(float).where(p.isin([1, 2, 3]).any(axis=1))
    s["imc"] = t["BMXBMI"]
    s["diabete"], s["hypertension"] = ((t[c] == 1).astype(int) for c in ("DIQ010", "BPQ020"))
    s["maladie_cardiaque"] = t[["MCQ160B", "MCQ160C", "MCQ160E", "MCQ160F"]].eq(1).any(axis=1).astype(int)
    s["cancer_ancien"] = (t["MCQ220"] == 1).astype(int)
    s = s.set_index("seqn")
    for j in ((1,) if annee < 2003 else (1, 2)):
        r, prefixe = (_lire(annee, "DRXTOT"), "DRXT") if annee < 2003 else (_lire(annee, f"DR{j}TOT"), f"DR{j}T")
        r = r.set_index(r["SEQN"].astype(int))
        fiable = _col(r, "DRDDRSTS", "DRDDRSTZ", f"DR{j}DRSTZ") == 1
        kcal = r[f"{prefixe}KCAL"].where(fiable)
        if annee < 2005:
            f = deriver(aliments(annee, j), table)
            f.index = f.index.astype(int)
        else:
            f = fped_officiel(annee, j)
        bon = kcal.between(*config.KCAL_PLAUSIBLES)
        s[f"kcal_{j}"], s[f"alcool_{j}"] = kcal.where(bon), r[f"{prefixe}ALCO"].where(bon)
        for k in ASSIETTE:
            v = f[k].reindex(r.index)
            if annee < 2005:
                v = v.fillna(0)
            s[f"{k}_{j}"] = v.where(bon) * (config.GRAMMES_PAR_ONCE if k in EN_GRAMMES else 1)
        if j == 1:
            s["poids"] = r["WTDR4YR"] * 2 if annee < 2003 else r["WTDRD1"]       # × 2 : quatre ans, deux cycles
            if annee >= 2003:
                s["poids_2j"] = r["WTDR2D"]
    m = parse.mortalite(BRUT / f"{annee}_MORT.dat").set_index("SEQN")
    return s.join(m[["eligible", "deces", "cause", "mois"]]).reset_index()


def cohorte() -> tuple[pd.DataFrame, pd.DataFrame]:
    """Une ligne par adulte retenu, et le compte des exclusions par cycle."""
    table = table_fped()
    brut = pd.concat([cycle(a, table) for a in CYCLES], ignore_index=True)
    etapes = {"examined or interviewed": brut}
    t = brut[brut["age"] >= 20]
    etapes["aged 20 years or older"] = t
    t = t[~t["enceinte"]]
    etapes["not pregnant"] = t
    t = t[(t["eligible"] == 1) & (t["mois"] > 0)]
    etapes["eligible for mortality follow-up"] = t
    t = t[t["kcal_1"].notna() & t["rouge_1"].notna() & (t["poids"] > 0)]
    etapes["reliable first recall, 500-6000 kcal"] = t
    flux = pd.DataFrame({k: v.groupby("cycle").size() for k, v in etapes.items()}).T.rename_axis("step").reset_index()
    deux = t["kcal_2"].notna() & t["rouge_2"].notna()
    t.loc[~deux, [c for c in t if c.endswith("_2")]] = np.nan
    t = t.drop(columns=["enceinte", "eligible"]).assign(cause=t["cause"].where(t["deces"] == 1, 0).fillna(0).astype(int),
                                                       deces=t["deces"].astype(int))
    return t.reset_index(drop=True), flux.rename(columns=str)


# --- NHANES III -------------------------------------------------------------------------------------


def _positions(sas: str) -> dict:
    """Colonnes d'un fichier à largeur fixe, lues dans le programme SAS qui l'accompagne."""
    return {m[1]: (int(m[2]) - 1, int(m[3] or m[2]))
            for m in re.finditer(r"^\s+(\w+)\s+(\d+)(?:-(\d+))?\s*$", sas[sas.index("INPUT"):], re.M)}


def _largeur_fixe(nom: str, colonnes: list[str]) -> pd.DataFrame:
    p = _positions((BRUT / f"III_{nom}.sas").read_text(encoding="latin-1"))
    t = pd.read_fwf(BRUT / f"III_{nom}.dat", colspecs=[p[c] for c in colonnes], names=colonnes, dtype=str)
    return t.apply(pd.to_numeric, errors="coerce")


FREQUENCES = {"rouge": ["HAN2ES", "HAN2FS"], "charcuterie": ["HAN2CS"], "volaille": ["HAN2IS"], "poisson": ["HAN2HS", "HAN2GS"],
              "legumineuses": ["HAN5AS"], "noix": ["HAN5BS"], "fruits": [f"HAN3{c}S" for c in "ABCDEF"],
              "legumes": [f"HAN4{c}S" for c in "ABCEFGHIJKL"], "cereales": ["HAN5HS", "HAN5CS"],
              "sucres": ["HAN6AS", "HAN6BS", "HAN6CS", "HAN6ES"], "alcool": ["HAN6HS", "HAN6IS", "HAN6JS"]}


def cohorte_iii() -> tuple[pd.DataFrame, pd.DataFrame]:
    """Fréquences en fois par jour. Ni grammes ni énergie (champs vides du fichier public) : elle s'analyse à part."""
    freq = [c for v in FREQUENCES.values() for c in v]
    a = _largeur_fixe("adult", ["SEQN", "HSAGEIR", "HSSEX", "DMARETHN", "HFA8R", "DMPPIR", "SDPPSU6", "SDPSTRA6", "WTPFQX6", "SDPPHASE",
                                "HAR1", "HAR2", "HAR3", "HAR4S", "HAR11R", "HAR12S", "HAC1C", "HAC1D", "HAC1O", "HAD1", "HAE2", "HAF10",
                                "HAT2", "HAT4", "HAT6", "HAT8", "HAT10", "HAT12", "HAT14", "HAT16", "HAT18", *freq])
    e = _largeur_fixe("exam", ["SEQN", "BMPBMI", "MAPF12R"])
    m = parse.mortalite(BRUT / "III_MORT.dat")
    entretien = pd.read_fwf(BRUT / "III_MORT.dat", colspecs=[(0, 6), (42, 45)], names=["SEQN", "mois_entretien"], na_values=["."])
    a = a.merge(e, on="SEQN", how="left", validate="one_to_one").merge(m.drop(columns="mois"), on="SEQN", how="left").merge(
        entretien, on="SEQN", how="left")
    age = a["HSAGEIR"].astype(float)
    s = pd.DataFrame({"seqn": a["SEQN"].astype(int), "cycle": a["SDPPHASE"], "age": age, "femme": (a["HSSEX"] == 2).astype(int),
                      "origine": a["DMARETHN"], "revenu": a["DMPPIR"].where(a["DMPPIR"] < 100), "strate": a["SDPSTRA6"],
                      "grappe": a["SDPPSU6"], "poids": a["WTPFQX6"]})
    s["etudes"] = pd.cut(a["HFA8R"].where(a["HFA8R"] <= 17), [-1, 8, 11, 12, 15, 17], labels=False) + 1.0
    n = lambda c: a[c].where(a[c] < 777).mask(a[c] == 666, 0.5)
    fume, encore = a["HAR1"], a["HAR3"]
    s = s.join(tabac(fume == 2, (fume == 1) & (encore == 1), (fume == 1) & (encore == 2), a["HAR2"].where(a["HAR2"] < 777), n("HAR4S"),
                     a["HAR11R"].where(a["HAR11R"] < 777), n("HAR12S"), age))
    for k, colonnes in FREQUENCES.items():
        v = a[colonnes].where(a[colonnes] < 777).mask(a[colonnes] >= 8888)
        s[k if k != "alcool" else "verres"] = v.sum(axis=1, skipna=False) / 30.4
    h = a[["HAT2", "HAT4", "HAT6", "HAT8", "HAT10", "HAT12", "HAT14", "HAT16", "HAT18"]]
    s["actif"] = h.eq(1).any(axis=1).astype(float).where(h.isin([1, 2]).any(axis=1))
    s["imc"] = a["BMPBMI"].where(a["BMPBMI"] < 100)
    s["diabete"], s["hypertension"] = (a["HAD1"] == 1).astype(int), (a["HAE2"] == 1).astype(int)
    s["maladie_cardiaque"] = a[["HAC1C", "HAC1D", "HAF10"]].eq(1).any(axis=1).astype(int)
    s["cancer_ancien"] = (a["HAC1O"] == 1).astype(int)
    s = s.assign(eligible=a["eligible"], deces=a["deces"], cause=a["cause"], mois=a["mois_entretien"], enceinte=a["MAPF12R"] == 1)
    etapes = {"interviewed adults (17+)": len(s)}
    for nom, garde in {"aged 20 years or older": lambda d: d["age"] >= 20, "not pregnant": lambda d: ~d["enceinte"],
                       "eligible for mortality follow-up": lambda d: (d["eligible"] == 1) & (d["mois"] > 0),
                       "meat frequency reported": lambda d: d["rouge"].notna() & d["charcuterie"].notna()}.items():
        s = s[garde(s)]
        etapes[nom] = len(s)
    s = s.drop(columns=["eligible", "enceinte"]).assign(deces=s["deces"].astype(int),
                                                        cause=s["cause"].where(s["deces"] == 1, 0).fillna(0).astype(int))
    return s.reset_index(drop=True), pd.Series(etapes, name="NHANES III").rename_axis("step").reset_index()


def kcal_par_gramme(table: pd.DataFrame) -> dict:
    """Énergie d'un gramme d'équivalent, mesurée sur les aliments qui ne contiennent que cette famille.

    Le gras servi avec la viande est compté avec elle : c'est bien ce qu'on remplace dans l'assiette.
    """
    t = _lire(2005, "DR1IFF")[["DR1IFDCD", "DR1IGRMS", "DR1IKCAL"]].dropna().set_axis(["code", "g", "kcal"], axis=1)
    e = table[EN_GRAMMES].reindex(t["code"].astype(int)).fillna(0).mul(t["g"].to_numpy() / 100 * config.GRAMMES_PAR_ONCE, axis=0)
    prefixe = (t["code"] // 1e6).astype(int).to_numpy()
    familles = {"rouge": (21, 22, 23), "charcuterie": (22, 25), "volaille": (24,), "poisson": (26,), "legumineuses": (41,), "noix": (42,)}
    sortie = {}
    for k, codes in familles.items():
        seul = np.isin(prefixe, codes) & (e[k].to_numpy() > 0) & (e.drop(columns=k).sum(axis=1).to_numpy() < 0.05 * e[k].to_numpy())
        sortie[k] = float(t["kcal"].to_numpy()[seul].sum() / e[k].to_numpy()[seul].sum())
    return sortie


def construire() -> None:
    v = valider_derivation()
    v.round(4).to_csv(VALIDATION, index=False)
    rouge = v[v["aliment"] == "rouge"]
    if (rouge["correlation"] < 0.95).any() or (rouge["ecart_moyen_pct"].abs() > 5).any():
        raise ValueError(f"dérivation de la viande non validée (protocole, partie 4) :\n{rouge}")
    t, flux = cohorte()
    t3, flux3 = cohorte_iii()
    for d, chemin in ((t, COHORTE), (t3, COHORTE_III)):
        r = d.select_dtypes("float").columns
        d.assign(**d[r].round(4)).to_parquet(chemin, compression="zstd", index=False)
    pd.Series(kcal_par_gramme(table_fped()), name="kcal_par_g").round(3).rename_axis("aliment").to_csv(KCAL)
    pd.concat([flux, flux3]).to_csv(config.PROCESSED / "etude_flux.csv", index=False)
