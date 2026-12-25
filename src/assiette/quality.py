"""Contrôles de qualité : une erreur de données donne un tableau plausible et faux."""

from __future__ import annotations

import numpy as np
import pandas as pd
from scipy.stats import binomtest

from . import analyse, config, features, litterature

OK, ALERTE, ECHEC = "ok", "alerte", "echec"


def _controle(nom, constat, statut, commentaire="") -> dict:
    return {"contrôle": nom, "constat": constat, "statut": statut, "commentaire": commentaire}


def unicite(table: pd.DataFrame, cles: list[str], nom: str) -> dict:
    d = int(table.duplicated(cles).sum())
    return _controle(f"unicité {nom}", f"{len(table)} lignes, {d} doublon(s)", OK if d == 0 else ECHEC)


def postes_ranges(regime: pd.DataFrame) -> dict:
    """Chaque poste de la FAO est rangé dans une famille, et une seule."""
    ranges = [p for ps in config.FAMILLES.values() for p in ps]
    absents = sorted(set(regime["poste"]) - set(ranges))
    doubles = len(ranges) - len(set(ranges))
    return _controle("postes alimentaires tous rangés", f"{len(absents)} oublié(s), {doubles} en double",
                     OK if not absents and not doubles else ECHEC, ", ".join(absents))


def regime_contre_macro(regime: pd.DataFrame, macro: pd.DataFrame) -> list[dict]:
    """Deux tables de la FAO, par aliment et par nutriment, doivent donner le même total."""
    a = regime.groupby(["lieu", "annee"])["valeur"].sum()
    b = macro.groupby(["lieu", "annee"])["valeur"].sum()
    e = ((a - b) / b).dropna().abs()
    etudies = e[e.index.get_level_values("lieu").isin(config.PAYS)]
    autres = (e > 0.10).groupby("lieu").mean()
    n = int((autres > 0.5).sum())
    return [_controle("calories par aliment = par nutriment (lieux étudiés)", f"écart médian "
                      f"{100 * etudies.median():.1f} %, maximal {100 * etudies.max():.1f} %",
                      OK if etudies.max() < 0.05 else ALERTE if etudies.max() < 0.10 else ECHEC,
                      f"le plus grand écart : {config.PAYS[etudies.idxmax()[0]]}, {etudies.idxmax()[1]}"),
            _controle("même contrôle, tous les pays", f"{n} pays sur {len(autres)} avec plus de 10 % d'écart",
                      OK if n == 0 else ALERTE, "des céréales locales (mil, sorgho) manquent à la source : "
                      "pays écartés de l'analyse")]


def rupture_fao(viande: pd.DataFrame) -> dict:
    """La FAO a changé de méthode en 2010 : un saut cette année-là n'est pas un changement de régime."""
    sauts = []
    for lieu in config.PAYS:
        r = analyse.viande_par_an(viande, lieu)["rouge"].pct_change()
        if 2010 in r.index:
            sauts.append((config.PAYS[lieu], abs(r[2010]) / r.drop(2010).abs().median(), 100 * r[2010]))
    pire = max(sauts, key=lambda s: s[1])
    return _controle("rupture de méthode FAO en 2010", " ; ".join(f"{n} {v:+.1f} %" for n, _, v in sauts),
                     OK if pire[1] < 4 else ALERTE, "saut de la viande rouge l'année du changement de méthode")


def energie_calculee(sr: pd.DataFrame) -> dict:
    """Aucun aliment ne dépasse l'énergie d'une graisse pure, ni 100 g de contenu pour 100 g."""
    haut = int((sr["energie"] > 905).sum())
    masse = int((sr[["eau", "proteines"]].sum(axis=1) > 101).sum())
    negatifs = int((sr[features.NOMS_NUTRIMENTS] < 0).sum().sum())
    faux = haut + masse + negatifs
    return _controle("teneurs physiquement possibles", f"{faux} valeur(s) impossible(s) sur {len(sr)} aliments",
                     OK if faux == 0 else ECHEC)


