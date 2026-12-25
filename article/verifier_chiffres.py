"""Contrôle du manuscrit contre les résultats.

1. manuscript.md et supplement.md sont exactement ce que donnent les sources et les fichiers de résultats.
2. Tout nombre tapé à la main dans les sources doit être déclaré ici : réglage du protocole, date, ou chiffre
   d'un article cité. Un résultat tapé à la main fait donc échouer le contrôle.
3. Les phrases sans chiffre (« même signe », « pas de réplication ») sont vérifiées une à une.
4. Chaque clé citée existe dans references.bib, et chaque référence est citée.
"""

from __future__ import annotations

import re
import sys

import rediger as R

# Réglages, dates et tailles fixés avant l'analyse.
PROTOCOLE = """0 1 2 3 4 5 6 7 8 9 10 12 14 15 16 17 18 19 20 21 22 24 25 70 80 95 99 100 144 200 500 2,000 6,000 0.80 1.25 0.95 0.05 0.25
31 85 90
1988 1994 1999 2000 2001 2002 2003 2004 2005 2006 2007 2009 2010 2013 2014 2015 2018 2019""".split()
# Chiffres d'articles cités, lus dans leur résumé ou leur texte intégral, et l'extrait où ils se trouvent.
CITES = {"papier2023": "9 50", "schwingshackl2017": "10", "pan2012": "18", "wang2024": "36 0.94 4", "hamer2019": "0.86 0.69 1.07", "hamer2020": "1.09 1.06 0.98 1.15",
         "sinha2009": "1.26 1.04 1.54 1.27 1.20 1.35 0.94 0.68 1.31 343 61", "freedman2014": "0.40", "kappeler2013": "", "introduction": "1.1",
         "numéros de la liste STROBE": "11 13", "protocole, partie 2 (résultat exploratoire antérieur)": "1.42"}


def affirmations(c: dict) -> dict[str, bool]:
    P, E, R1, R2, V, X, o, d = (c[k] for k in ("P", "E", "R1", "R2", "V", "X", "o", "d"))
    tous = [P, E, R1, R2]
    nul = lambda e: e["bas"] < 1 < e["haut"]
    return {
        "verdict du protocole : non informatif": X["verdict"] == "uninformative",
        "Δ n'exclut zéro dans aucun échantillon": all(nul(d(e)) for e in tous),
        "Δ a des signes opposés dans R1 et R2": d(R1)["beta"] * d(R2)["beta"] < 0,
        "l'alarme des accidents n'est pas confirmée": c["REP"]["combined_p"] > 0.05,
        "réplication peu puissante": c["COMP"]["power_stouffer"] < 0.8,
        "l'intervalle de 1999-2004 contient l'estimation d'origine": o(R1, "accident")["bas"] < o(E, "accident")["rr"] < o(R1, "accident")["haut"],
        "la calibration multiplie davantage les accidents et l'écart": c["COMP"]["multipliers"]["all"]["cvd"] < c["COMP"]["multipliers"]["all"]["accident"] < c["COMP"]["multipliers"]["all"]["contrast"],
        "catégories et terme quadratique : rien de détectable": all(nul(x) for k in ("lower", "middle", "upper") for x in c["COMP"]["categories"]["hr"][k].values())
        and all(x["p"] > 0.05 for x in c["COMP"]["quadratic"]["hr"]["carre"].values()),
        "sucres ajoutés : contraste au-dessus de 1": c["S"]["panel"]["sucres"]["contrast"]["exposition"]["cvd - accident"]["bas"] > 1,
        "aucune association cardiovasculaire significative": all(nul(o(e, "cvd")) for e in tous),
        "association avec les accidents significative seulement en 2005-2014": o(E, "accident")["bas"] > 1 and all(nul(o(e, "accident")) for e in (P, R1, R2)),
        "le tabac augmente la mortalité totale partout (témoin positif)": all(o(e, "all_cause", "fumeur")["bas"] > 1 for e in tous),
        "aucun contraste secondaire après Holm": all(v["p_holm"] > 0.05 for v in c["tout"]["holm"].values()),
        "NHANES III : maladies respiratoires associées à la viande": o(R2, "respiratory")["bas"] > 1 and d(R2, "respiratory")["haut"] < 1,
        "même association absente de 1999-2014": nul(o(P, "respiratory")),
        "toutes les variantes : le contraste contient 1": all(nul(v["contrast"]["rouge"]["cvd - accident"]) for v in V.values() if "contrast" in v and "cvd - accident" in v["contrast"]["rouge"]),
        "plus de cent morts accidentelles": c["n"](P, "accident") >= 100,
        "dérivation validée": all(c["VAL"].loc[(a, "rouge"), "correlation"] >= 0.95 and abs(c["VAL"].loc[(a, "rouge"), "ecart_moyen_pct"]) <= 5 for a in (2005, 2009)),
    }


def nombres(texte: str) -> list[str]:
    texte = R.MARQUE.sub(" ", texte)
    texte = re.sub(r"\]\([^)]*\)|`[^`]*`|\[@[^\]]*\]|https?://\S+|\*\*(Table|Figure) S?\d+\.\*\*|\b(Tables?|Figures?|[Ss]ection) S?\d+( (and|to) (S?\d+))?|\bS\d+\b", " ", texte)
    return re.findall(r"(?<![\w.])\d+(?:,\d{3})*(?:\.\d+)?", texte)


def main() -> int:
    c, erreurs = R.contexte(), []
    permis = set(PROTOCOLE) | {n for v in CITES.values() for n in v.split()}
    citees = set()
    for nom in R.DOCUMENTS:
        source = (R.SOURCES / f"{nom}.md").read_text(encoding="utf-8")
        if R.rendre(nom, c) != (R.ICI / f"{nom}.md").read_text(encoding="utf-8"):
            erreurs.append(f"{nom}.md ne correspond plus aux résultats : relancer rediger.py")
        erreurs += [f"{nom} : nombre tapé à la main et non déclaré : {n}" for n in sorted(set(nombres(source)) - permis)]
        citees |= set(re.findall(r"@([a-z]+\d{4})", source))
    bib = set(re.findall(r"@\w+\{(\w+)", (R.ICI / "references.bib").read_text(encoding="utf-8")))
    erreurs += [f"référence absente : {k}" for k in citees - bib] + [f"référence jamais citée : {k}" for k in bib - citees]
    lues = {l.split(",")[0] for l in (R.ICI / "lectures.csv").read_text(encoding="utf-8").splitlines()[1:]}
    erreurs += [f"lecture non déclarée dans lectures.csv : {k}" for k in bib ^ lues]
    a = affirmations(c)
    erreurs += [f"affirmation contredite par les résultats : {k}" for k, v in a.items() if not v]
    print("\n".join(erreurs) or f"Manuscrit conforme : {len(a)} affirmations vérifiées, {len(citees)} références, aucun chiffre orphelin.")
    return bool(erreurs)


if __name__ == "__main__":
    sys.exit(main())
