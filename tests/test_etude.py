"""L'outillage de l'article, sur des données dont on connaît la vérité."""

import numpy as np
import pandas as pd
import pytest

from assiette import cox, etude_donnees as D, etude_modele as M


def population(n=20000, effet=np.log(2), confusion=0.0, bruit=1.5, graine=0):
    """Habitude vraie, deux rappels bruités, deux causes de décès partageant une confusion non mesurée."""
    rng = np.random.default_rng(graine)
    z, u = rng.normal(size=n), rng.normal(size=n)
    habitude = 0.4 * z + 0.5 * u + rng.normal(0, 0.8, n)
    j = [habitude + rng.normal(0, bruit, n) for _ in range(2)]
    h1, h2 = 0.004 * np.exp(effet * habitude + confusion * u + 0.3 * z), 0.004 * np.exp(confusion * u + 0.3 * z)
    d1, d2 = rng.exponential(1 / h1), rng.exponential(1 / h2)
    fin = np.minimum(np.minimum(d1, d2), 60)
    deux = rng.random(n) < 0.7
    return pd.DataFrame({"z": z, "vrai": habitude, "j1": j[0], "j2": np.where(deux, j[1], np.nan), "entree": rng.uniform(0, 40, n),
                         "coeur": (d1 <= fin), "accident": (d2 <= fin), "poids": rng.uniform(1, 3, n), "strate": rng.integers(0, 40, n),
                         "grappe": rng.integers(0, 2, n)}).assign(sortie=lambda t: t["entree"] + fin)


def ajuste(p, exposition):
    x = pd.DataFrame({"viande": np.asarray(exposition), "z": p["z"]})
    return M.joint(x, p["entree"], p["sortie"], {"coeur": p["coeur"].to_numpy(), "accident": p["accident"].to_numpy()},
                   p["poids"], p["strate"], p["grappe"], ["viande"])


def test_calibration_retablit_l_effet_attenue():
    p = population(60000)
    c, h = M.calibrer(p[["j1"]], p[["j2"]].set_axis(["j1"], axis=1), p[["z"]], p["poids"])
    brut = ajuste(p, p[["j1", "j2"]].mean(axis=1)).combinaison({("coeur", "viande"): 1})[0]
    calibre = ajuste(p, h["j1"]).combinaison({("coeur", "viande"): 1})[0]
    assert brut < 0.4                                                    # vérité : 0,69
    assert calibre == pytest.approx(np.log(2), abs=0.08)
    vraie = 0.25 + 0.64                                                  # variance de l'habitude à z égal
    assert c.fiabilite(1)["j1"] == pytest.approx(vraie / (vraie + 2.25), abs=0.02)


def test_calibration_sans_effet_ne_cree_rien():
    p = population(20000, effet=0.0, graine=3)
    _, h = M.calibrer(p[["j1"]], p[["j2"]].set_axis(["j1"], axis=1), p[["z"]], p["poids"])
    b, v = ajuste(p, h["j1"]).combinaison({("coeur", "viande"): 1})
    assert abs(b / np.sqrt(v)) < 2.5


def test_calibration_non_parametrique_et_deux_parties():
    """Consommation épisodique : beaucoup de zéros, quantités étalées. Les deux méthodes doivent retrouver l'habitude."""
    rng = np.random.default_rng(1)
    n = 6000
    z, u1, u2 = rng.normal(size=n), rng.normal(0, 0.8, n), rng.normal(0, 0.4, n)
    proba, mu = 1 / (1 + np.exp(-(0.2 + 0.3 * z + u1))), 1.0 + 0.1 * z + u2
    jour = lambda: (rng.random(n) < proba) * np.exp(mu + rng.normal(0, 0.5, n))
    vrai = proba * np.exp(mu + 0.125)
    a, b, zz = pd.Series(jour()), pd.Series(jour()), pd.DataFrame({"z": z})
    pente = lambda x: np.polyfit(x, vrai, 1)[0]
    assert pente(a) < 0.4
    assert pente(M.calibrer_courbe(a, b, zz, np.ones(n))) == pytest.approx(1, abs=0.12)
    q, h = M.deux_parties(a, b, zz, np.ones(n), points=9)
    assert q["converge"] and pente(h) == pytest.approx(1, abs=0.12)
    assert np.exp(q["log_sd_proba"]) == pytest.approx(0.8, abs=0.25)
    assert h.mean() == pytest.approx(vrai.mean(), rel=0.05)