def couverture_nutriments(alim: pd.DataFrame) -> dict:
    m = alim[features.NOMS_NUTRIMENTS].isna().mean()
    return _controle("teneurs renseignées", f"{100 * (1 - m.mean()):.1f} % ; la moins connue : {m.idxmax()} "
                     f"({100 * (1 - m.max()):.0f} %)", OK if m.max() < 0.25 else ALERTE if m.max() < 0.5 else ECHEC)


def aliments_repere(alim: pd.DataFrame) -> dict:
    """Des aliments dont le degré de transformation ne fait pas débat."""
    attendus = {"Spinach, raw": features.BRUT, "Apples, raw, with skin": features.BRUT,
                "Lentils, raw": features.BRUT, "Beef, ground, 80% lean meat / 20% fat, raw": features.BRUT,
                "Cheese, cheddar": features.TRANSFORME, "Spinach, canned": features.TRANSFORME,
                "Snacks, potato chips, plain, salted": features.ULTRA, "Frankfurter, beef, heated": features.ULTRA,
                "Candies, milk chocolate": features.ULTRA}
    faux = [k for k, v in attendus.items() if features._trouver(alim, k)["niveau"] != v]
    return _controle("classement d'aliments repères", f"{len(attendus) - len(faux)} justes sur {len(attendus)}",
                     OK if not faux else ECHEC, ", ".join(faux))


def relecture(alim: pd.DataFrame, lue: pd.DataFrame) -> dict:
    """Le classement automatique contre une relecture à la main d'aliments tirés au hasard."""
    t = lue.merge(alim[["ndb", "niveau"]], on="ndb")
    faux = t[t["niveau"] != t["relecture"]]
    ic = binomtest(len(faux), len(t)).proportion_ci(method="exact")
    return _controle("classement relu à la main", f"{len(faux)} erreur(s) sur {len(t)}, soit {100 * len(faux) / len(t):.0f} % "
                     f"[{100 * ic.low:.0f} ; {100 * ic.high:.0f}]", OK if ic.high < 0.15 else ALERTE if ic.high < 0.3 else ECHEC,
                     ", ".join(faux["description"]))


def nhanes(p: pd.DataFrame) -> list[dict]:
    poids = p["poids"].sum() / 1e6
    manque = int(p[["age", "femme", "kcal", "rouge", "charcuterie", "satures_pct", "mois"]].isna().sum().sum())
    taux = 1000 * p["deces"].sum() / (p["mois"].sum() / 12)
    age = p.loc[p["deces"] == 1, "age"].mean() - p.loc[p["deces"] == 0, "age"].mean()
    psu = p.groupby("strate")["grappe"].nunique()
    causes = int(((p["deces"] == 1) & (p["cause"] == 0)).sum())
    return [
        _controle("population représentée", f"{poids:.0f} millions d'adultes", OK if 170 < poids < 250 else ECHEC,
                  "environ 200 à 230 millions d'adultes aux États-Unis sur la période"),
        _controle("variables d'intérêt complètes", f"{manque} valeur(s) manquante(s)", OK if manque == 0 else ECHEC),
        _controle("mortalité plausible", f"{taux:.1f} décès pour 1 000 personnes-années", OK if 5 < taux < 25 else ECHEC),
        _controle("les défunts étaient plus âgés", f"{age:.0f} ans d'écart à l'entrée", OK if age > 10 else ECHEC),
        _controle("au moins deux grappes par strate", f"{int((psu < 2).sum())} strate(s) à grappe unique sur {len(psu)}",
                  OK if (psu >= 2).all() else ECHEC),
        _controle("cause renseignée pour chaque décès", f"{causes} décès sans cause", OK if causes == 0 else ALERTE,
                  "comptés dans la mortalité toutes causes seulement"),
    ]


