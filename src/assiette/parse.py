"""Mise à plat des sources brutes en tables propres."""

from __future__ import annotations

import io
import json
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

from . import config

# --- Consommation (FAO, via Our World in Data) ------------------------------------------------


def owid(nom: str) -> pd.DataFrame:
    """Table longue : lieu, annee, poste, valeur."""
    t = pd.read_csv(config.RAW / "owid" / f"{nom}.csv")
    t = t.rename(columns={"Entity": "lieu", "Code": "code", "Year": "annee"})
    long = t.melt(["lieu", "code", "annee"], var_name="poste", value_name="valeur")
    return long.dropna(subset=["valeur"]).reset_index(drop=True)


# --- Composition des aliments (USDA) ----------------------------------------------------------


def _lire(z: zipfile.ZipFile, nom: str, **k) -> pd.DataFrame:
    chemin = next(n for n in z.namelist() if n.endswith("/" + nom) or n == nom)
    return pd.read_csv(io.BytesIO(z.read(chemin)), low_memory=False, **k)


def sr_legacy(chemin: Path | None = None) -> pd.DataFrame:
    """Un aliment par ligne, teneurs pour 100 g."""
    voulus = {**{k: v[0] for k, v in config.NUTRIMENTS.items()}, **config.AUTRES_NUTRIMENTS}
    with zipfile.ZipFile(chemin or config.RAW / "usda" / "sr_legacy.zip") as z:
        aliments = _lire(z, "food.csv")[["fdc_id", "description", "food_category_id"]]
        ndb = _lire(z, "sr_legacy_food.csv")
        categories = _lire(z, "food_category.csv").set_index("id")["description"]
        teneurs = _lire(z, "food_nutrient.csv", usecols=["fdc_id", "nutrient_id", "amount"])
    large = (teneurs[teneurs["nutrient_id"].isin(voulus)]
             .pivot_table(index="fdc_id", columns="nutrient_id", values="amount", aggfunc="first")
             .rename(columns=voulus))
    t = aliments.merge(ndb, on="fdc_id").merge(large, left_on="fdc_id", right_index=True, how="left")
    t["categorie"] = t["food_category_id"].map(categories)
    return t.rename(columns={"NDB_number": "ndb"}).drop(columns="food_category_id")


def sr11(chemin: Path | None = None) -> pd.DataFrame:
    """Édition 1997 de la même base : ndb, code, valeur, nombre d'analyses."""
    with zipfile.ZipFile(chemin or config.RAW / "usda" / "sr11.zip") as z:
        brut = z.read(next(n for n in z.namelist() if n.lower().endswith("nut_data.txt")))
    t = pd.read_csv(io.BytesIO(brut), sep="^", header=None, quotechar="~", encoding="latin-1",
                    names=["ndb", "code", "valeur", "analyses", "erreur", "origine"], index_col=False)
    return t[["ndb", "code", "valeur", "analyses"]]


# --- NHANES -----------------------------------------------------------------------------------

VARIABLES = {
    "DEMO": ["RIAGENDR", "RIDAGEYR", "RIDRETH1", "DMDEDUC2", "INDFMPIR", "RIDEXPRG", "SDMVPSU", "SDMVSTRA"],
    "DR1TOT": ["WTDRD1", "DR1DRSTZ", "DR1TKCAL", "DR1TSFAT", "DR1TFIBE", "DR1TALCO", "DR1TIRON",
               "DR1TZINC", "DR1TVB12"],
    "DR2TOT": ["DR2DRSTZ", "DR2TKCAL", "DR2TSFAT", "DR2TFIBE", "DR2TALCO", "DR2TIRON", "DR2TZINC", "DR2TVB12"],
    "SMQ": ["SMQ020", "SMQ040"], "BMX": ["BMXBMI"], "DIQ": ["DIQ010"], "BPQ": ["BPQ020", "BPQ100D", "BPQ090D"],
    "MCQ": ["MCQ160B", "MCQ160C", "MCQ160E", "MCQ160F", "MCQ220"],
    "PAQ": ["PAQ650", "PAQ665", "PAD200", "PAD320"], "CBC": ["LBXHGB"], "TCHOL": ["LBXTC"],
}
FPED = ["PF_MEAT", "PF_CUREDMEAT", "PF_POULT", "PF_SEAFD_HI", "PF_SEAFD_LOW", "PF_LEGUMES", "PF_NUTSDS",
        "F_TOTAL", "V_TOTAL", "G_WHOLE", "ADD_SUGARS"]


