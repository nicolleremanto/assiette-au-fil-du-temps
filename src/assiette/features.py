"""Des tables propres aux mesures : densité nutritionnelle, transformation, viande, profil."""

from __future__ import annotations

import re

import numpy as np
import pandas as pd

from . import config

NOMS_NUTRIMENTS = [v[0] for v in config.NUTRIMENTS.values()]
REFERENCES = {v[0]: v[2] for v in config.NUTRIMENTS.values()}
# Nutriments couramment ajoutés par l'industrie, par obligation (farines) ou par choix. Sans
# eux il reste quatre minéraux presque jamais ajoutés : magnésium, potassium, cuivre, sélénium.
ENRICHIS = ["fer", "vitamine B1", "vitamine B2", "vitamine B3", "folates", "vitamine B6",
            "vitamine B12", "vitamine A", "vitamine C", "vitamine E", "calcium", "zinc"]

BRUT, TRANSFORME, ULTRA = "peu transformé", "transformé", "ultra-transformé"
NIVEAUX = [BRUT, TRANSFORME, ULTRA]

# --- Degré de transformation ------------------------------------------------------------------
# Inspiré de NOVA, mais fondé sur le seul libellé : la liste d'ingrédients n'est pas dans SR.

_HORS_CHAMP = {"Baby Foods", "Fats and Oils", "Spices and Herbs", "Quality Control Materials",
               "Alcoholic Beverages", "American Indian/Alaska Native Foods", "Restaurant Foods",
               "Branded Food Products Database", "Soups, Sauces, and Gravies", "Beverages",
               "Meals, Entrees, and Side Dishes"}
_ULTRA_CATEGORIES = {"Fast Foods", "Snacks", "Sweets", "Sausages and Luncheon Meats", "Baked Products",
                     "Breakfast Cereals"}
_BRUT = re.compile(r"^(cereals, (oats, regular|corn grits, (white|yellow), regular)|snacks, popcorn, air-popped)", re.I)
_MAISON = re.compile(r"^(honey|syrups, maple|sugars|molasses)|prepared[ -]from[ -]recipe|homemade|home-prepared|"
                     # Un seul ingrédient, même vendu dans une catégorie de produits industriels.
                     r"^cocoa, dry powder, unsweetened|^baking chocolate, unsweetened|^crackers, matzo, (plain|whole)|"
                     r"^cereals ready-to-eat, wheat germ, toasted, plain|^fish, tuna salad", re.I)
_ULTRA = re.compile(
    r"ready-to-eat|nugget|(?<!not )breaded|imitation|meatless|veggie|vegetarian (meatloaf|fillets|stew)|textured|protein isolate|"
    r"pasteurized process|cheese food|cheese spread|substitute|flavor|instant|low calorie sweetener|"
    r"french fried|hash brown|puffs|granules|mix\b|formulated|surimi|fruit, low ?fat|fruit variety|"
    r"fish sticks|potatoes, mashed, dehydrated|peanut spread|yeast extract spread|ice cream|frozen novelties|artificial|sweetener|restructured|turkey roll|chocolate", re.I)
_TRANSFORME = re.compile(
    r"canned|cured|smoked|pickled|salted|kippered|syrup|sweetened|cheese|juice|sauce|corned|dried beef|"
    r"\bjam|jerky|in oil|oil roasted|honey roasted|fried|with salt|salt added|enriched|unenriched|degermed|"
    r"white, (long|medium|short)|flour, white|flours?, bread|refined|tofu|miso|tempeh|natto|peanut butter|"
    r"\bpaste\b|puree|sauerkraut|kimchi|cream|butter\b|relish|bacon|ham\b|pasta|noodles|\bbread\b|souffle|wheat gluten|"
    r"water added|with added solution|water product", re.I)
# Ce qu'on fait en cuisine n'est pas une transformation industrielle : saler l'eau, sauter à la poêle.
_CUISINE = re.compile(r"unsweetened, frozen|without salt|no salt added|not breaded|without added solution|"
                      r"(pan-|stir-|fast |soaked and )fried|cooked, fried(, flour)?$|"
                      r"(?:(?<=cooked)|(?<=boiled)|(?<=baked,)).{0,45}?with salt(?! added)|(?<=drained), with salt", re.I)


