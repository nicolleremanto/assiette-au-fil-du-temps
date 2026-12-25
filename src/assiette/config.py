"""Chemins, sources et choix d'analyse. Tout ce qui se discute est ici, avec sa raison."""

from __future__ import annotations

from pathlib import Path

RACINE = Path(__file__).resolve().parents[2]
RAW, INTERIM, PROCESSED = (RACINE / "data" / d for d in ("raw", "interim", "processed"))
REPORTS = RACINE / "reports"
FIGURES = REPORTS / "figures"
GRAINE = 20260101

# --- Sources -------------------------------------------------------------------------------
OWID = {
    "regime": "https://ourworldindata.org/grapher/dietary-compositions-by-commodity-group.csv",
    "macro": "https://ourworldindata.org/grapher/"
             "daily-caloric-supply-derived-from-carbohydrates-protein-and-fat.csv",
    "viande": "https://ourworldindata.org/grapher/per-capita-meat-type.csv",
}
SR_LEGACY = ("https://fdc.nal.usda.gov/fdc-datasets/"
             "FoodData_Central_sr_legacy_food_csv_2018-04.zip")
SR11 = "https://www.ars.usda.gov/ARSUserFiles/80400535/DATA/sr11-1/sr11-1as.zip"
NHANES = "https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/{annee}/DataFiles/{nom}_{lettre}.xpt"
MORTALITE = ("https://ftp.cdc.gov/pub/health_statistics/NCHs/datalinkage/linked_mortality/"
             "NHANES_{annee}_{fin}_MORT_2019_PUBLIC.dat")
FPED = "https://www.ars.usda.gov/ARSUserFiles/80400530/apps/FPED_DR{jour}TOT_{code}_sas.exe"
NGRAMS = "https://books.google.com/ngrams/json"
EUTILS = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils"

# Cycles de NHANES pour lesquels l'USDA publie les équivalents alimentaires (FPED).
CYCLES = {2005: "D", 2007: "E", 2009: "F", 2011: "G", 2013: "H", 2015: "I", 2017: "J"}
FICHIERS_NHANES = ["DEMO", "DR1TOT", "DR2TOT", "SMQ", "BMX", "DIQ", "BPQ", "MCQ", "PAQ", "CBC", "TCHOL"]

# --- Régime ---------------------------------------------------------------------------------
PAYS = {"France": "France", "United States": "États-Unis", "World": "Monde"}
FAMILLES = {   # postes de la FAO regroupés en familles lisibles
    "Céréales": ["Wheat", "Rice", "Maize", "Barley", "Other cereals"],
    "Féculents et légumineuses": ["Starchy roots", "Pulses"],
    "Fruits, légumes, noix": ["Fruit", "Vegetables", "Nuts"],
    "Sucres": ["Sugar and sweeteners", "Sugar crops"],
    "Huiles végétales": ["Vegetable oils", "Oilcrops"],
    "Viande rouge": ["Beef and buffalo meat", "Sheep and goat meat", "Pork"],
    "Volaille": ["Poultry meat"],
    "Lait, œufs, poisson": ["Milk", "Eggs", "Fish and seafood"],
    "Graisses animales": ["Animal fats"],
    "Alcool et divers": ["Alcoholic beverages", "Miscellaneous", "Other meat"],
}

# --- Micronutriments ------------------------------------------------------------------------
# Identifiant FoodData Central : (nom, code SR, valeur quotidienne de référence FDA 2016).
NUTRIMENTS = {
    1087: ("calcium", 301, 1300), 1089: ("fer", 303, 18), 1090: ("magnésium", 304, 420),
    1092: ("potassium", 306, 4700), 1095: ("zinc", 309, 11), 1098: ("cuivre", 312, 0.9),
    1103: ("sélénium", 317, 55), 1106: ("vitamine A", 320, 900), 1162: ("vitamine C", 401, 90),
    1109: ("vitamine E", 323, 15), 1165: ("vitamine B1", 404, 1.2), 1166: ("vitamine B2", 405, 1.3),
    1167: ("vitamine B3", 406, 16), 1175: ("vitamine B6", 415, 1.7), 1190: ("folates", 435, 400),
    1178: ("vitamine B12", 418, 2.4),
}
AUTRES_NUTRIMENTS = {1008: "energie", 1051: "eau", 1003: "proteines", 1258: "satures", 1079: "fibres",
                     1093: "sodium", 1235: "sucres_ajoutes", 1186: "acide_folique", 1105: "retinol"}
MIN_NUTRIMENTS = 13            # aliment écarté si plus de trois des seize teneurs manquent
MIN_KCAL = 10                  # en dessous, « pour 100 kcal » n'a plus de sens (eau, thé, bouillon)

# --- Mortalité ------------------------------------------------------------------------------
GRAMMES_PAR_ONCE = 28.35       # une « once-équivalent » USDA de viande : 28,35 g cuits
PORTION_ROUGE, PORTION_CHARCUTERIE = 100, 50   # g/jour, unités usuelles des méta-analyses
KCAL_REFERENCE = 2000
KCAL_PLAUSIBLES = (500, 6000)
CAUSES = {"toutes causes": None, "cœur": (1,), "cancer": (2,), "cardiovasculaire": (1, 5),
          "respiratoire chronique": (3,), "accident": (4,)}
# Le fichier public des décès ne détaille les causes que jusqu'au cycle 2013-2014. Ensuite, tout ce qui
# n'est ni le cœur (1) ni un cancer (2) est versé dans « autres causes » (10) : un accident ou un AVC
# y est invisible. Ces causes ne s'étudient donc que sur les cycles où elles sont codées.
DERNIER_CYCLE_DETAILLE = 2013
CODES_TOUS_CYCLES = {1, 2}

# --- Discours -------------------------------------------------------------------------------
NGRAMS_EN = ["red meat", "saturated fat", "animal fat", "processed meat", "less red meat", "eat red meat"]
NGRAMS_FR = ["viande rouge", "graisses saturées"]
# Mots sans rapport avec l'alimentation, choisis avant de regarder leurs courbes : ils disent
# ce que vaut une corrélation entre deux séries qui ont simplement chacune une tendance.
NGRAMS_PLACEBO = ["computer", "airport", "jogging", "plastic", "camera", "elevator",
                  "battery", "satellite", "insurance", "parking"]
RISQUE = "(risk[tiab] OR cancer[tiab] OR mortality[tiab] OR disease[tiab])"
PUBMED = {"total": "all[sb]", "viande_rouge": '"red meat"[tiab]',
          "viande_rouge_risque": f'"red meat"[tiab] AND {RISQUE}',
          "viande_rouge_cancer": '"red meat"[tiab] AND (cancer[tiab] OR carcinoma[tiab] OR tumor[tiab])',
          "viande_rouge_coeur": '"red meat"[tiab] AND (cardiovascular[tiab] OR coronary[tiab] OR heart[tiab] '
                                'OR cholesterol[tiab])',
          "satures": '("saturated fat"[tiab] OR "saturated fats"[tiab])',
          "poisson_consommation": '"fish consumption"[tiab]',
          "poisson_consommation_risque": f'"fish consumption"[tiab] AND {RISQUE}'}
ANNEES_PUBMED = range(1965, 2025)
