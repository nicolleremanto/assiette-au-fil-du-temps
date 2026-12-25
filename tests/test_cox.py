import numpy as np
import pandas as pd
import pytest

from assiette import cox


def donnees(n=1500, graine=1):
    rng = np.random.default_rng(graine)
    x = pd.DataFrame({"a": rng.normal(size=n), "b": rng.integers(0, 2, n).astype(float)})
    entree = rng.uniform(0, 30, n)
    duree = rng.exponential(1 / (0.02 * np.exp(0.5 * x["a"] - 0.7 * x["b"])))
    return x, entree, entree + np.minimum(duree, 40), duree <= 40


def test_retrouve_les_effets_introduits():
    m = cox.ajuster(*donnees(6000))
    assert m.beta == pytest.approx([0.5, -0.7], abs=0.08)


def test_identique_a_statsmodels():
    """Contre-vérification par une implémentation indépendante, avec entrées différées."""
    hazard = pytest.importorskip("statsmodels.duration.hazard_regression")
    x, e, s, d = donnees()
    ref = hazard.PHReg(s, x, status=d.astype(int), entry=e, ties="breslow").fit()
    m = cox.ajuster(x, e, s, d)
    assert m.beta == pytest.approx(ref.params, abs=1e-6)
    assert np.sqrt(np.diag(m.variance)) == pytest.approx(ref.bse, abs=1e-6)


def test_poids_entiers_equivalent_a_dupliquer():
    x, e, s, d = donnees(600)
    w = np.random.default_rng(0).integers(1, 4, 600)
    i = np.repeat(np.arange(600), w)
    double = cox.ajuster(x.iloc[i], e[i], s[i], d[i])
    assert cox.ajuster(x, e, s, d, poids=w).beta == pytest.approx(double.beta, abs=1e-6)


def test_changer_d_unite_change_beta_en_proportion():
    x, e, s, d = donnees(800)
    m, k = cox.ajuster(x, e, s, d), cox.ajuster(x.assign(a=x["a"] / 100), e, s, d)
    assert k.beta[0] == pytest.approx(100 * m.beta[0], rel=1e-5)


def test_grappes_identiques_elargissent_l_intervalle():
    """Copier dix fois chaque personne n'apporte aucune information : le plan doit le voir."""
    x, e, s, d = donnees(500)
    i, copie = np.repeat(np.arange(500), 10), np.tile(np.arange(10), 500)
    e2, s2 = e[i] + copie * 1e-7, s[i] + copie * 1e-7
    naif = cox.ajuster(x.iloc[i], e2, s2, d[i])
    plan = cox.ajuster(x.iloc[i], e2, s2, d[i], np.ones(len(i)), np.zeros(len(i)), i)
    assert plan.rapport("a")["erreur"] > 2.5 * naif.rapport("a")["erreur"]


def test_contraste_est_la_difference_des_effets():
    x, e, s, d = donnees()
    m = cox.ajuster(x, e, s, d)
    assert m.contraste("b", "a")["beta"] == pytest.approx(m.beta[1] - m.beta[0])


def test_variable_constante_refusee():
    x, e, s, d = donnees(200)
    with pytest.raises(ValueError, match="constante"):
        cox.ajuster(x.assign(c=1.0), e, s, d)


def test_regression_exacte_sans_bruit():
    rng = np.random.default_rng(0)
    x = pd.DataFrame({"a": rng.normal(size=200)})
    b, _ = cox.regression(3 + 2 * x["a"], x, rng.uniform(1, 5, 200), rng.integers(0, 10, 200), rng.integers(0, 2, 200))
    assert b.tolist() == pytest.approx([3, 2])


def test_variance_de_plan_a_la_main():
    """Une strate, deux grappes de totaux 1 et 3 : 2/(2−1) × [(1−2)² + (3−2)²] = 4."""
    v = cox.variance_de_plan(np.array([[1.0], [2.0], [1.0]]), [0, 0, 0], [1, 2, 2])
    assert v[0, 0] == pytest.approx(4)


def test_categorie_sans_deces():
    """Aucun décès dans une catégorie : son coefficient est infini, les autres doivent rester justes."""
    x, e, s, d = donnees(3000)
    vide = np.random.default_rng(5).random(3000) < 0.05
    strates, grappes = np.arange(3000) % 30, np.arange(3000) % 60 // 30
    avec = cox.ajuster(x.assign(vide=vide.astype(float)), e, s, d & ~vide, np.ones(3000), strates, grappes).rapport("a")
    sans = cox.ajuster(x[~vide], e[~vide], s[~vide], d[~vide], np.ones((~vide).sum()), strates[~vide], grappes[~vide]).rapport("a")
    assert avec["beta"] == pytest.approx(sans["beta"], abs=1e-3)
    assert avec["erreur"] == pytest.approx(sans["erreur"], rel=0.02)
