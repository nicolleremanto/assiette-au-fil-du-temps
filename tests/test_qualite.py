"""Un contrôle qui ne se déclenche jamais ne contrôle rien : chacun est essayé sur une anomalie."""

import numpy as np
import pandas as pd
import pytest

from assiette import config, features, litterature, quality
from conftest import aliment, fabriquer_adultes


def regime(manque=1.0):
    postes = [p for ps in config.FAMILLES.values() for p in ps]
    return pd.DataFrame([{"lieu": lieu, "annee": a, "poste": p, "valeur": 100.0 * (manque if p == "Wheat" else 1)}
                         for lieu in config.PAYS for a in (1961, 1962) for p in postes])


def macro():
    n = len([p for ps in config.FAMILLES.values() for p in ps])
    return pd.DataFrame([{"lieu": lieu, "annee": a, "poste": "Fat", "valeur": 100.0 * n}
                         for lieu in config.PAYS for a in (1961, 1962)])


def test_postes():
    assert quality.postes_ranges(regime())["statut"] == quality.OK
    nouveau = regime().replace({"poste": {"Rice": "Quinoa"}})
    assert quality.postes_ranges(nouveau)["statut"] == quality.ECHEC


def test_calories_manquantes():
    assert quality.regime_contre_macro(regime(), macro())[0]["statut"] == quality.OK
    assert quality.regime_contre_macro(regime(-3), macro())[0]["statut"] == quality.ECHEC


def test_rupture_de_methode():
    rng = np.random.default_rng(0)
    annees = np.arange(1990, 2021)

    def table(saut):
        v = 50 + np.cumsum(rng.normal(0, 0.3, len(annees))) + saut * (annees >= 2010)
        return pd.concat([pd.DataFrame({"lieu": lieu, "annee": annees, "poste": p, "valeur": v if p == "Pigmeat" else 1.0})
                          for lieu in config.PAYS for p in ("Beef and buffalo", "Pigmeat", "Sheep and goat", "Poultry")])
    assert quality.rupture_fao(table(8))["statut"] == quality.ALERTE


def test_teneurs_impossibles():
    t = pd.DataFrame([aliment("x")])
    assert quality.energie_calculee(t)["statut"] == quality.OK
    assert quality.energie_calculee(t.assign(energie=1200))["statut"] == quality.ECHEC
    assert quality.energie_calculee(t.assign(fer=-1.0))["statut"] == quality.ECHEC


def test_couverture():
    t = pd.DataFrame([aliment("x")] * 10)
    assert quality.couverture_nutriments(t)["statut"] == quality.OK
    assert quality.couverture_nutriments(t.assign(zinc=np.nan))["statut"] == quality.ECHEC


def test_aliments_repere():
    noms = {"Spinach, raw": "peu transformé", "Apples, raw, with skin": "peu transformé", "Lentils, raw": "peu transformé",
            "Beef, ground, 80% lean meat / 20% fat, raw": "peu transformé", "Cheese, cheddar": "transformé",
            "Spinach, canned": "transformé", "Snacks, potato chips, plain, salted": "ultra-transformé",
            "Frankfurter, beef, heated": "ultra-transformé", "Candies, milk chocolate": "ultra-transformé"}
    t = pd.DataFrame({"description": list(noms), "niveau": list(noms.values())})
    assert quality.aliments_repere(t)["statut"] == quality.OK
    assert quality.aliments_repere(t.assign(niveau=features.BRUT))["statut"] == quality.ECHEC


@pytest.mark.parametrize("nom, abime", [
    ("population représentée", lambda p: p.assign(poids=p["poids"] / 100)),
    ("variables d'intérêt complètes", lambda p: p.assign(rouge=p["rouge"].mask(p.index < 3))),
    ("mortalité plausible", lambda p: p.assign(deces=1)),
    ("les défunts étaient plus âgés", lambda p: p.assign(age=50.0)),
    ("au moins deux grappes par strate", lambda p: p.assign(grappe=1)),
    ("cause renseignée pour chaque décès", lambda p: p.assign(cause=0)),
])
def test_nhanes(adultes, nom, abime):
    controle = lambda t: {c["contrôle"]: c["statut"] for c in quality.nhanes(t)}[nom]
    assert controle(adultes) == quality.OK
    assert controle(abime(adultes)) != quality.OK


def test_cause_absente_d_un_cycle(adultes, monkeypatch):
    """Aurait bloqué la publication : aucun accident dans des cycles qu'on croyait détaillés."""
    recent = adultes.assign(cycle=2017, cause=adultes["cause"].where(adultes["cause"].isin([0, 1, 2]), 10))
    p = pd.concat([adultes, recent], ignore_index=True)
    assert quality.causes_codees(p)["statut"] == quality.OK
    monkeypatch.setattr(config, "DERNIER_CYCLE_DETAILLE", 2017)
    c = quality.causes_codees(p)
    assert c["statut"] == quality.ECHEC and "accident (code 4) en 2017" in c["commentaire"]


def test_temoin_positif():
    p = fabriquer_adultes(12000, graine=5)
    assert quality.tabac_retrouve(p)["statut"] == quality.OK
    melange = p.assign(fumeur=p["fumeur"].sample(frac=1, random_state=0).to_numpy())
    assert quality.tabac_retrouve(melange)["statut"] == quality.ECHEC


def test_citation_introuvable():
    assert quality.citations("rien")["statut"] == quality.ECHEC
    assert len(litterature.pmids()) >= 20


def test_citation_modifiee_apres_le_controle(monkeypatch):
    """Sans les résumés, un extrait retouché ne doit pas profiter du contrôle passé."""
    v = litterature.extraits().assign(trouve=True)
    assert quality.citations(None, v)["statut"] == quality.OK
    retouche = litterature.CONSTATS.copy()
    retouche.loc[0, "extrait"] += " or so"
    monkeypatch.setattr(litterature, "CONSTATS", retouche)
    assert quality.citations(None, v)["statut"] == quality.ECHEC


def test_calories_manquantes_ailleurs():
    """Un pays non étudié, mal agrégé à la source, est signalé sans bloquer."""
    plus = lambda t, v: pd.concat([t, t[t["lieu"] == "France"].assign(lieu="Niger", valeur=lambda d: d["valeur"] * v)])
    assert quality.regime_contre_macro(plus(regime(), 1), plus(macro(), 1))[1]["statut"] == quality.OK
    assert quality.regime_contre_macro(plus(regime(), 0.5), plus(macro(), 1))[1]["statut"] == quality.ALERTE


def test_relecture():
    lue = pd.DataFrame({"ndb": range(75), "description": "x", "relecture": features.BRUT})
    assert quality.relecture(lue.rename(columns={"relecture": "niveau"}), lue)["statut"] == quality.OK
    faux = lue.assign(relecture=[features.ULTRA] * 40 + [features.BRUT] * 35).assign(niveau=features.BRUT)
    assert quality.relecture(faux[["ndb", "niveau"]], faux.drop(columns="niveau"))["statut"] == quality.ECHEC


def test_series_discours():
    n = pd.DataFrame({"corpus": "en", "expression": ["a", "a", "b"], "annee": [1, 2, 1]})
    p = pd.DataFrame({"annee": [1, 1], "requete": ["viande_rouge", "viande_rouge_risque"], "articles": [5, 9]})
    assert [c["statut"] for c in quality.series_discours(n, p)] == [quality.ECHEC, quality.ECHEC]


def test_doublon():
    t = pd.DataFrame({"a": [1, 1]})
    assert quality.unicite(t, ["a"], "x")["statut"] == quality.ECHEC