def transformation(description: str, categorie: str) -> str | None:
    """Degré de transformation, ou None pour ce qui n'est pas un aliment comparable."""
    if categorie in _HORS_CHAMP or description.startswith("Leavening"):
        return None
    if _BRUT.search(description):
        return BRUT
    if _MAISON.search(description):
        return TRANSFORME
    if categorie in _ULTRA_CATEGORIES or _ULTRA.search(description):
        return ULTRA
    return TRANSFORME if _TRANSFORME.search(_CUISINE.sub("", description)) else BRUT


FAMILLES_ALIMENTS = {
    "Vegetables and Vegetable Products": "Légumes", "Fruits and Fruit Juices": "Fruits",
    "Legumes and Legume Products": "Légumineuses", "Nut and Seed Products": "Noix et graines",
    "Dairy and Egg Products": "Lait et œufs", "Cereal Grains and Pasta": "Céréales",
    "Baked Products": "Céréales", "Breakfast Cereals": "Céréales",
    "Beef Products": "Viandes", "Pork Products": "Viandes", "Poultry Products": "Viandes",
    "Lamb, Veal, and Game Products": "Viandes", "Sausages and Luncheon Meats": "Viandes",
    "Finfish and Shellfish Products": "Poissons", "Snacks": "Snacks", "Sweets": "Sucreries",
    "Fast Foods": "Restauration rapide",
}


def densite(t: pd.DataFrame, nutriments=NOMS_NUTRIMENTS, base: str = "kcal") -> pd.Series:
    """Densité en micronutriments : moyenne des apports de référence couverts, plafonnés à 100 %.

    base « kcal » : pour 100 kcal ; base « g » : pour 100 g. Le plafond évite qu'un aliment très
    riche en un seul nutriment (foie, noix du Brésil) paraisse complet.
    """
    x = t[nutriments].astype(float)
    if base == "kcal":
        x = x.div(t["energie"], axis=0) * 100
    part = (x / pd.Series(REFERENCES)[nutriments]).clip(0, 1)
    return (100 * part.mean(axis=1)).where(x.notna().mean(axis=1) >= config.MIN_NUTRIMENTS / 16)


def aliments(sr: pd.DataFrame) -> pd.DataFrame:
    t = sr[(sr["energie"] >= config.MIN_KCAL)].copy()
    t["niveau"] = [transformation(d, c) for d, c in zip(t["description"], t["categorie"])]
    t["famille"] = t["categorie"].map(FAMILLES_ALIMENTS)
    t["enrichi"] = t["acide_folique"].fillna(0) > 0     # l'acide folique n'existe pas à l'état naturel
    propres = [n for n in NOMS_NUTRIMENTS if n not in ENRICHIS]
    t["densite_kcal"], t["densite_g"] = densite(t), densite(t, base="g")
    t["densite_propre"] = densite(t, propres)
    t = t.dropna(subset=["niveau", "famille", "densite_kcal"])
    # Une même denrée revient des dizaines de fois (coupes, cuissons, avec ou sans sel).
    t["denree"] = t["categorie"] + "|" + t["description"].str.split(",").str[:2].str.join(",").str.lower()
    return t.reset_index(drop=True)


