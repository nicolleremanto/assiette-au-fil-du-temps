import numpy as np
import pandas as pd
import pytest

from assiette import analyse, features
from assiette.features import BRUT, TRANSFORME, ULTRA
from conftest import aliment

LEG, FRU, VIA, CER = ("Vegetables and Vegetable Products", "Fruits and Fruit Juices", "Beef Products",
                      "Cereal Grains and Pasta")


@pytest.mark.parametrize("description, categorie, attendu", [
    ("Spinach, raw", LEG, BRUT),
    ("Spinach, cooked, boiled, drained, with salt", LEG, BRUT),        # saler l'eau n'est pas industriel
    ("Spinach, canned, regular pack", LEG, TRANSFORME),
    ("Breadfruit, raw", FRU, BRUT),                                    # contient « bread »
    ("Veal, leg, cooked, pan-fried, not breaded", "Lamb, Veal, and Game Products", BRUT),
    ("Veal, leg, breaded", "Lamb, Veal, and Game Products", ULTRA),
    ("Rice, white, long-grain, regular, unenriched, cooked", CER, TRANSFORME),
    ("Rice, brown, long-grain, cooked", CER, BRUT),
    ("Cereals, oats, regular and quick, not fortified, dry", "Breakfast Cereals", BRUT),
    ("Cereals ready-to-eat, FROSTED", "Breakfast Cereals", ULTRA),
    ("Bread, whole-wheat, prepared from recipe", "Baked Products", TRANSFORME),
    ("Frankfurter, beef", "Sausages and Luncheon Meats", ULTRA),
    ("Vegetarian meatloaf or patties", "Legumes and Legume Products", ULTRA),
    ("Salt, table", "Spices and Herbs", None),
    ("Potatoes, microwaved, cooked, in skin, skin with salt", LEG, BRUT),
    ("Potatoes, canned, cooked, with salt", LEG, TRANSFORME),          # la conserve compte, pas le sel
    ("Nuts, almonds, dry roasted, with salt added", "Nut and Seed Products", TRANSFORME),
    ("Chicken, broilers or fryers, leg, meat only, cooked, fried", "Poultry Products", BRUT),
    ("Chicken, broilers or fryers, leg, meat and skin, cooked, fried, batter", "Poultry Products", TRANSFORME),
    ("Fish, fish sticks, frozen, prepared", "Finfish and Shellfish Products", ULTRA),
    ("Potatoes, mashed, dehydrated, prepared from flakes without milk", LEG, ULTRA),
    ("Cocoa, dry powder, unsweetened", "Sweets", TRANSFORME),
    ("Crackers, matzo, plain", "Baked Products", TRANSFORME),
    ("Candies, fudge, vanilla, prepared-from-recipe", "Sweets", TRANSFORME),
])
def test_degre_de_transformation(description, categorie, attendu):
    assert features.transformation(description, categorie) == attendu


def test_densite_a_la_main():
    """10 % des apports pour 100 g et 50 kcal : 20 % pour 100 kcal."""
    t = pd.DataFrame([aliment("x", energie=50, part=0.1)])
    assert features.densite(t)[0] == pytest.approx(20)
    assert features.densite(t, base="g")[0] == pytest.approx(10)


def test_densite_plafonnee():
    """Un seul nutriment à 5 000 % ne compte que pour 100 % : l'aliment n'est pas « complet »."""
    t = pd.DataFrame([aliment("foie", part=0.0, **{"vitamine A": 50 * 900})])
    assert features.densite(t)[0] == pytest.approx(100 / 16)


def test_densite_refusee_si_trop_de_teneurs_manquent():
    manque = dict.fromkeys(features.NOMS_NUTRIMENTS[:4], np.nan)
    assert np.isnan(features.densite(pd.DataFrame([aliment("x", **manque)]))[0])
    trois = dict.fromkeys(features.NOMS_NUTRIMENTS[:3], np.nan)
    assert features.densite(pd.DataFrame([aliment("x", **trois)]))[0] == pytest.approx(10)


def base(rng, facteur=0.5, n=40):
    """Légumes et viandes ; le transformé vaut « facteur » fois le brut dans chaque famille."""
    lignes = []
    for cat, niveau in ((LEG, 0.3), (VIA, 0.1)):
        for i in range(n):
            b = niveau * rng.lognormal(0, 0.1)
            lignes.append(aliment(f"{cat[:4]}{i}, raw", cat, part=b, fdc=len(lignes)))
            lignes.append(aliment(f"{cat[:4]}{i}, canned", cat, part=b * facteur, fdc=len(lignes)))
    return pd.DataFrame(lignes)


def test_ecart_retrouve_a_famille_egale():
    e = analyse.ecart_transformation(features.aliments(base(np.random.default_rng(0))), tirages=100)
    e = e.set_index("niveau").loc[TRANSFORME]
    assert e["ecart_pct"] == pytest.approx(-50, abs=4)
    assert e["bas"] < -50 < e["haut"]


def test_ecart_nul_si_la_transformation_ne_change_rien():
    """Témoin négatif, et pas d'illusion due au mélange des familles."""
    t = features.aliments(base(np.random.default_rng(1), facteur=1.0))
    t = t.drop(t[(t["famille"] == "Viandes") & (t["niveau"] == BRUT)].index[:30])
    e = analyse.ecart_transformation(t, tirages=100).set_index("niveau").loc[TRANSFORME]
    assert abs(e["ecart_pct"]) < 6


def test_decoupes_ne_pesent_pas_plus_d_une_fois():
    t = features.aliments(pd.DataFrame([aliment(f"Beef, chuck, cut {i}, raw", VIA, fdc=i) for i in range(50)]))
    assert t["denree"].nunique() == 1


def test_paires_introuvables_signalees():
    with pytest.raises(KeyError, match="libellé absent"):
        features._trouver(pd.DataFrame([aliment("Apples, raw")]), "Pears, raw")


def test_evolution_distingue_dilution_et_perte():
    """Même matière sèche, deux fois plus d'eau : la teneur chute, pas la teneur sur sec."""
    neuf = pd.DataFrame([aliment("Tomato, raw", eau=90.0, fer=1.0)])
    vieux = pd.DataFrame({"ndb": 1, "code": [303, 255], "valeur": [2.0, 80.0], "analyses": 3})
    e = features.evolution_teneurs(neuf, vieux).set_index("nutriment").loc["fer"]
    assert e["ratio"] == pytest.approx(0.5) and e["ratio_sec"] == pytest.approx(1.0)
    assert not e["inchange"]