def causes_codees(p: pd.DataFrame) -> dict:
    """Une cause analysée doit apparaître dans chaque cycle où on la cherche.

    Zéro décès par accident dans un cycle n'est pas une bonne nouvelle, c'est une cause non codée. On
    compare le zéro au nombre attendu d'après les autres cycles (probabilité de Poisson < 1 sur 1 000).
    """
    absents = []
    morts = p[p["deces"] == 1]
    for cause, codes in config.CAUSES.items():
        if codes is None:
            continue
        m = morts[analyse.comparable(morts, cause)]
        for code in codes:
            n = m["cause"].eq(code).groupby(m["cycle"]).agg(["sum", "size"])
            autres = (n["sum"].sum() - n["sum"]) / (n["size"].sum() - n["size"]).clip(lower=1)
            vides = n["sum"] == 0      # cycles vides pris ensemble : isolé, un cycle court peut l'être par hasard
            if np.exp(-(autres * n["size"])[vides].sum()) < 1e-3:
                absents.append(f"{cause} (code {code}) en {', '.join(map(str, n.index[vides]))}")
    return _controle("causes de décès codées dans les cycles analysés", f"{len(absents)} absence(s) inexplicable(s)",
                     OK if not absents else ECHEC, ", ".join(absents))


def tabac_retrouve(p: pd.DataFrame) -> dict:
    """Témoin positif : un effet connu, d'ampleur connue, doit ressortir."""
    m = analyse.mortalite(p, analyse.exposition(p).join(analyse.covariables(p))).rapport("fumeur")
    return _controle("témoin positif : le tabac tue", f"risque multiplié par {m['rr']:.2f} "
                     f"[{m['bas']:.2f} ; {m['haut']:.2f}]", OK if m["bas"] > 1.4 and m["haut"] < 4 else ECHEC)


def citations(resumes: str | None, versionnees: pd.DataFrame | None = None) -> dict:
    v = litterature.relire(versionnees) if resumes is None else litterature.verifier(resumes)
    faux = v[~v["trouve"]]
    return _controle("extraits d'études retrouvés mot pour mot", f"{len(v) - len(faux)} sur {len(v)}",
                     OK if faux.empty else ECHEC, ", ".join(faux["source"]))


def series_discours(n: pd.DataFrame, pubmed: pd.DataFrame) -> list[dict]:
    trous = int((n.groupby(["corpus", "expression"])["annee"].nunique() != n["annee"].nunique()).sum())
    larges = pubmed.pivot(index="annee", columns="requete", values="articles")
    incoherent = int((larges["viande_rouge_risque"] > larges["viande_rouge"]).sum())
    manque = int(np.isnan(larges.to_numpy(float)).sum())
    return [_controle("séries de livres sans trou", f"{trous} série(s) incomplète(s)", OK if trous == 0 else ECHEC),
            _controle("comptes PubMed cohérents", f"{incoherent} année(s) où la partie dépasse le tout, "
                      f"{manque} manquante(s)", OK if incoherent + manque == 0 else ECHEC)]


def controler_tout(d: dict) -> pd.DataFrame:
    lignes = [unicite(d["regime"], ["lieu", "annee", "poste"], "du régime"),
              unicite(d["aliments"], ["fdc_id"], "des aliments"),
              postes_ranges(d["regime"]), *regime_contre_macro(d["regime"], d["macro"]), rupture_fao(d["viande"]),
              energie_calculee(d["sr_legacy"]), couverture_nutriments(d["aliments"]), aliments_repere(d["aliments"]),
              relecture(d["aliments"], d["relecture"]),
              *nhanes(d["adultes"]), causes_codees(d["adultes"]), tabac_retrouve(d["adultes"]), citations(d.get("resumes"), d.get("citations")),
              *series_discours(d["ngrams"], d["pubmed"])]
    return pd.DataFrame(lignes)