# Paires choisies à la main : même matière première, avant et après transformation. Chaque
# libellé est le début exact de celui de l'USDA ; un test vérifie qu'ils existent.
PAIRES = [
    ("Pomme → compote sucrée", "conserve, jus ou sucre", "Apples, raw, with skin", "Applesauce, canned, sweetened, without salt"),
    ("Pêche → conserve au sirop", "conserve, jus ou sucre", "Peaches, yellow, raw", "Peaches, canned, heavy syrup pack, solids and liquids"),
    ("Ananas → conserve au sirop", "conserve, jus ou sucre", "Pineapple, raw, all varieties", "Pineapple, canned, heavy syrup pack, solids and liquids"),
    ("Orange → jus réfrigéré", "conserve, jus ou sucre", "Oranges, raw, all commercial varieties", "Orange juice, chilled, includes from concentrate"),
    ("Pomme → jus", "conserve, jus ou sucre", "Apples, raw, with skin", "Apple juice, canned or bottled, unsweetened, without added ascorbic acid"),
    ("Petits pois → conserve", "conserve, jus ou sucre", "Peas, green, cooked, boiled, drained, without salt", "Peas, green, canned, regular pack, solids and liquids"),
    ("Haricots verts → conserve", "conserve, jus ou sucre", "Beans, snap, green, cooked, boiled, drained, without salt", "Beans, snap, green, canned, regular pack, solids and liquids"),
    ("Épinards → conserve", "conserve, jus ou sucre", "Spinach, cooked, boiled, drained, without salt", "Spinach, canned, regular pack, solids and liquids"),
    ("Carotte → conserve", "conserve, jus ou sucre", "Carrots, cooked, boiled, drained, without salt", "Carrots, canned, regular pack, solids and liquids"),
    ("Maïs → conserve en crème", "conserve, jus ou sucre", "Corn, sweet, yellow, raw", "Corn, sweet, yellow, canned, cream style, regular pack"),
    ("Tomate → sauce en conserve", "conserve, jus ou sucre", "Tomatoes, red, ripe, cooked", "Tomato products, canned, sauce"),
    ("Betterave → conserve au vinaigre", "conserve, jus ou sucre", "Beets, cooked, boiled, drained", "Beets, pickled, canned, solids and liquids"),
    ("Pois chiches → conserve", "conserve, jus ou sucre", "Chickpeas (garbanzo beans, bengal gram), mature seeds, cooked, boiled, without salt", "Chickpeas (garbanzo beans, bengal gram), mature seeds, canned, solids and liquids"),
    ("Farine complète → blanche", "raffinage", "Wheat flour, whole-grain", "Wheat flour, white, all-purpose, unenriched"),
    ("Farine complète → blanche enrichie", "raffinage puis enrichissement", "Wheat flour, whole-grain", "Wheat flour, white, all-purpose, enriched, bleached"),
    ("Riz complet → blanc", "raffinage", "Rice, brown, long-grain, cooked", "Rice, white, long-grain, regular, unenriched, cooked without salt"),
    ("Riz complet → blanc enrichi", "raffinage puis enrichissement", "Rice, brown, long-grain, cooked", "Rice, white, long-grain, regular, enriched, cooked"),
    ("Pomme de terre → chips", "friture ou salaison", "Potatoes, baked, flesh and skin, without salt", "Snacks, potato chips, plain, salted"),
    ("Pomme de terre → frites de fast-food", "friture ou salaison", "Potatoes, baked, flesh and skin, without salt", "Fast foods, potato, french fried in vegetable oil"),
    ("Porc → bacon", "friture ou salaison", "Pork, fresh, loin, whole, separable lean and fat, cooked, roasted", "Pork, cured, bacon, cooked, baked"),
    ("Porc → jambon", "friture ou salaison", "Pork, fresh, loin, whole, separable lean and fat, cooked, roasted", "Pork, cured, ham, boneless, regular (approximately 11% fat), roasted"),
    ("Bœuf → saucisse de Francfort", "friture ou salaison", "Beef, ground, 80% lean meat / 20% fat, patty, cooked, broiled", "Frankfurter, beef, heated"),
    ("Poulet → nuggets", "friture ou salaison", "Chicken, broilers or fryers, breast, meat and skin, cooked, roasted", "Chicken, nuggets, dark and white meat, precooked, frozen, not reheated"),
    ("Saumon → saumon fumé", "friture ou salaison", "Fish, salmon, chinook, cooked, dry heat", "Fish, salmon, chinook, smoked"),
    ("Lait → fromage fondu", "conserve, jus ou sucre", "Milk, whole, 3.25% milkfat, without added vitamin A and vitamin D", "Cheese, pasteurized process, American, without added vitamin D"),
    ("Yaourt nature → yaourt aux fruits", "conserve, jus ou sucre", "Yogurt, plain, low fat", "Yogurt, fruit, low fat, 10 grams protein per 8 ounce"),
]


def _trouver(t: pd.DataFrame, debut: str) -> pd.Series:
    """L'aliment dont le libellé commence ainsi ; le plus court s'il y en a plusieurs."""
    m = t[t["description"].str.startswith(debut)]
    if m.empty:
        raise KeyError(f"libellé absent de la base : {debut}")
    return m.loc[m["description"].str.len().idxmin()]


