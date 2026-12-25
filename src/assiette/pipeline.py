"""Orchestration : python -m assiette.pipeline [--etapes collecte parsing …]."""

from __future__ import annotations

import argparse
import json
import sys
import time

import pandas as pd

from . import analyse, collect, config, features, litterature, parse, quality, robustesse

ETAPES = ["collecte", "parsing", "tables", "qualite", "resultats", "robustesse", "figures"]
TABLES = ["regime", "macro", "viande", "sr_legacy", "evolution", "adultes", "ngrams", "pubmed"]


def charger(nom: str) -> pd.DataFrame:
    chemin = config.PROCESSED / f"{nom}.parquet"
    if not chemin.exists():
        raise FileNotFoundError(f"{nom}.parquet absent : lancez « make pipeline »")
    return pd.read_parquet(chemin)


def charger_tout() -> dict:
    d = {n: charger(n) for n in TABLES}
    d["aliments"] = features.aliments(d["sr_legacy"])
    d["relecture"] = pd.read_csv(config.PROCESSED / "relecture_transformation.csv")
    resumes = config.RAW / "pubmed" / "resumes.txt"
    if resumes.exists():
        d["resumes"] = resumes.read_text(encoding="utf-8")
    else:      # les résumés appartiennent aux éditeurs : seul le résultat du contrôle est versionné
        d["citations"] = pd.read_csv(config.PROCESSED / "citations.csv", dtype={"pmid": str})
    return d


def tables() -> None:
    """Tables légères, versionnées : elles suffisent à rejouer toute l'analyse."""
    config.PROCESSED.mkdir(parents=True, exist_ok=True)
    lire = {n: pd.read_parquet(config.INTERIM / f"{n}.parquet") for n in
            ("regime", "macro", "viande", "sr_legacy", "sr11", "nhanes_brut", "ngrams")}
    adultes, etapes = features.adultes(lire["nhanes_brut"])
    sortie = {**{n: lire[n] for n in ("regime", "macro", "viande", "sr_legacy", "ngrams")},
              "evolution": features.evolution_teneurs(lire["sr_legacy"], lire["sr11"]), "adultes": adultes,
              "pubmed": pd.read_csv(config.RAW / "pubmed" / "annuel.csv")}
    for nom, t in sortie.items():
        if nom != "ngrams":      # fréquences de l'ordre de 1e-7 : surtout ne pas les arrondir
            r = t.select_dtypes("float").columns
            t = t.assign(**t[r].round(5))
        t.to_parquet(config.PROCESSED / f"{nom}.parquet", compression="zstd", index=False)
    (config.PROCESSED / "population.json").write_text(json.dumps(etapes, indent=1, ensure_ascii=False), encoding="utf-8")
    litterature.verifier((config.RAW / "pubmed" / "resumes.txt").read_text(encoding="utf-8")).to_csv(
        config.PROCESSED / "citations.csv", index=False)