def test_contraste_annule_une_confusion_commune():
    """La viande n'a aucun effet, la confusion touche les deux causes : chaque cause ressort, pas leur différence."""
    p = population(40000, effet=0.0, confusion=0.8, graine=5)
    m = ajuste(p, p["vrai"])
    seul, contraste = m.combinaison({("coeur", "viande"): 1}), m.combinaison({("coeur", "viande"): 1, ("accident", "viande"): -1})
    assert seul[0] / np.sqrt(seul[1]) > 4
    assert abs(contraste[0] / np.sqrt(contraste[1])) < 2.5
    p = population(40000, effet=0.5, confusion=0.8, graine=5)
    b, v = ajuste(p, p["vrai"]).combinaison({("coeur", "viande"): 1, ("accident", "viande"): -1})
    assert b == pytest.approx(0.5, abs=0.12) and b / np.sqrt(v) > 4


def test_covariance_entre_causes():
    """Deux fois la même issue : le contraste est nul, et sa variance aussi. L'indépendance dirait l'inverse."""
    p = population(5000)
    x = p[["vrai", "z"]]
    m = M.joint(x, p["entree"], p["sortie"], {"a": p["coeur"].to_numpy(), "b": p["coeur"].to_numpy()}, p["poids"], p["strate"], p["grappe"], ["vrai"])
    b, v = m.combinaison({("a", "vrai"): 1, ("b", "vrai"): -1})
    assert b == pytest.approx(0) and v == pytest.approx(0, abs=1e-12)
    seul = cox.ajuster(x, p["entree"], p["sortie"], p["coeur"], p["poids"], p["strate"], p["grappe"])
    assert m.combinaison({("a", "vrai"): 1})[1] == pytest.approx(seul.variance[0, 0])


def test_bootstrap_de_grappes_d_accord_avec_la_linearisation():
    p = population(4000, graine=2)
    f = lambda w: cox.ajuster(p.loc[w > 0, ["vrai", "z"]], p["entree"][w > 0], p["sortie"][w > 0], p["coeur"][w > 0], (p["poids"] * w)[w > 0]).beta[0]
    b = [f(M.tirage_grappes(p["strate"], p["grappe"], np.random.default_rng(i))) for i in range(150)]
    e = cox.ajuster(p[["vrai", "z"]], p["entree"], p["sortie"], p["coeur"], p["poids"], p["strate"], p["grappe"]).rapport("vrai")["erreur"]
    assert np.std(b) == pytest.approx(e, rel=0.25)


def test_poids_de_rao_wu():
    s, g = np.repeat([1, 2], 6), np.tile([1, 1, 2, 2, 3, 3], 2)
    w = np.mean([M.tirage_grappes(s, g, np.random.default_rng(i)) for i in range(3000)], axis=0)
    assert w == pytest.approx(np.ones(12), abs=0.06)


def test_imputation_retrouve_les_coefficients():
    """Trous dépendant d'une covariable observée : les cas complets sont biaisés sur la moyenne, l'imputation non."""
    rng = np.random.default_rng(0)
    n = 8000
    a = rng.normal(size=n)
    b = 0.8 * a + rng.normal(0, 0.6, n)
    t = pd.DataFrame({"b": np.where(rng.random(n) < 1 / (1 + np.exp(-a)), np.nan, b), "c": rng.normal(size=n)})
    jeux = M.imputer(t, ["b", "c"], pd.DataFrame({"a": a}), jeux=5)
    assert t["b"].mean() < b.mean() - 0.2
    assert np.mean([j["b"].mean() for j in jeux]) == pytest.approx(b.mean(), abs=0.04)
    assert np.mean([np.polyfit(a, j["b"], 1)[0] for j in jeux]) == pytest.approx(0.8, abs=0.04)
    vu = t["b"].notna()
    assert all((j["b"][vu] == t["b"][vu]).all() for j in jeux) and jeux[0]["b"].isna().sum() == 0
    assert not jeux[0]["b"].equals(jeux[1]["b"])


def test_rubin():
    r = M.rubin([1.0, 1.0, 1.0], [0.04, 0.04, 0.04], 100)
    assert (r["beta"], r["erreur"], r["ddl"]) == pytest.approx((1, 0.2, 100))
    r = M.rubin([0.8, 1.0, 1.2], [0.04] * 3, 100)
    assert r["erreur"] == pytest.approx(np.sqrt(0.04 + 4 / 3 * 0.04)) and r["ddl"] < 20


def test_holm_et_valeur_e():
    assert M.holm([0.01, 0.04, 0.03]) == pytest.approx([0.03, 0.06, 0.06])
    assert M.valeur_e(2.0) == pytest.approx(2 + np.sqrt(2)) == pytest.approx(M.valeur_e(0.5))
    assert M.valeur_e(1.0) == 1
    assert M.stouffer([1.96], [3])["p"] == pytest.approx(0.05, abs=1e-3)


