"""Études publiées citées dans le rapport.

Chaque chiffre est accompagné de l'extrait exact du résumé d'où il vient. « verifier » retrouve
ces extraits dans les résumés téléchargés depuis PubMed : un chiffre mal recopié fait échouer
le contrôle de qualité.
"""

from __future__ import annotations

import hashlib
import re

import pandas as pd

COLONNES = ["pmid", "etude", "annee", "type", "exposition", "issue", "rr", "bas", "haut", "extrait"]
ESSAIS, COHORTES = "essais randomisés", "cohortes"

RISQUES = pd.DataFrame([
    ("28446499", "Schwingshackl", 2017, COHORTES, "viande rouge, 100 g/j", "mortalité", 1.10, 1.04, 1.18,
     "higher intake of red meat (RR: 1.10; 95% CI: 1.04, 1.18)"),
    ("28446499", "Schwingshackl", 2017, COHORTES, "charcuterie, 50 g/j", "mortalité", 1.23, 1.12, 1.36,
     "processed meat (RR: 1.23; 95% CI: 1.12, 1.36)"),
    ("22412075", "Pan (Harvard)", 2012, COHORTES, "viande rouge, 1 portion/j", "mortalité", 1.13, 1.07, 1.20,
     "was 1.13 (1.07-1.20) for unprocessed red meat"),
    ("22412075", "Pan (Harvard)", 2012, COHORTES, "charcuterie, 1 portion/j", "mortalité", 1.20, 1.15, 1.24,
     "1.20 (1.15-1.24) for processed red meat"),
    ("39174161", "Li (InterConnect)", 2024, COHORTES, "viande rouge, 100 g/j", "diabète", 1.10, 1.06, 1.15,
     "1·10 (95% CI 1·06-1·15) per 100 g/day of unprocessed red meat"),
    ("39174161", "Li (InterConnect)", 2024, COHORTES, "charcuterie, 50 g/j", "diabète", 1.15, 1.11, 1.20,
     "1·15 (1·11-1·20) per 50 g/day of processed meat"),
    ("28407090", "Vieira", 2017, COHORTES, "rouge et charcuterie, 100 g/j", "cancer colorectal", 1.12, 1.04, 1.21,
     "12% for each 100 g/day increase of red and processed meat intake (95% CI = 4-21%"),
    ("26268692", "de Souza", 2015, COHORTES, "graisses saturées, haut contre bas", "mortalité", 0.99, 0.91, 1.09,
     "Saturated fat intake was not associated with all cause mortality (relative risk 0.99, 95% confidence "
     "interval 0.91 to 1.09)"),
    ("26268692", "de Souza", 2015, COHORTES, "graisses saturées, haut contre bas", "maladie coronaire", 1.06, 0.95, 1.17,
     "total CHD (1.06, 0.95 to 1.17)"),
    ("20071648", "Siri-Tarino", 2010, COHORTES, "graisses saturées, haut contre bas", "maladie coronaire", 1.07, 0.96, 1.19,
     "were 1.07 (95% CI: 0.96, 1.19; P = 0.22) for CHD"),
    ("32827219", "Hooper (Cochrane)", 2020, ESSAIS, "réduire les saturées", "accidents cardiovasculaires", 0.83, 0.70, 0.98,
     "by 17% (risk ratio (RR) 0.83; 95% confidence interval (CI) 0.70 to 0.98, 12 trials"),
    ("27071971", "Ramsden (Minnesota)", 2016, ESSAIS, "saturées → acide linoléique", "mortalité", 1.07, 0.90, 1.27,
     "all cause mortality (1.07, 0.90 to 1.27)"),
], columns=COLONNES)

