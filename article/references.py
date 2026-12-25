"""Construit references.bib depuis PubMed, ou le vérifie (« --verifier »).

La bibliographie n'est pas tapée à la main : chaque entrée est écrite depuis la notice PubMed de son identifiant.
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
    "white2011": 21225900, "korn1997": 8982025, "ibsen2021": 33300036, "willett1997": 9094926, "vonelm2007": 18064739, "lachat2016": 27270749}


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
    return {m[1]: dict(re.findall(r"^  (\w+) = \{(.*)\},?$", m[2], re.M)) for m in re.finditer(r"@article\{(\w+),\n(.*?)\n\}", texte, re.S)}


def main() -> int:
    n = notices()
    attendu = {cle: {k: v for k, v in n[str(p)].items() if v} for cle, p in CLES.items()}
    if "--verifier" not in sys.argv:
        BIB.write_text("\n\n".join(f"@article{{{c},\n" + ",\n".join(f"  {k} = {{{v}}}" for k, v in e.items()) + "\n}" for c, e in attendu.items()) + "\n", encoding="utf-8")
    ecrit = lire()
    faux = [c for c in attendu if ecrit.get(c) != attendu[c]] + [c for c in ecrit if c not in attendu]
    print(f"{len(ecrit) - len(faux)} références conformes à PubMed, {len(faux)} en désaccord {faux or ''}")
    return bool(faux)


if __name__ == "__main__":
    raise SystemExit(main())