def paires(sr: pd.DataFrame) -> pd.DataFrame:
    lignes = []
    propres = [n for n in NOMS_NUTRIMENTS if n not in ENRICHIS]
    for nom, genre, avant, apres in PAIRES:
        d = pd.DataFrame([_trouver(sr, avant), _trouver(sr, apres)])
        ligne = {"paire": nom, "procede": genre}
        for cle, args in {"kcal": {}, "g": {"base": "g"}, "propre": {"nutriments": propres}}.items():
            ligne[f"avant_{cle}"], ligne[f"apres_{cle}"] = densite(d, **args).to_numpy()
        ligne["sodium_avant"], ligne["sodium_apres"] = d["sodium"].to_numpy()
        a, b = (d[NOMS_NUTRIMENTS].astype(float).div(d["energie"], axis=0)).to_numpy()
        with np.errstate(divide="ignore", invalid="ignore"):
            r = np.where(a > 0, b / a, np.nan)
        ligne.update({f"ratio_{n}": v for n, v in zip(NOMS_NUTRIMENTS, r)})
        lignes.append(ligne)
    return pd.DataFrame(lignes)


def evolution_teneurs(sr: pd.DataFrame, ancien: pd.DataFrame) -> pd.DataFrame:
    """Fruits et légumes crus présents dans les éditions 1997 et 2018 de la base de l'USDA.

    La teneur est aussi rapportée à la matière sèche : un légume plus gorgé d'eau est dilué,
    ce qui n'est pas la même chose qu'un légume appauvri.
    """
    codes = {v[1]: v[0] for v in config.NUTRIMENTS.values()} | {255: "eau", 203: "proteines"}
    v = sr[sr["categorie"].isin(["Fruits and Fruit Juices", "Vegetables and Vegetable Products"])
           & sr["description"].str.contains(r"\braw\b", case=False)]
    neuf = v.melt(["ndb", "description", "categorie"], [*codes.values()], "nutriment", "recent").dropna()
    vieux = ancien[ancien["code"].isin(codes)].assign(nutriment=lambda d: d["code"].map(codes))
    t = neuf.merge(vieux[["ndb", "nutriment", "valeur"]].rename(columns={"valeur": "ancien"}), on=["ndb", "nutriment"])
    eau = t[t["nutriment"] == "eau"].set_index("ndb")
    t["ratio"] = t["recent"] / t["ancien"].where(t["ancien"] > 0)
    seche = (100 - eau["ancien"]) / (100 - eau["recent"])
    t["ratio_sec"] = t["ratio"] * t["ndb"].map(seche)
    t["inchange"] = np.isclose(t["recent"], t["ancien"], rtol=0.02)
    return t


# --- NHANES -----------------------------------------------------------------------------------


