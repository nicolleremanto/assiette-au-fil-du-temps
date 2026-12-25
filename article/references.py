"""Construit references.bib depuis PubMed, ou le vérifie (« --verifier »).

La bibliographie issue de PubMed n'est pas tapée à la main : chaque entrée est écrite depuis la notice PubMed de son identifiant.
Vérifier, c'est redemander les notices et comparer titre, auteurs, année et DOI champ par champ.
"""

from __future__ import annotations

import re
import sys
import time
import xml.etree.ElementTree as ET
from pathlib import Path

import requests

ICI = Path(__file__).resolve().parent
BIB = ICI / "references.bib"
CLES = {
    "zeraatkar2019": 31569213, "lescinsky2022": 36216940, "schwingshackl2017": 28446499, "papier2023": 34284672, "pan2012": 22412075,
    "sinha2009": 19307518, "rohrmann2013": 23497300, "alshaar2020": 33268459, "zhong2020": 32011623, "kappeler2013": 23486512,
    "wang2024": 38354868, "simonsohn2020": 32719546, "lipsitch2010": 20335814, "shi2020": 33996381, "tchetgen2014": 24363326,
    "hamer2019": 30541040, "hamer2020": 31959721, "lousdal2020": 32211885, "morales2024": 37989797, "suchak2025": 40338847,
    "byrne2025": 40344150, "rosner1990": 2403114, "tooze2006": 17000190, "kipnis2009": 19302405, "freedman2011": 21653922,
    "freedman2014": 24918187, "kipnis2003": 12835281, "keogh2020": 32246539, "vanderweele2017": 28693043, "white2009": 19452569,
    "white2011": 21225900, "korn1997": 8982025, "ibsen2021": 33300036, "willett1997": 9094926, "vonelm2007": 18064739, "lachat2016": 27270749, "whitlock2005": 16135132}
# Absentes de PubMed. Données vérifiées à la main ; ce qui a été lu de chacune est dans lectures.csv.
HORS_PUBMED = {
    "rubin1987": ("book", {"title": "Multiple Imputation for Nonresponse in Surveys", "author": "Rubin, Donald B.", "publisher": "Wiley", "address": "New York", "year": "1987", "doi": "10.1002/9780470316696"}),
    "barnard1999": ("article", {"title": "Small-sample degrees of freedom with multiple imputation", "author": "Barnard, John and Rubin, Donald B.", "journal": "Biometrika", "year": "1999",
                                "volume": "86", "number": "4", "pages": "948--955", "doi": "10.1093/biomet/86.4.948"}),
    "holm1979": ("article", {"title": "A simple sequentially rejective multiple test procedure", "author": "Holm, Sture", "journal": "Scandinavian Journal of Statistics", "year": "1979",
                             "volume": "6", "number": "2", "pages": "65--70"}),
    "stouffer1949": ("book", {"title": "The American Soldier: Adjustment During Army Life", "author": "Stouffer, Samuel A. and Suchman, Edward A. and DeVinney, Leland C. and Star, Shirley A. and Williams, Robin M.",
                              "publisher": "Princeton University Press", "address": "Princeton", "year": "1949"}),
    "rao1988": ("article", {"title": "Resampling inference with complex survey data", "author": "Rao, J. N. K. and Wu, C. F. J.", "journal": "Journal of the American Statistical Association", "year": "1988",
                            "volume": "83", "number": "401", "pages": "231--241", "doi": "10.1080/01621459.1988.10478591"}),
    "bowman2014": ("techreport", {"title": "Food Patterns Equivalents Database 2005-06: Methodology and User Guide", "author": "Bowman, Shanthy A. and Clemens, John C. and Friday, James E. and Thoerig, Rachel C. and Moshfegh, Alanna J.",
                                  "institution": "Food Surveys Research Group, Beltsville Human Nutrition Research Center, Agricultural Research Service, U.S. Department of Agriculture", "address": "Beltsville, Maryland", "year": "2014",
                                  "url": "https://www.ars.usda.gov/ARSUserFiles/80400530/pdf/fped/FPED_0506.pdf"}),
    "nchs2019": ("techreport", {"title": "Public-use Linked Mortality File, 2019", "author": "{National Center for Health Statistics}", "institution": "National Center for Health Statistics", "address": "Hyattsville, Maryland",
                                "year": "2019", "url": "https://www.cdc.gov/nchs/data-linkage/mortality-public.htm"})}


def notices() -> dict[str, dict]:
    for essai in range(8):
        r = requests.post("https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi", timeout=90,
                          data={"db": "pubmed", "id": ",".join(map(str, CLES.values())), "retmode": "xml"})
        if r.ok and "<PubmedArticle>" in r.text:
            break
        time.sleep(2 + essai)
    else:
        raise RuntimeError("PubMed ne répond pas")
    sortie = {}
    for a in ET.fromstring(r.content).iter("PubmedArticle"):
        art = a.find(".//Article")
        auteurs = [f"{x.findtext('LastName')}, {x.findtext('ForeName') or x.findtext('Initials') or ''}".rstrip(", ") if x.findtext("LastName")
                   else "{" + (x.findtext("CollectiveName") or "").strip() + "}" for x in art.findall("AuthorList/Author")]
        date = art.find("Journal/JournalIssue/PubDate")
        doi = next((e.text for e in a.findall("PubmedData/ArticleIdList/ArticleId") if e.get("IdType") == "doi"), "")
        sortie[a.findtext(".//PMID")] = {
            "title": "".join(art.find("ArticleTitle").itertext()).strip().rstrip("."), "author": " and ".join(auteurs),
            "journal": art.findtext("Journal/ISOAbbreviation"), "year": date.findtext("Year") or (date.findtext("MedlineDate") or "")[:4],
            "volume": art.findtext("Journal/JournalIssue/Volume") or "", "number": art.findtext("Journal/JournalIssue/Issue") or "",
            "pages": (art.findtext("Pagination/MedlinePgn") or "").split(";")[0].replace("-", "--"), "doi": doi or "", "pmid": a.findtext(".//PMID")}
    return sortie


def lire() -> dict[str, dict]:
    texte = BIB.read_text(encoding="utf-8")
    return {m[1]: dict(re.findall(r"^  (\w+) = \{(.*)\},?$", m[2], re.M)) for m in re.finditer(r"@\w+\{(\w+),\n(.*?)\n\}", texte, re.S)}


def main() -> int:
    n = notices()
    attendu = {cle: {k: v for k, v in n[str(p)].items() if v} for cle, p in CLES.items()} | {c: e for c, (_, e) in HORS_PUBMED.items()}
    genre = {c: g for c, (g, _) in HORS_PUBMED.items()}
    if "--verifier" not in sys.argv:
        BIB.write_text("\n\n".join(f"@{genre.get(c, 'article')}{{{c},\n" + ",\n".join(f"  {k} = {{{v}}}" for k, v in e.items()) + "\n}" for c, e in attendu.items()) + "\n", encoding="utf-8")
    ecrit = lire()
    faux = [c for c in attendu if ecrit.get(c) != attendu[c]] + [c for c in ecrit if c not in attendu]
    print(f"{len(CLES)} références comparées à PubMed, {len(HORS_PUBMED)} hors PubMed, {len(faux)} en désaccord {faux or ''}")
    return bool(faux)


if __name__ == "__main__":
    raise SystemExit(main())