def resultats(d: dict) -> dict:
    """Tous les chiffres du rapport, dans un seul fichier JSON."""
    p, alim, sr = d["adultes"], d["aliments"], d["sr_legacy"]
    lignes = lambda t: t.to_dict("records")
    paires = features.paires(sr)
    sans = paires[paires["procede"] != "raffinage puis enrichissement"]
    avec_age = analyse.covariables(p).join(p["age"])
    lam = {c: analyse.attenuation(p, c, avec_age) for c in ("rouge", "charcuterie")}
    m = analyse.mortalite(p, analyse.exposition(p).join(analyse.covariables(p)))
    return {
        "regime": lignes(analyse.bilan_regime(d["regime"])),
        "viande": {config.PAYS[lieu]: {str(a): analyse.viande_par_an(d["viande"], lieu).loc[a].to_dict()
                                       for a in (1961, 1976, 1991, 2006, 2024)} for lieu in config.PAYS},
        "aliments": {"total": len(alim), "denrees": int(alim["denree"].nunique()),
                     "par_niveau": alim["niveau"].value_counts().to_dict()},
        "ecart_transformation": lignes(analyse.ecart_transformation(alim)),
        "ecart_mineraux": lignes(analyse.ecart_transformation(alim, "densite_propre")),
        "paires": {"nombre": len(sans), "en_baisse": int((sans["apres_kcal"] < sans["avant_kcal"]).sum()),
                   "ratio_median": float((sans["apres_kcal"] / sans["avant_kcal"]).median()),
                   "ratio_sodium_median": float((sans["sodium_apres"] / sans["sodium_avant"].clip(lower=1)).median())},
        "pertes": lignes(analyse.pertes_par_nutriment(paires)),
        "evolution": lignes(analyse.bilan_evolution(d["evolution"])),
        "evolution_seche": lignes(analyse.bilan_evolution(d["evolution"], "ratio_sec")),
        "aliments_compares": int(d["evolution"]["ndb"].nunique()),
        "population": json.loads((config.PROCESSED / "population.json").read_text(encoding="utf-8")),
        "suivi_median_ans": float(p["mois"].median() / 12), "deces": int(p["deces"].sum()),
        "ajustements": lignes(analyse.ajustements_progressifs(p)), "temoins": lignes(analyse.temoins(p)),
        "attenuation": lam, "attenuation_brute": {c: analyse.attenuation(p, c) for c in lam},
        "detectable": {c: {"declare": analyse.puissance(m.rapport(c)["erreur"]),
                           "reel": analyse.puissance(m.rapport(c)["erreur"], lam[c])} for c in lam},
        "substitutions": lignes(pd.concat([analyse.substitutions(p, c) for c in ("toutes causes", "accident")])), "profil": lignes(analyse.profil(p)),
        "satures": analyse.satures(p), "hemoglobine": analyse.hemoglobine(p),
        "echange": lignes(analyse.echange(p, analyse.compositions(sr))),
        "echange_maigre": lignes(analyse.echange(p, analyse.compositions(sr, analyse.ALIMENTS_MAIGRES))),
        "reperes": lignes(analyse.reperes(d["ngrams"], d["viande"])),
        "correlations": lignes(analyse.correlations(d["ngrams"], d["viande"])),
        "cadrage": lignes(analyse.cadrage(d["pubmed"]).iloc[[7, 17, 27, 37, 47, 57]]),
    }


def main(arguments=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--etapes", nargs="+", choices=ETAPES, default=ETAPES)
    etapes = parser.parse_args(arguments).etapes
    d = None
    for etape in [e for e in ETAPES if e in etapes]:
        debut = time.perf_counter()
        if etape in ("qualite", "resultats", "robustesse") and d is None:
            d = charger_tout()
        if etape == "collecte":
            collect.collecter()
        elif etape == "parsing":
            parse.mettre_a_plat()
        elif etape == "tables":
            tables()
        elif etape == "qualite":
            bilan = quality.controler_tout(d)
            bilan.to_csv(config.PROCESSED / "controles_qualite.csv", index=False)
            print(bilan.to_string(index=False))
            if (bilan["statut"] == quality.ECHEC).any():
                print("Un contrôle a échoué : la suite est interrompue.", file=sys.stderr)
                return 1
        elif etape == "resultats":
            config.REPORTS.mkdir(exist_ok=True)
            (config.REPORTS / "resultats.json").write_text(
                json.dumps(resultats(d), indent=1, ensure_ascii=False, default=float), encoding="utf-8")
        elif etape == "robustesse":
            robustesse.mortalite(d["adultes"]).round(5).to_csv(config.PROCESSED / "sensibilite_mortalite.csv", index=False)
            robustesse.densite(d["sr_legacy"]).round(3).to_csv(config.PROCESSED / "sensibilite_densite.csv", index=False)
            robustesse.injection(d["adultes"], repetitions=500).round(4).to_csv(config.PROCESSED / "injection.csv", index=False)
        elif etape == "figures":
            from . import viz
            viz.tout()
        print(f"[{etape}] {time.perf_counter() - debut:.1f} s")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