def test_risque_cumule_a_la_main():
    h = M.risque_cumule([0, 0, 0, 1], [1, 2, 3, 3], [True, True, False, False])
    assert h == pytest.approx([1 / 3, 1 / 3 + 1 / 3, 1 / 3 + 1 / 3, 1 / 3])


def test_decoupage_conserve_temps_et_deces():
    p = pd.DataFrame({"entree": [600.0, 900, 700], "sortie": [700.0, 1000, 900], "deces": [1, 0, 1], "cause": [4, 0, 1]})
    d = M.decouper(p, 70)
    assert (d["sortie"] - d["entree"]).sum() == (p["sortie"] - p["entree"]).sum()
    assert d["deces"].sum() == 2 and d.loc[d["deces"] == 1, "tardif"].tolist() == [0, 1]


def test_derivation_de_la_viande():
    table = pd.DataFrame({"rouge": [3.0, 2.0, 0.0]}, index=[21101000, 21102000, 61101000])
    a = pd.DataFrame({"SEQN": [1, 1, 2, 3], "code": [21101000, 61101000, 21109999, 99999999], "grammes": [50, 100, 200, 100]})
    r = D.deriver(a, table)["rouge"]
    assert r.tolist() == pytest.approx([1.5, 5.0, 0.0])       # code inconnu : moyenne de sa famille ; famille inconnue : zéro


def test_tabac():
    f = lambda *v: [pd.Series([x]) for x in v]
    fume = D.tabac(*f(False, True, False, 20.0, 10.0, np.nan, np.nan, 60.0)).iloc[0]
    assert (fume["paquets_annees"], fume["annees_arret"], fume["fumeur"]) == (20, 0, 1)
    ancien = D.tabac(*f(False, False, True, 20.0, np.nan, 40.0, 20.0, 60.0)).iloc[0]
    assert (ancien["paquets_annees"], ancien["annees_arret"]) == (20, 20)
    jamais = D.tabac(*f(True, False, False, np.nan, np.nan, np.nan, np.nan, 60.0)).iloc[0]
    assert (jamais["paquets_annees"], jamais["annees_arret"]) == (0, 0)
    assert np.isnan(D.tabac(*f(False, True, False, 20.0, np.nan, np.nan, np.nan, 60.0)).iloc[0]["paquets_annees"])


def test_positions_sas():
    assert D._positions("DATA;\n INFILE X;\n INPUT\n   SEQN 1-5\n   HSSEX 15\n;") == {"SEQN": (0, 5), "HSSEX": (14, 15)}


# --- Le manuscrit --------------------------------------------------------------------------------


def _article(monkeypatch):
    from assiette import config
    monkeypatch.syspath_prepend(str(config.RACINE / "article"))
    import verifier_chiffres
    return verifier_chiffres


def test_manuscrit_conforme_aux_resultats(monkeypatch):
    assert _article(monkeypatch).main() == 0


def test_un_chiffre_tape_a_la_main_est_vu(monkeypatch):
    v = _article(monkeypatch)
    assert v.nombres("HR 1.337 [@pan2012], <<o(P)>>, Table S2 and `x9`; 12,345 adults") == ["1.337", "12,345"]


def test_une_affirmation_fausse_est_vue(monkeypatch):
    v = _article(monkeypatch)
    c = v.R.contexte()
    c["REP"] = c["REP"] | {"combined_p": 0.01}
    assert not v.affirmations(c)["l'alarme des accidents n'est pas confirmée"]


def test_puissance_de_la_replication():
    from assiette import etude
    c = lambda b, e: {"observed": {"hr": {"rouge": {"accident": {"beta": b, "erreur": e}}}, "deaths": {"accident": 100}}}
    s = lambda b, e: {"main": c(b, e)["observed"]}
    r = etude.puissance({"exploratory_2005_2014": c(0.0, 0.1), "replication_1999_2004": c(0.0, 0.1)}, s(0.0, 0.1))
    assert r["power_stouffer"] == pytest.approx(0.05, abs=1e-3) and r["heterogeneity_p"] == pytest.approx(1)
    r = etude.puissance({"exploratory_2005_2014": c(0.28, 0.1), "replication_1999_2004": c(0.28, 0.1 * 2 ** 0.5)}, s(0.28, 0.1 * 2 ** 0.5))
    assert r["power_stouffer"] == pytest.approx(0.80, abs=0.01)       # 2,8 erreurs-types : 80 %
    assert np.log(r["inverse_variance"]["rr"]) == pytest.approx(0.28)