def mortalite(chemin: Path) -> pd.DataFrame:
    """Fichier à largeur fixe du NCHS ; « . » signifie sans objet."""
    champs = {"SEQN": (0, 6), "eligible": (14, 15), "deces": (15, 16), "cause": (16, 19), "mois": (45, 48)}
    t = pd.read_fwf(chemin, colspecs=list(champs.values()), names=list(champs), na_values=["."])
    return t.apply(pd.to_numeric, errors="coerce")


def _xpt(annee: int, nom: str) -> pd.DataFrame:
    t = pd.read_sas(config.RAW / "nhanes" / f"{annee}_{nom}.xpt")
    # Le format SAS transport code le zéro par un nombre minuscule (5e-79).
    n = t.select_dtypes("number").columns
    t[n] = t[n].mask(t[n].abs() < 1e-70, 0.0)
    return t[["SEQN"] + [v for v in VARIABLES[nom] if v in t]]


def nhanes_cycle(annee: int) -> pd.DataFrame:
    import pyreadstat

    t = _xpt(annee, "DEMO")
    for nom in list(VARIABLES)[1:]:
        t = t.merge(_xpt(annee, nom), on="SEQN", how="left", validate="one_to_one")
    for j in (1, 2):
        sas = next((config.RAW / "nhanes" / f"{annee}_FPED{j}").glob("*.sas7bdat"))
        f, _ = pyreadstat.read_sas7bdat(str(sas))
        t = t.merge(f[["SEQN"] + [f"DR{j}T_{v}" for v in FPED]], on="SEQN", how="left", validate="one_to_one")
    t = t.merge(mortalite(config.RAW / "nhanes" / f"{annee}_MORT.dat"), on="SEQN", how="left",
                validate="one_to_one")
    return t.assign(cycle=annee).reindex(columns=_colonnes())


def _colonnes() -> list[str]:
    c = ["SEQN", "cycle"] + [v for vs in VARIABLES.values() for v in vs]
    return c + [f"DR{j}T_{v}" for j in (1, 2) for v in FPED] + ["eligible", "deces", "cause", "mois"]


# --- Discours ---------------------------------------------------------------------------------


def ngrams() -> pd.DataFrame:
    """Fréquence de chaque expression dans les livres numérisés, par année."""
    lignes = []
    for f in sorted((config.RAW / "ngrams").glob("*.json")):
        corpus, mot = f.stem.split("_", 1)
        for serie in json.loads(f.read_text(encoding="utf-8")):
            v = np.asarray(serie["timeseries"])
            lignes.append(pd.DataFrame({"corpus": corpus, "expression": mot.replace("_", " "),
                                        "annee": 1900 + np.arange(len(v)), "frequence": v}))
    return pd.concat(lignes, ignore_index=True)


def mettre_a_plat() -> None:
    config.INTERIM.mkdir(parents=True, exist_ok=True)
    for nom in config.OWID:
        owid(nom).to_parquet(config.INTERIM / f"{nom}.parquet")
    sr_legacy().to_parquet(config.INTERIM / "sr_legacy.parquet")
    sr11().to_parquet(config.INTERIM / "sr11.parquet")
    pd.concat([nhanes_cycle(a) for a in config.CYCLES], ignore_index=True).to_parquet(
        config.INTERIM / "nhanes_brut.parquet")
    ngrams().to_parquet(config.INTERIM / "ngrams.parquet")