def adultes(brut: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """Population d'étude, et le compte de ce que chaque critère retire."""
    t, etapes = brut, {"personnes examinées ou interrogées": len(brut)}

    def garder(nom, masque):
        nonlocal t
        t = t[masque(t)]
        etapes[nom] = len(t)

    garder("20 ans et plus", lambda d: d["RIDAGEYR"] >= 20)
    garder("suivi de mortalité disponible", lambda d: (d["eligible"] == 1) & (d["mois"] > 0))
    garder("hors grossesse", lambda d: d["RIDEXPRG"] != 1)
    garder("premier rappel alimentaire fiable", lambda d: (d["DR1DRSTZ"] == 1) & (d["WTDRD1"] > 0))
    t = t.copy()
    deux = t["DR2DRSTZ"] == 1
    sorties = {"TKCAL": "kcal", "TSFAT": "satures_g", "TFIBE": "fibres_g", "TALCO": "alcool_g", "TIRON": "fer_mg",
               "TZINC": "zinc_mg", "TVB12": "b12_ug"}
    noms = {f"T_{v}": v.lower() for v in ("PF_MEAT", "PF_CUREDMEAT", "PF_POULT", "PF_LEGUMES", "PF_NUTSDS",
                                          "F_TOTAL", "V_TOTAL", "G_WHOLE", "ADD_SUGARS")}
    t["T_POISSON1"] = t["DR1T_PF_SEAFD_HI"] + t["DR1T_PF_SEAFD_LOW"]
    t["T_POISSON2"] = t["DR2T_PF_SEAFD_HI"] + t["DR2T_PF_SEAFD_LOW"]
    s = pd.DataFrame({"seqn": t["SEQN"].astype(int)}, index=t.index)
    for source, sortie in {**sorties, **noms}.items():
        a, b = t[f"DR1{source}"], t[f"DR2{source}"]
        s[sortie] = np.where(deux & b.notna(), (a + b) / 2, a)
    s["poisson"] = np.where(deux, (t["T_POISSON1"] + t["T_POISSON2"]) / 2, t["T_POISSON1"])
    s["deux_jours"] = deux
    # Consommations rapportées à l'énergie, par jour et pour 2 000 kcal : des grammes cuits pour les
    # viandes et le poisson, des équivalents de 28 g de viande (× 28,35) pour légumineuses et noix.
    k = config.GRAMMES_PAR_ONCE * config.KCAL_REFERENCE
    for v, c in {"pf_meat": "rouge", "pf_curedmeat": "charcuterie", "pf_poult": "volaille",
                 "poisson": "poisson_g", "pf_legumes": "legumineuses", "pf_nutsds": "noix"}.items():
        s[c] = s[v] * k / s["kcal"]
        if c in ("rouge", "charcuterie"):
            for j in (1, 2):
                source = f"DR{j}T_PF_MEAT" if c == "rouge" else f"DR{j}T_PF_CUREDMEAT"
                s[f"{c}_j{j}"] = (t[source] * k / t[f"DR{j}TKCAL"]).where(deux)
    s["satures_pct"] = 100 * 9 * s["satures_g"] / s["kcal"]
    for v in ("f_total", "v_total", "g_whole", "add_sugars", "fibres_g"):
        s[f"{v}_e"] = s[v] * 1000 / s["kcal"]
    s["age"], s["femme"] = t["RIDAGEYR"], (t["RIAGENDR"] == 2).astype(int)
    s["origine"] = t["RIDRETH1"].astype(int)
    s["etudes"] = t["DMDEDUC2"].where(t["DMDEDUC2"] <= 5).fillna(3).astype(int)
    s["revenu_manquant"] = t["INDFMPIR"].isna().astype(int)
    s["revenu"] = t["INDFMPIR"].fillna(t["INDFMPIR"].median())
    s["fumeur"] = ((t["SMQ020"] == 1) & t["SMQ040"].isin([1, 2])).astype(int)
    s["ancien_fumeur"] = ((t["SMQ020"] == 1) & (t["SMQ040"] == 3)).astype(int)
    actif = t[["PAQ650", "PAQ665", "PAD200", "PAD320"]].eq(1).any(axis=1)
    s["actif"] = actif.astype(int)
    s["imc"] = t["BMXBMI"].fillna(t["BMXBMI"].median())
    s["diabete"], s["hypertension"] = (t["DIQ010"] == 1).astype(int), (t["BPQ020"] == 1).astype(int)
    s["maladie_cardiaque"] = t[["MCQ160B", "MCQ160C", "MCQ160E", "MCQ160F"]].eq(1).any(axis=1).astype(int)
    s["cancer_ancien"] = (t["MCQ220"] == 1).astype(int)
    s["hypolipemiant"] = ((t["BPQ100D"] == 1)).astype(int)
    s["hemoglobine"], s["cholesterol"] = t["LBXHGB"], t["LBXTC"]
    s["deces"], s["cause"], s["mois"] = t["deces"].astype(int), t["cause"].fillna(0).astype(int), t["mois"]
    s["poids"] = t["WTDRD1"] / len(config.CYCLES)     # poids combinés selon la consigne du NCHS
    s["cycle"], s["strate"], s["grappe"] = t["cycle"], t["SDMVSTRA"], t["SDMVPSU"]
    s = s[s["kcal"].between(*config.KCAL_PLAUSIBLES)]
    etapes[f"énergie déclarée entre {config.KCAL_PLAUSIBLES[0]} et {config.KCAL_PLAUSIBLES[1]} kcal"] = len(s)
    return s.drop(columns=[*noms.values(), "poisson"]).reset_index(drop=True), etapes
