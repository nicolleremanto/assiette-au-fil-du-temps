"""Données fabriquées : les tests n'ont besoin d'aucun téléchargement."""

import numpy as np
import pandas as pd
import pytest

from assiette import features


def fabriquer_adultes(n=4000, effet_rouge=0.0, graine=0):
    """Population fictive dont on connaît les effets : le tabac double le risque de décès."""
    rng = np.random.default_rng(graine)
    fumeur = (rng.random(n) < 0.25).astype(int)
    rouge = np.maximum(rng.normal(50 + 25 * fumeur, 40, n), 0)      # les fumeurs mangent plus de viande
    age = rng.integers(25, 85, n).astype(float)
    risque = 1.5e-4 * np.exp(0.085 * (age - 40) + np.log(2) * fumeur + effet_rouge * rouge / 100)
    duree = rng.exponential(1 / risque)
    mois = np.minimum(duree, 120)
    deces = (duree <= 120).astype(int)
    f = {c: rng.random(n) for c in ("f_total_e", "v_total_e", "g_whole_e", "add_sugars_e")}
    return pd.DataFrame({
        "seqn": np.arange(n), "rouge": rouge, "charcuterie": rng.exponential(25, n), "noix": rng.exponential(10, n),
        "volaille": rng.exponential(40, n), "poisson_g": rng.exponential(20, n), "legumineuses": rng.exponential(15, n),
        "fumeur": fumeur, "ancien_fumeur": ((rng.random(n) < 0.3) & (fumeur == 0)).astype(int),
        "age": age, "femme": rng.integers(0, 2, n), "kcal": rng.normal(2000, 400, n), "alcool_g": rng.exponential(8, n),
        "cycle": rng.choice([2005, 2009, 2013], n), "origine": rng.integers(1, 6, n), "etudes": rng.integers(1, 6, n),
        "revenu": rng.uniform(0, 5, n), "revenu_manquant": (rng.random(n) < 0.1).astype(int),
        "actif": rng.integers(0, 2, n), "imc": rng.normal(28, 5, n),
        **{c: (rng.random(n) < 0.1).astype(int) for c in ("diabete", "hypertension", "maladie_cardiaque", "cancer_ancien")},
        "mois": np.maximum(mois, 0.5), "deces": deces, "cause": deces * rng.choice([1, 2, 3, 4, 10], n),
        "poids": rng.uniform(4e4, 7e4, n), "strate": rng.integers(0, 30, n), "grappe": rng.integers(1, 3, n),
        "satures_pct": rng.normal(11, 3, n), "satures_g": rng.normal(25, 8, n), "fibres_g_e": rng.normal(8, 2, n),
        "fibres_g": rng.normal(16, 5, n), "fer_mg": rng.normal(13, 4, n), "zinc_mg": rng.normal(10, 3, n),
        "b12_ug": rng.normal(4, 1.5, n), "deux_jours": True, **f})


@pytest.fixture(scope="session")
def adultes():
    return fabriquer_adultes()


def aliment(description, categorie="Vegetables and Vegetable Products", energie=100.0, part=0.1, fdc=1, **k):
    """Aliment qui couvre « part » des apports de référence pour 100 g, dans chaque nutriment."""
    ligne = {"fdc_id": fdc, "ndb": fdc, "description": description, "categorie": categorie, "energie": energie,
             "eau": 50.0, "proteines": 5.0, "satures": 1.0, "fibres": 2.0, "sodium": 10.0, "acide_folique": 0.0}
    return {**ligne, **{n: part * features.REFERENCES[n] for n in features.NOMS_NUTRIMENTS}, **k}
