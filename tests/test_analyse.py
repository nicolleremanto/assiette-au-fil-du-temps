import numpy as np
import pandas as pd
import pytest

from assiette import analyse, config, cox
from conftest import fabriquer_adultes


def test_confusion_corrigee_par_l_ajustement():
    """La viande n'a aucun effet ici, mais les fumeurs en mangent plus : l'ajustement doit l'effacer."""
    p = fabriquer_adultes(12000, 0.0, graine=3)
    x = analyse.exposition(p)
    brut = analyse.mortalite(p, x.join(analyse.covariables(p, "+ milieu social"))).rapport("rouge")
    ajuste = analyse.mortalite(p, x.join(analyse.covariables(p))).rapport("rouge")
    assert brut["bas"] > 1
    assert ajuste["bas"] < 1 < ajuste["haut"]


def test_effet_reel_retrouve():
    p = fabriquer_adultes(12000, np.log(2), graine=4)
    r = analyse.mortalite(p, analyse.exposition(p).join(analyse.covariables(p))).rapport("rouge")
    assert r["bas"] < 2 < r["haut"] and r["bas"] > 1.3


def test_attenuation():
    """Variances égales entre et au sein des personnes : deux jours en captent les deux tiers."""
    rng = np.random.default_rng(0)
    habitude = rng.normal(0, 1, 60000)
    p = pd.DataFrame({f"rouge_j{j}": habitude + rng.normal(0, 1, 60000) for j in (1, 2)})
    assert analyse.attenuation(p, "rouge") == pytest.approx(2 / 3, abs=0.02)
    bruit = pd.DataFrame({f"rouge_j{j}": rng.normal(size=60000) for j in (1, 2)})
    assert abs(analyse.attenuation(bruit, "rouge")) < 0.03


def test_attenuation_a_covariables_egales():
    """La covariable explique la moitié de l'habitude : il reste 0,5 de signal pour 0,5 de bruit."""
    rng = np.random.default_rng(1)
    c = rng.normal(0, np.sqrt(0.5), 60000)
    habitude = c + rng.normal(0, np.sqrt(0.5), 60000)
    p = pd.DataFrame({f"rouge_j{j}": habitude + rng.normal(0, 1, 60000) for j in (1, 2)})
    assert analyse.attenuation(p, "rouge", pd.DataFrame({"c": c})) == pytest.approx(0.5, abs=0.02)


def test_puissance_croit_avec_l_erreur_de_mesure():
    assert analyse.puissance(0.05) == pytest.approx(np.exp(2.8016 * 0.05))
    assert analyse.puissance(0.05, 0.25) == pytest.approx(analyse.puissance(0.2))


def test_blocs_cumulatifs(adultes):
    tailles = [analyse.covariables(adultes, b).shape[1] for b in analyse.BLOCS]
    assert tailles == sorted(tailles) and len(set(tailles)) == len(tailles)
    assert "imc" not in analyse.covariables(adultes)


def test_evenement_par_cause(adultes):
    parts = [analyse.evenement(adultes, c).sum() for c in config.CAUSES if c not in ("toutes causes", "cœur")]
    assert 0 < sum(parts) < analyse.evenement(adultes, "toutes causes").sum()
    assert not analyse.evenement(adultes, "accident")[adultes["deces"] == 0].any()


def recents(p, cycle=2017):
    """Comme le fichier public : après 2014, tout sauf le cœur et le cancer devient « autres causes » (10)."""
    q = p.assign(cycle=cycle, strate=p["strate"] + 100)
    return pd.concat([p, q.assign(cause=q["cause"].where(q["cause"].isin([0, 1, 2]), 10))], ignore_index=True)


def test_cause_non_codee_refusee(adultes):
    """L'erreur publiée le 24 décembre 2026 : compter zéro accident là où ils ne sont pas codés."""
    with pytest.raises(ValueError, match="n'est pas codée"):
        analyse.evenement(recents(adultes), "accident")
    analyse.evenement(recents(adultes), "cœur")


def test_cycles_sans_detail_n_influencent_pas_les_causes_detaillees(adultes):
    p = recents(adultes)
    f = lambda t, c: analyse.mortalite(t, analyse.exposition(t).join(analyse.covariables(t)), c).rapport("rouge")
    assert f(p, "accident")["beta"] == pytest.approx(f(adultes, "accident")["beta"])
    assert f(p, "cœur")["evenements"] == 2 * f(adultes, "cœur")["evenements"]


