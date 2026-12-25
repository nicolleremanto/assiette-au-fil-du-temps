"""Écrit manuscript.md et supplement.md depuis article/source/.

Dans les sources, un chiffre issu de l'analyse n'est jamais tapé : « <<expression>> » va le chercher dans
article/resultats/. Le texte ne peut donc pas s'écarter des résultats ; verifier_chiffres.py contrôle le reste.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import pandas as pd

ICI = Path(__file__).resolve().parent
RESULTATS, TABLES, SOURCES = ICI / "resultats", ICI / "tables", ICI / "source"
DOCUMENTS = ("manuscript", "supplement")
MARQUE = re.compile(r"<<(.+?)>>", re.S)


def hr(d: dict, unite: float = 1, n: int = 2) -> str:
    """Rapport et intervalle ; « unite » = part de l'unité d'origine (0,25 pour 25 g au lieu de 100)."""
    return f"{d['rr'] ** unite:.{n}f} (95% CI {d['bas'] ** unite:.{n}f} to {d['haut'] ** unite:.{n}f})"


def contexte() -> dict:
    j = {n.stem: json.loads(n.read_text(encoding="utf-8")) for n in RESULTATS.glob("*.json")}
    p = j["principal"]
    c = {"P": p["pooled_1999_2014"], "E": p["exploratory_2005_2014"], "R1": p["replication_1999_2004"], "R2": j["nhanes3"], "tout": p,
         "B": j["bootstrap"], "S": j["sensibilite"], "V": j["sensibilite"]["variants"], "C": j["courbe"], "D": j["description"],
         "X": j["decision"], "COMP": j["complements"], "CH": j["complements"]["accident_larger_by_choice"], "REP": j["replication"], "SPEC": pd.read_csv(RESULTATS / "specifications.csv"),
         "VAL": pd.read_csv(ICI.parent / "data/processed/etude_validation_viande.csv").set_index(["cycle", "aliment"]),
         "KCAL": pd.read_csv(ICI.parent / "data/processed/etude_kcal.csv").set_index("aliment")["kcal_par_g"],
         "FLUX": pd.read_csv(ICI.parent / "data/processed/etude_flux.csv").set_index("step"),
         "hr": hr, "tableau": lambda n: (TABLES / f"{n}.md").read_text(encoding="utf-8").strip()}
    c["o"] = lambda e, cause, v="rouge": (e["observed"] if "observed" in e else e["main"])["hr"][v][cause]
    c["d"] = lambda e, contre="accident", v="rouge": (e["observed"] if "observed" in e else e["main"])["contrast"][v][f"cvd - {contre}"]
    c["cal"] = lambda cause: c["P"]["calibrated"]["hr"]["rouge"][cause]
    c["n"] = lambda e, cause: (e["observed"] if "observed" in e else e["main"])["deaths"][cause]
    import math
    c["boot"] = lambda k, unite=1, n=2: (f"{math.exp(unite * j['bootstrap'][k]['low']):.{n}f} to {math.exp(unite * j['bootstrap'][k]['high']):.{n}f}")
    return c


def rendre(nom: str, c: dict) -> str:
    source = (SOURCES / f"{nom}.md").read_text(encoding="utf-8")
    texte = MARQUE.sub(lambda m: str(eval(m[1], {"__builtins__": {"round": round, "len": len, "sum": sum, "min": min, "max": max, "int": int, "abs": abs}}, c)), source)  # noqa: S307 : nos propres sources
    texte = re.sub(r"\(((?:[\w -]*HR )?)([\d.]+) \(95% CI ([\d.]+ to [\d.]+)\)", r"(\1\2; 95% CI \3", texte)      # pas de parenthèses emboîtées
    return texte.replace("0.00 to", "<0.01 to")


def main() -> int:
    c = contexte()
    for nom in DOCUMENTS:
        t = rendre(nom, c)
        (ICI / f"{nom}.md").write_text(t, encoding="utf-8")
        print(f"{nom}.md : {len(t.split())} mots")
    return 0


if __name__ == "__main__":
    sys.exit(main())