# Constats sans rapport de risque, ou qui datent un moment du débat.
CONSTATS = pd.DataFrame([
    ("15637215", "Davis 2004", "Declines in the medians range from 6% for protein to 38% for riboflavin."),
    ("34651542", "Mayer 2022", "the greatest overall reductions during this 80-year period were Na (52%), Fe (50%), "
                               "Cu (49%) and Mg (10%)"),
    ("19013359", "Fan 2008", "remained stable between 1845 and the mid 1960s, but since then have decreased significantly"),
    ("24867639", "Loladze 2014", "reduces the overall mineral concentrations (-8%, 95% confidence interval: -9.1 to -6.9"),
    ("31105044", "Hall 2019", "Energy intake was greater during the ultra-processed diet (508 ± 106 kcal/day"),
    ("27880062", "Haider 2018", "adult vegetarians have significantly lower serum ferritin levels"),
    ("31484644", "Tong 2019 (IDM)", "22% (0.78, 0.70 to 0.87) lower rates of ischaemic heart disease"),
    ("31484644", "Tong 2019 (AVC)", "vegetarians had 20% higher rates of total stroke"),
    ("30958719", "Guasch-Ferré 2019", "There were no significant differences between red meat and all comparison diets "
                                      "combined for changes in blood concentrations of total, low-density lipoprotein"),
    ("12716665", "Mensink 2003", "The ratio did not change if carbohydrates replaced saturated fatty acids, but it "
                                 "decreased if cis unsaturated fatty acids replaced saturated fatty acids."),
    ("28620111", "Sacks 2017 (AHA)", "replaced it with polyunsaturated vegetable oil reduced CVD by ≈30%"),
    ("36216940", "Lescinsky 2022", "it is weak and insufficient to make stronger or more conclusive recommendations"),
    ("31569235", "Johnston 2019 (NutriRECS)", "The panel suggests that adults continue current unprocessed red meat "
                                             "consumption (weak recommendation, low-certainty evidence)."),
    ("31569213", "Zeraatkar 2019", "is very small, and the evidence is of low certainty"),
    ("27617709", "Kearns 2016", "The SRF's funding and role was not disclosed."),
    ("24228658", "Oppenheimer 2014", "the second containing a conciliatory statement about coronary heart disease and "
                                     "meat consumption"),
    ("24228658", "Oppenheimer 2014", "it was lack of scientific consensus on these factors, not simply political "
                                     "acquiescence, that allowed special interests to secure changes"),
    ("10478272", "Kromhout 1999", "Keys started the Seven Countries Study"),
], columns=["pmid", "source", "extrait"])

# Dates du débat. « portée » dit de quel côté l'événement a poussé : +1 contre la viande rouge ou
# les graisses saturées, −1 en leur faveur ou contre le consensus.
CHRONOLOGIE = pd.DataFrame([
    (1955, "Infarctus d'Eisenhower", +1, "https://www.heart.org/en/news/2024/02/15/the-presidential-heart-attack-that-changed-america"),
    (1957, "Yerushalmy et Hilleboe critiquent Keys", -1, "https://pubmed.ncbi.nlm.nih.gov/13441073/"),
    (1961, "L'American Heart Association déconseille les saturées", +1, "https://pmc.ncbi.nlm.nih.gov/articles/PMC9794145/"),
    (1967, "Revue financée en secret par l'industrie du sucre", +1, "https://pubmed.ncbi.nlm.nih.gov/27617709/"),
    (1977, "Objectifs alimentaires du Sénat américain", +1, "https://pubmed.ncbi.nlm.nih.gov/24228658/"),
    (2010, "Méta-analyse : pas de lien saturées-cœur", -1, "https://pubmed.ncbi.nlm.nih.gov/20071648/"),
    (2015, "Le CIRC classe charcuterie et viande rouge", +1, "https://www.iarc.who.int/wp-content/uploads/2018/07/pr240_E.pdf"),
    (2019, "NutriRECS : « continuez comme avant »", -1, "https://pubmed.ncbi.nlm.nih.gov/31569235/"),
    (2026, "Recommandations américaines : protéines mises en avant", -1, "https://nutritionsource.hsph.harvard.edu/2026/01/09/"
     "dietary-guidelines-for-americans-2025-2030-progress-on-added-sugar-protein-hype-saturated-fat-contradictions/"),
], columns=["annee", "evenement", "portee", "source"])


def pmids() -> list[str]:
    return sorted(set(RISQUES["pmid"]) | set(CONSTATS["pmid"]))


def _normaliser(texte: str) -> str:
    return re.sub(r"\s+", " ", texte.replace("\u2009", " ").replace("\xa0", " "))


def empreinte(extrait: str) -> str:
    return hashlib.sha256(_normaliser(extrait).encode()).hexdigest()[:16]


def extraits() -> pd.DataFrame:
    """Tous les extraits cités, avec leur empreinte."""
    t = pd.concat([RISQUES[["pmid", "etude", "extrait"]].rename(columns={"etude": "source"}), CONSTATS],
                  ignore_index=True)
    return t.assign(empreinte=t["extrait"].map(empreinte))


def verifier(resumes: str) -> pd.DataFrame:
    """Chaque extrait se trouve-t-il mot pour mot dans le résumé de la bonne étude ?"""
    par_pmid = {}
    for bloc in re.split(r"\n\n\n(?=\d+\. )", resumes):
        m = re.search(r"^PMID: (\d+)", bloc, re.M)
        if m:
            par_pmid[m.group(1)] = _normaliser(bloc)
    t = extraits()
    t["trouve"] = [_normaliser(r.extrait) in par_pmid.get(r.pmid, "") for r in t.itertuples()]
    return t[["pmid", "source", "empreinte", "trouve"]]


def relire(versionnees: pd.DataFrame) -> pd.DataFrame:
    """Sans les résumés, on se fie au contrôle versionné, mais seulement pour les extraits inchangés."""
    verifies = set(versionnees.loc[versionnees["trouve"], "empreinte"])
    t = extraits()
    return t.assign(trouve=t["empreinte"].isin(verifies))[["pmid", "source", "empreinte", "trouve"]]