def test_delai_retarde_l_entree():
    """Exclure les décès précoces sans décaler l'entrée laisserait du temps où l'on ne peut pas mourir."""
    p = fabriquer_adultes(6000, np.log(2), graine=6)
    x = analyse.exposition(p).join(analyse.covariables(p))
    g = p["mois"] > 24
    attendu = cox.ajuster(x[g], p["age"][g] * 12 + 24, p["age"][g] * 12 + p["mois"][g], p["deces"][g] == 1,
                          p["poids"][g], p["strate"][g], p["grappe"][g]).rapport("rouge")
    obtenu = analyse.mortalite(p, x, delai=24).rapport("rouge")
    assert obtenu == pytest.approx(attendu)
    assert obtenu["beta"] != pytest.approx(analyse.mortalite(p[g], x[g]).rapport("rouge")["beta"], abs=1e-6)


def test_profil_standardise_sur_l_age(adultes):
    """Si seul l'âge distingue les gros mangeurs, le profil standardisé ne montre aucun écart."""
    p = adultes.assign(rouge=np.where(adultes["age"] > 60, 60, 40) + np.random.default_rng(0).normal(0, 30, len(adultes)))
    p["rouge"] = p["rouge"].clip(lower=0)
    p["satures_pct"] = p["age"] / 5
    q = pd.qcut(p["rouge"], 4, labels=False, duplicates="drop")
    brut = p["satures_pct"].groupby(q).mean()
    t = analyse.profil(p)["satures_pct"]
    assert brut.max() - brut.min() > 1.2
    assert t.max() - t.min() < 0.5


def test_echange_neutre_si_l_aliment_est_identique(adultes):
    p = adultes.assign(femme=1, age=30)
    viande = {"kcal": 250.0, "satures_g": 7.0, "fer_mg": 2.5, "zinc_mg": 6.0, "b12_ug": 2.7, "fibres_g": 0.0}
    sans_zinc = {**viande, "zinc_mg": 0.0}
    c = pd.DataFrame([{"aliment": "viande rouge", **viande}, {"aliment": "jumeau", **viande},
                      {"aliment": "sans zinc", **sans_zinc}])
    e = analyse.echange(p, c).set_index("scenario")
    assert e.loc["jumeau", "zinc_mg_sous_besoin"] == e.loc["régime actuel", "zinc_mg_sous_besoin"]
    assert e.loc["sans zinc", "zinc_mg_sous_besoin"] > e.loc["régime actuel", "zinc_mg_sous_besoin"]
    assert e.loc["sans zinc", "satures_pct"] == pytest.approx(e.loc["régime actuel", "satures_pct"])


def test_bilan_regime_parts_a_cent():
    lignes = [{"lieu": lieu, "annee": a, "poste": p, "valeur": 100.0} for lieu in config.PAYS
              for a in range(1961, 1970) for ps in config.FAMILLES.values() for p in ps]
    b = analyse.bilan_regime(pd.DataFrame(lignes))
    assert b.groupby("lieu")["part_apres"].sum().tolist() == pytest.approx([100] * 3)


def test_tendances_communes_correlent_sans_lien():
    """Deux séries indépendantes qui montent et descendent : forte en niveau, nulle en variation."""
    rng = np.random.default_rng(2)
    annees = np.arange(1961, 2023)
    boeuf = 60 - 0.4 * (annees - 1961) + rng.normal(0, 0.5, len(annees))
    viande = pd.concat([pd.DataFrame({"lieu": "United States", "annee": annees, "poste": p, "valeur": v}) for p, v in
                        {"Beef and buffalo": boeuf, "Pigmeat": 1.0, "Sheep and goat": 1.0, "Poultry": 1.0}.items()])
    mot = np.exp(0.03 * (annees - 1961) + rng.normal(0, 0.05, len(annees)))
    n = pd.DataFrame({"corpus": "en", "expression": "parking", "annee": annees, "frequence": mot})
    c = analyse.correlations(n, viande).iloc[0]
    assert c["temoin"] and c["niveau"] < -0.9 and abs(c["variations"]) < 0.35
