"""Téléchargement des sources brutes. Un fichier déjà présent n'est pas redemandé."""

from __future__ import annotations

import hashlib
import io
import json
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pandas as pd
import requests

from . import config

ENTETE = {"User-Agent": "assiette-au-fil-du-temps (projet d'analyse de donnees ouvertes)"}
SIGNATURE_7Z = b"7z\xbc\xaf'\x1c"


def telecharger(url: str, chemin: Path, essais: int = 5, **params) -> Path:
    if chemin.exists() and chemin.stat().st_size:
        return chemin
    chemin.parent.mkdir(parents=True, exist_ok=True)
    for i in range(essais):
        try:
            r = requests.get(url, params=params or None, timeout=120, headers=ENTETE)
            r.raise_for_status()
            break
        except requests.RequestException:
            if i == essais - 1:
                raise
            time.sleep(2 ** i)
    partiel = chemin.with_suffix(chemin.suffix + ".part")
    partiel.write_bytes(r.content)
    partiel.rename(chemin)
    return chemin


def ouvrir_archive_usda(contenu: bytes, dossier: Path) -> list[Path]:
    """Extrait une archive 7z auto-extractible sans jamais exécuter le programme qui l'enveloppe.

    La signature 7z figure aussi dans le code du programme : la bonne est la dernière.
    """
    import py7zr

    debut = contenu.rfind(SIGNATURE_7Z)
    if debut < 0:
        raise ValueError("signature 7z absente : ce n'est pas l'archive attendue")
    dossier.mkdir(parents=True, exist_ok=True)
    with py7zr.SevenZipFile(io.BytesIO(contenu[debut:])) as z:
        z.extractall(dossier)
        return [dossier / n for n in z.getnames()]


def _taches():
    r = config.RAW
    for nom, url in config.OWID.items():
        yield url, r / "owid" / f"{nom}.csv"
    yield config.SR_LEGACY, r / "usda" / "sr_legacy.zip"
    yield config.SR11, r / "usda" / "sr11.zip"
    for a, lettre in config.CYCLES.items():
        for nom in config.FICHIERS_NHANES:
            yield config.NHANES.format(annee=a, nom=nom, lettre=lettre), r / "nhanes" / f"{a}_{nom}.xpt"
        yield config.MORTALITE.format(annee=a, fin=a + 1), r / "nhanes" / f"{a}_MORT.dat"
        for j in (1, 2):
            code = f"{a % 100:02d}{(a + 1) % 100:02d}"
            yield config.FPED.format(jour=j, code=code), r / "nhanes" / f"{a}_FPED{j}.exe"


def ngrams() -> None:
    for corpus, mots in (("en", config.NGRAMS_EN), ("en", config.NGRAMS_PLACEBO), ("fr", config.NGRAMS_FR)):
        for mot in mots:
            telecharger(config.NGRAMS, config.RAW / "ngrams" / f"{corpus}_{mot.replace(' ', '_')}.json",
                        content=mot, year_start=1900, year_end=2022, corpus=corpus, smoothing=0)
            time.sleep(0.3)


def pubmed_annuel() -> None:
    """Nombre d'articles par an. NCBI demande au plus trois requêtes par seconde."""
    chemin = config.RAW / "pubmed" / "annuel.csv"
    chemin.parent.mkdir(parents=True, exist_ok=True)
    fait = pd.read_csv(chemin).to_dict("records") if chemin.exists() else []
    vus = {(d["requete"], d["annee"]) for d in fait}
    for nom, terme in config.PUBMED.items():
        for annee in config.ANNEES_PUBMED:
            if (nom, annee) in vus:
                continue
            for essai in range(6):
                time.sleep(0.4 + essai)
                r = requests.get(f"{config.EUTILS}/esearch.fcgi", timeout=60, headers=ENTETE, params={
                    "db": "pubmed", "retmode": "json", "retmax": 0, "term": f"{terme} AND {annee}[pdat]"})
                n = r.json().get("esearchresult", {}).get("count") if r.ok else None
                if n is not None:
                    break
            else:
                raise RuntimeError(f"PubMed ne répond pas : {nom} {annee}")
            fait.append({"requete": nom, "annee": annee, "articles": int(n)})
        pd.DataFrame(fait).to_csv(chemin, index=False)


def resumes(pmids: list[str]) -> None:
    """Résumés des études citées, pour vérifier mot à mot les extraits recopiés."""
    chemin = config.RAW / "pubmed" / "resumes.txt"
    if chemin.exists() and all(f"PMID: {p}" in chemin.read_text(encoding="utf-8") for p in pmids):
        return
    chemin.unlink(missing_ok=True)
    telecharger(f"{config.EUTILS}/efetch.fcgi", chemin, db="pubmed", id=",".join(pmids),
                rettype="abstract", retmode="text")


def collecter() -> None:
    from . import litterature

    taches = list(_taches())
    with ThreadPoolExecutor(4) as pool:
        chemins = list(pool.map(lambda t: telecharger(*t), taches))
    for exe in [c for c in chemins if c.suffix == ".exe"]:
        if not (exe.parent / exe.stem).exists():
            ouvrir_archive_usda(exe.read_bytes(), exe.parent / exe.stem)
    ngrams()
    resumes(litterature.pmids())
    pubmed_annuel()
    manifeste = [{"fichier": str(c.relative_to(config.RAW)), "url": u, "octets": c.stat().st_size,
                  "sha256": hashlib.sha256(c.read_bytes()).hexdigest()} for (u, _), c in zip(taches, chemins)]
    config.PROCESSED.mkdir(parents=True, exist_ok=True)
    (config.PROCESSED / "manifeste.json").write_text(
        json.dumps(manifeste, indent=1, ensure_ascii=False), encoding="utf-8")
