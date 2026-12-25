"""Les figures du rapport. Le titre énonce la conclusion, le sous-titre la mesure."""

from __future__ import annotations

import textwrap

import matplotlib as mpl
import matplotlib.pyplot as plt
import matplotlib.ticker
import numpy as np
import pandas as pd

from . import analyse, config, features, litterature

BLEU, ORANGE, VERT = "#257de0", "#f47230", "#00b894"
GRIS, ENCRE, ENCRE2 = "#b8b8b8", "#191919", "#666666"
FAO = "Données : FAO (bilans alimentaires), via Our World in Data. Calculs de l'auteur."
USDA = "Données : USDA, SR Legacy (2018). Calculs de l'auteur."
CDC = "Données : NHANES 2005-2018 et registre des décès 2019 (CDC), FPED (USDA). Calculs de l'auteur."


def _virgule(formateur):
    if getattr(formateur, "virgule", False):
        return formateur

    def avec_virgule(self, x, pos=None):
        return formateur(self, x, pos).replace(".", ",")
    avec_virgule.virgule = True
    return avec_virgule


def style() -> None:
    # Virgule décimale sur les axes, sans dépendre d'une locale française installée.
    mpl.ticker.ScalarFormatter.__call__ = _virgule(mpl.ticker.ScalarFormatter.__call__)
    mpl.rcParams.update({
        "figure.dpi": 110, "savefig.dpi": 160, "savefig.bbox": "tight", "font.size": 10,
        "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": "#cccccc",
        "axes.grid": True, "axes.axisbelow": True, "grid.color": "#ececec", "grid.linewidth": 0.8,
        "xtick.color": ENCRE2, "ytick.color": ENCRE2, "text.color": ENCRE,
        "axes.labelcolor": ENCRE2, "legend.frameon": False, "figure.facecolor": "white"})


def _fr(x: float, d: int = 1) -> str:
    return f"{x:.{d}f}".replace(".", ",").replace("-", "−")


def _habiller(fig, titre: str, sous_titre: str, source: str) -> None:
    """Titre, sous-titre et source placés en points : ils ne chevauchent jamais les axes."""
    largeur = int(fig.get_figwidth() * 13.5)
    haut = fig.get_figheight() * 72
    sous = textwrap.wrap(sous_titre, largeur)
    if len(sous) > 1 and len(sous[-1]) < 0.35 * largeur:      # pas de mot isolé sur la dernière ligne
        sous = textwrap.wrap(sous_titre, int(0.8 * largeur))
    y = haut + 14 * len(sous) + 12
    fig.text(0.01, y / haut, titre, fontsize=13, fontweight="bold", va="bottom")
    fig.text(0.01, (y - 5) / haut, "\n".join(sous), fontsize=9.5, color=ENCRE2, va="top")
    fig.text(0.01, -10 / haut, source, fontsize=7.5, color="#888888", va="top")


def _haltere(ax, noms, avant, apres, etiquettes, couleurs=(GRIS, BLEU)):
    y = np.arange(len(noms))[::-1]
    ax.hlines(y, np.minimum(avant, apres), np.maximum(avant, apres), color="#dddddd", lw=2.5, zorder=1)
    ax.scatter(avant, y, s=84, color=couleurs[0], edgecolor="white", label=etiquettes[0], zorder=2)
    ax.scatter(apres, y, s=40, color=couleurs[1], edgecolor="white", label=etiquettes[1], zorder=3)
    ax.set_yticks(y, noms, color=ENCRE)
    ax.tick_params(axis="y", length=0)
    ax.grid(axis="y", visible=False)


def _foret(ax, noms, t, couleur=BLEU, decalage=0.0, etiquette=None, texte=True):
    """Rapports de risque et intervalles ; le trait vertical à 1 signifie « aucun lien »."""
    y = np.arange(len(noms))[::-1] + decalage
    ax.hlines(y, t["bas"], t["haut"], color=couleur, lw=2)
    ax.scatter(t["rr"], y, s=46, color=couleur, edgecolor="white", zorder=3, label=etiquette)
    if texte:
        for v, h, yy in zip(t["rr"], t["haut"], y):
            ax.annotate(_fr(v, 2), (h, yy), xytext=(5, 0), textcoords="offset points", va="center", fontsize=8.5,
                        color=ENCRE)
    ax.axvline(1, color=ENCRE2, lw=1, zorder=0)
    ax.grid(axis="y", visible=False)


def _log(ax, reperes):
    ax.set_xscale("log")
    ax.set_xticks(reperes, [_fr(r, 2).rstrip("0").rstrip(",") for r in reperes])
    ax.xaxis.set_minor_locator(mpl.ticker.NullLocator())


# --- 1. Le régime -------------------------------------------------------------------------------


def regime(bilan: pd.DataFrame):
    fig, axes = plt.subplots(1, 3, figsize=(11.5, 4.2), layout="constrained", sharey=True, sharex=True)
    for ax, (lieu, nom) in zip(axes, config.PAYS.items()):
        b = bilan[bilan["lieu"] == lieu]
        _haltere(ax, b["famille"], b["part_avant"], b["part_apres"], ("1961-1963", "2022-2024"))
        ax.set_title(nom, loc="left", fontsize=11)
        ax.set_xlabel("part des calories (%)")
    axes[0].legend(loc="lower right", fontsize=8.5, handletextpad=0.2)
    _habiller(fig, "En soixante ans, les huiles végétales ont le plus gagné, pas la viande rouge",
              "Part de chaque famille d'aliments dans les calories disponibles par personne, moyennes sur trois ans", FAO)
    return fig


def viandes(v: pd.DataFrame):
    fig, axes = plt.subplots(1, 3, figsize=(11.5, 3.7), layout="constrained", sharey=True)
    for ax, (lieu, nom) in zip(axes, config.PAYS.items()):
        t = analyse.viande_par_an(v, lieu)
        for c, couleur, mot in (("rouge", ORANGE, "viande rouge"), ("volaille", BLEU, "volaille")):
            ax.plot(t.index, t[c], color=couleur, lw=2, label=mot)
            ax.annotate(f"{t[c].iloc[-1]:.0f}", (t.index[-1], t[c].iloc[-1]), xytext=(5, 0),
                        textcoords="offset points", va="center", fontsize=9)
        ax.set_title(nom, loc="left", fontsize=11)
        ax.set(ylim=(0, 92))
        ax.grid(axis="x", visible=False)
    axes[0].set_ylabel("kg par personne et par an")
    axes[2].legend(loc="upper left", fontsize=9)
    _habiller(fig, "La viande rouge a passé son sommet en France et aux États-Unis, pas dans le monde",
              "Viande disponible par personne : rouge (bœuf, porc, mouton) et volaille, de 1961 à 2024", FAO)
    return fig


# --- 2. Micronutriments ---------------------------------------------------------------------------


def densite_familles(alim: pd.DataFrame):
    g = analyse.par_famille(alim)
    ordre = ["Légumes", "Poissons", "Viandes", "Lait et œufs", "Légumineuses", "Fruits", "Noix et graines", "Céréales"]
    fig, ax = plt.subplots(figsize=(8.5, 4.2), layout="constrained")
    y = {f: len(ordre) - i for i, f in enumerate(ordre)}
    for f in ordre:
        m = g.loc[g["famille"] == f, "median"]
        ax.hlines(y[f], m.min(), m.max(), color="#dddddd", lw=2.5, zorder=1)
    for niveau, c in zip(features.NIVEAUX, (VERT, BLEU, ORANGE)):
        t = g[(g["niveau"] == niveau) & g["famille"].isin(ordre)]
        ax.scatter(t["median"], t["famille"].map(y), s=60, color=c, edgecolor="white", label=niveau, zorder=3)
    ax.set_yticks(list(y.values()), list(y), color=ENCRE)
    ax.tick_params(axis="y", length=0)
    ax.grid(axis="y", visible=False)
    ax.set(xlabel="densité en micronutriments pour 100 kcal (% des apports de référence, moyenne de 16)", xlim=(0, None))
    ax.legend(loc="lower right")
    _habiller(fig, "L'aliment peu transformé est presque toujours le plus dense",
              "Densité médiane des denrées de chaque famille, selon leur degré de transformation "
              "(au moins 8 denrées par point)", USDA)
    return fig


def paires(p: pd.DataFrame):
    p = p.assign(r=p["apres_kcal"] / p["avant_kcal"]).sort_values("r")
    fig, ax = plt.subplots(figsize=(9, 7), layout="constrained")
    _haltere(ax, p["paire"], p["avant_kcal"], p["apres_kcal"], ("avant", "après transformation"), (VERT, ORANGE))
    _log(ax, [1.5, 3, 5, 10, 20, 50])
    ax.set_xlabel("densité en micronutriments pour 100 kcal (%, échelle logarithmique)")
    ax.legend(loc="upper right")
    n = int((p["r"] < 1).sum())
    _habiller(fig, f"À matière première égale, la densité baisse dans {n} cas sur {len(p)}",
              "Même aliment avant et après transformation, du plus appauvri (en haut) au plus enrichi (en bas)", USDA)
    return fig


def pertes(t: pd.DataFrame):
    fig, ax = plt.subplots(figsize=(8, 4.8), layout="constrained")
    v = 100 * (t["ratio"] - 1)
    b = ax.barh(t["nutriment"], v, color=BLEU, height=0.65)
    ax.bar_label(b, labels=[f"{_fr(x, 0)} %" for x in v], padding=4, color=ENCRE, fontsize=9)
    ax.invert_yaxis()
    ax.set(xlabel="variation médiane de la teneur par calorie (%)", xlim=(-85, 0))
    ax.grid(axis="y", visible=False)
    ax.tick_params(axis="y", labelcolor=ENCRE, length=0)
    _habiller(fig, "La vitamine C et les folates sont les premiers perdus",
              "Teneur après transformation rapportée à la teneur avant, à calories égales ; "
              "médiane des paires sans enrichissement", USDA)
    return fig


def evolution(t: pd.DataFrame):
    t = t[~t["nutriment"].isin(["eau"])].replace({"nutriment": {"proteines": "protéines"}})
    fig, ax = plt.subplots(figsize=(8, 4.6), layout="constrained")
    tranche = (t["haut"] < 1) | (t["bas"] > 1)
    noms = [f"{n} ({r})" for n, r in zip(t["nutriment"], t["reanalyses"])]
    y = np.arange(len(t))[::-1]
    for masque, c, mot in ((tranche, BLEU, "écart net"), (~tranche, GRIS, "compatible avec « rien n'a changé »")):
        ax.hlines(y[masque], 100 * (t.loc[masque, "bas"] - 1), 100 * (t.loc[masque, "haut"] - 1), color=c, lw=2)
        ax.scatter(100 * (t.loc[masque, "ratio"] - 1), y[masque], s=46, color=c, edgecolor="white", zorder=3, label=mot)
    ax.axvline(0, color=ENCRE2, lw=1, zorder=0)
    ax.set_yticks(y, noms, color=ENCRE)
    ax.tick_params(axis="y", length=0)
    ax.grid(axis="y", visible=False)
    ax.set_xlabel("variation médiane entre l'édition 1997 et l'édition 2018 (%)")
    ax.legend(loc="lower left", fontsize=9)
    _habiller(fig, "Depuis 1997, pas d'effondrement visible des teneurs des fruits et légumes crus",
              "Teneurs réanalysées entre les deux éditions de la base américaine, rapportées à la matière sèche ; "
              "entre parenthèses, le nombre d'aliments", "Données : USDA, SR11 (1997) et SR Legacy (2018). Calculs de l'auteur.")
    return fig


# --- 3. Viande rouge et santé ----------------------------------------------------------------------


def profil(t: pd.DataFrame):
    variables = [("fumeur", "fumeurs (%)"), ("etudes_sup", "diplômés du supérieur (%)"),
                 ("actif", "actifs physiquement (%)"), ("fibres_g_e", "fibres (g / 1 000 kcal)")]
    fig, axes = plt.subplots(1, 4, figsize=(11.5, 2.9), layout="constrained")
    for ax, (v, titre) in zip(axes, variables):
        ax.plot(t["groupe"], t[v], color=BLEU, lw=2, marker="o", ms=7, mec="white")
        for i in (0, len(t) - 1):
            ax.annotate(_fr(t[v].iloc[i], 0 if v != "fibres_g_e" else 1), (t["groupe"].iloc[i], t[v].iloc[i]),
                        xytext=(0, 8), textcoords="offset points", ha="center", fontsize=9)
        ax.set_title(titre, loc="left", fontsize=10)
        ax.set_xticks(t["groupe"], ["aucune", "peu", "moyen", "beaucoup"], fontsize=8.5)
        ax.set_ylim(0, 1.25 * t[v].max())
        ax.margins(x=0.12)
        ax.grid(axis="x", visible=False)
    _habiller(fig, "Manger beaucoup de viande rouge va avec tout un mode de vie",
              "Moyennes à âge et sexe égaux, selon la viande rouge déclarée (trois tiers de consommateurs)", CDC)
    return fig


def ajustements(t: pd.DataFrame):
    fig, axes = plt.subplots(1, 2, figsize=(11, 3.8), layout="constrained", sharey=True)
    noms = list(analyse.BLOCS)
    for ax, cause in zip(axes, ("toutes causes", "cardiovasculaire")):
        for a, c, d, mot in (("rouge", ORANGE, 0.14, "viande rouge (100 g/j)"),
                             ("charcuterie", BLEU, -0.14, "charcuterie (50 g/j)")):
            _foret(ax, noms, t[(t["cause"] == cause) & (t["aliment"] == a)], c, d, mot)
        ax.set_title(f"mortalité {cause}" + (" (cycles 2005-2014)" if cause == "cardiovasculaire" else ""), loc="left", fontsize=11)
        _log(ax, [0.8, 0.9, 1, 1.2, 1.5])
        ax.set_xlabel("rapport de risque de décès")
        ax.margins(x=0.09)
    axes[0].set_yticks(np.arange(len(noms))[::-1], noms, color=ENCRE)
    axes[0].tick_params(axis="y", length=0)
    fig.legend(*axes[0].get_legend_handles_labels(), loc="outside lower right", ncols=2, fontsize=9)
    _habiller(fig, "Dans l'enquête américaine, pas de lien visible avec la mortalité totale",
              "Risque associé à chaque aliment à mesure qu'on tient compte du reste (cumulatif, de haut en bas) ; "
              "1 = aucun lien ; traits : intervalles à 95 %", CDC)
    return fig


def temoins(t: pd.DataFrame):
    causes = list(config.CAUSES)
    fig, axes = plt.subplots(1, 2, figsize=(10.5, 3.4), layout="constrained", sharey=True)
    for ax, (v, c, titre, rep) in zip(axes, (("rouge", ORANGE, "viande rouge, par 100 g/j", [0.8, 1, 1.25, 1.5, 2]),
                                             ("fumeur", GRIS, "tabac (témoin positif)", [1, 2, 5, 10, 20]))):
        s = t[t["variable"] == v].set_index("cause").loc[causes]
        _foret(ax, causes, s, c)
        if v == "rouge":
            _foret(ax, ["accident"], s.loc[["accident"]], BLEU, texte=False)
        _log(ax, rep)
        ax.set_title(titre, loc="left", fontsize=11)
        ax.set_xlabel("rapport de risque de décès")
        ax.margins(x=0.1)
    n = t[t["variable"] == "rouge"].set_index("cause")["evenements"]
    axes[0].set_yticks(np.arange(len(causes))[::-1], [f"{c} ({n[c]} décès)" for c in causes], color=ENCRE)
    axes[0].tick_params(axis="y", length=0)
    _habiller(fig, "Signal d'alarme : la viande rouge « prédit » aussi les morts par accident",
              "Même modèle pour chaque cause de décès. En bleu, le témoin négatif : aucun mécanisme direct ne relie "
              "l'assiette aux accidents. Mode de vie mal corrigé ou hasard, ce lien empêche de conclure pour les autres. "
              "AVC, respiratoire et accidents : cycles 2005-2014 seulement, les autres ne les codent pas", CDC)
    return fig


def injection(t: pd.DataFrame, lam: float):
    fig, ax = plt.subplots(figsize=(7.5, 4), layout="constrained")
    ax.plot([1, 2], [1, 2], color=GRIS, lw=1.5)
    ax.annotate("mesure parfaite", (1.62, 1.62), xytext=(-6, 4), textcoords="offset points", ha="right", color=ENCRE2)
    ax.plot(t["effet_reel"], t["rr_retrouve"], color=BLEU, lw=2, marker="o", ms=8, mec="white")
    for r in t.itertuples():
        ax.annotate(f"vu {100 * r.part_detectee:.0f} fois sur 100", (r.effet_reel, r.rr_retrouve), xytext=(0, -16),
                    textcoords="offset points", ha="left" if r.effet_reel > 1 else "center", fontsize=8.5)
    ax.set(xlabel="effet réel introduit (rapport de risque par 100 g/j)", ylabel="effet retrouvé par le modèle",
           ylim=(0.88, 2.05), xlim=(0.93, 2.16))
    _habiller(fig, "Un effet réel modeste passerait inaperçu : deux jours de menus en disent trop peu",
              f"Décès simulés avec un effet connu sur la consommation habituelle, dont les rappels ne "
              f"captent que {100 * lam:.0f}\u00a0% de la variance ; {t['simulations'].iloc[0]} simulations par effet, avec le modèle complet", CDC)
    return fig


def publiees():
    r = litterature.RISQUES
    r = r[r["issue"].isin(["mortalité", "diabète", "cancer colorectal", "maladie coronaire", "accidents cardiovasculaires"])]
    r = r.iloc[np.argsort(r["exposition"].str.contains("satur").to_numpy(), kind="stable")]
    noms = [f"{e} · {i}\n{a}, {n}" for e, i, a, n in zip(r["exposition"], r["issue"], r["etude"], r["annee"])]
    fig, ax = plt.subplots(figsize=(9, 7.4), layout="constrained")
    y = np.arange(len(r))[::-1]
    for type_, c in ((litterature.COHORTES, BLEU), (litterature.ESSAIS, ORANGE)):
        k = (r["type"] == type_).to_numpy()
        ax.hlines(y[k], r["bas"][k], r["haut"][k], color=c, lw=2)
        ax.scatter(r["rr"][k], y[k], s=46, color=c, edgecolor="white", zorder=3, label=type_)
    for v, h, yy in zip(r["rr"], r["haut"], y):
        ax.annotate(_fr(v, 2), (h, yy), xytext=(5, 0), textcoords="offset points", va="center", fontsize=9)
    ax.axvline(1, color=ENCRE2, lw=1, zorder=0)
    ax.set_yticks(y, noms, fontsize=8.5, color=ENCRE)
    ax.tick_params(axis="y", length=0)
    ax.grid(axis="y", visible=False)
    _log(ax, [0.7, 0.8, 0.9, 1, 1.1, 1.25, 1.4])
    ax.margins(x=0.08)
    ax.set_xlabel("rapport de risque (1 = aucun lien)")
    ax.legend(loc="upper left")
    _habiller(fig, "Les grandes cohortes trouvent un lien faible mais répété pour la viande",
              "Résultats publiés, recopiés avec leur extrait et vérifiés mot pour mot dans PubMed",
              "Sources : PubMed (identifiants dans docs/sources.md).")
    return fig


def echange(t: pd.DataFrame):
    base = t.iloc[0]
    s = t.iloc[1:]
    mesures = [("satures_sup_10", "trop de graisses\nsaturées (> 10 %)"), ("fer_mg_sous_besoin", "fer sous le besoin"),
               ("zinc_mg_sous_besoin", "zinc sous le besoin"), ("b12_ug_sous_besoin", "vitamine B12\nsous le besoin")]
    fig, axes = plt.subplots(1, 4, figsize=(11.5, 2.9), layout="constrained", sharey=True, sharex=True)
    for ax, (v, titre) in zip(axes, mesures):
        d = 100 * (s[v] - base[v])
        b = ax.barh(s["scenario"], d, color=[VERT if x < 0 else ORANGE for x in d], height=0.6)
        ax.bar_label(b, labels=[("+" if x > 0 else "") + _fr(x) for x in d], padding=3, fontsize=8.5, color=ENCRE)
        ax.axvline(0, color=ENCRE2, lw=1)
        ax.set_title(f"{titre}\n(aujourd'hui {100 * base[v]:.0f} %)", loc="left", fontsize=9.5)
        ax.grid(axis="y", visible=False)
        ax.tick_params(axis="y", labelcolor=ENCRE, length=0)
        ax.set_xlabel("points")
    axes[0].invert_yaxis()
    axes[0].margins(x=0.28)
    _habiller(fig, "Moitié moins de viande rouge : un peu moins de saturées, un peu moins de zinc et de B12",
              f"Femmes américaines de 20 à 50 ans : variation de la part concernée si la moitié de leur viande rouge "
              f"({_fr(base['grammes_retires'], 0)} g par jour en moyenne) est remplacée, gramme pour gramme. Bœuf haché à 20 % de gras, "
              f"blanc de poulet, saumon, lentilles", CDC)
    return fig


# --- 4. Le discours -----------------------------------------------------------------------------------


def discours(n: pd.DataFrame, v: pd.DataFrame):
    fig, (h, a, b) = plt.subplots(3, 1, figsize=(10, 7.4), layout="constrained", sharex=True,
                                  height_ratios=[0.85, 1, 0.9])
    c = litterature.CHRONOLOGIE
    y = np.arange(len(c))[::-1]
    for porte, couleur, mot in ((1, ORANGE, "pousse contre la viande rouge ou les saturées"),
                                (-1, VERT, "conteste ce consensus")):
        k = (c["portee"] == porte).to_numpy()
        h.scatter(c["annee"][k], y[k], s=46, color=couleur, edgecolor="white", label=mot, zorder=3)
    for r, yy in zip(c.itertuples(), y):
        gauche = r.annee > 2000
        h.annotate(f"{r.annee}  {r.evenement}", (r.annee, yy), xytext=(-8 if gauche else 8, 0),
                   textcoords="offset points", va="center", ha="right" if gauche else "left", fontsize=8.8)
    h.set(yticks=[], ylim=(-0.7, len(c) - 0.3))
    h.spines["left"].set_visible(False)
    h.legend(loc="upper right", fontsize=8.5)
    en = n[n["corpus"] == "en"]
    for mot, couleur, nom in (("red meat", ORANGE, "« red meat »"), ("saturated fat", BLEU, "« saturated fat »")):
        s = 1e6 * analyse.lisser(en[en["expression"] == mot].set_index("annee")["frequence"]).loc[1940:]
        a.plot(s.index, s, color=couleur, lw=2, label=nom)
    a.set(ylabel="occurrences par million\nde mots (livres, anglais)", ylim=(0, None))
    a.legend(loc="upper left")
    for lieu, couleur in (("United States", ORANGE), ("France", BLEU)):
        t = analyse.viande_par_an(v, lieu)["boeuf"]
        b.plot(t.index, t, color=couleur, lw=2)
        b.annotate(config.PAYS[lieu], (t.index[-1], t.iloc[-1]), xytext=(5, 0), textcoords="offset points",
                   va="center", fontsize=9)
    b.set(ylabel="bœuf disponible\n(kg par pers. et par an)", ylim=(0, 65), xlim=(1940, 2033))
    for ax in (h, a, b):
        ax.grid(axis="x", visible=ax is h)
    h.grid(axis="y", visible=False)
    _habiller(fig, "Le bœuf reculait déjà quand les livres ont le plus parlé de graisses saturées",
              "Repères du débat, fréquence des expressions dans les livres en anglais, et bœuf disponible par personne",
              "Données : Google Books Ngram, FAO via Our World in Data. Repères : docs/sources.md.")
    return fig


def correlations(t: pd.DataFrame):
    traduction = {"computer": "ordinateur", "airport": "aéroport", "jogging": "jogging", "plastic": "plastique",
                  "camera": "appareil photo", "elevator": "ascenseur", "battery": "pile", "satellite": "satellite",
                  "insurance": "assurance", "parking": "parking", "red meat": "viande rouge",
                  "saturated fat": "graisses saturées", "animal fat": "graisse animale",
                  "processed meat": "viande transformée", "less red meat": "moins de viande rouge",
                  "eat red meat": "manger de la viande rouge"}
    fig, axes = plt.subplots(1, 2, figsize=(10.5, 4.6), layout="constrained", sharey=True, sharex=True)
    for ax, (c, titre) in zip(axes, (("niveau", "niveaux lissés"), ("variations", "variations d'une année à l'autre"))):
        y = np.arange(len(t))[::-1]
        for k, couleur, mot in ((~t["temoin"], ORANGE, "expressions sur la viande"), (t["temoin"], GRIS, "mots témoins")):
            ax.hlines(y[k], 0, t.loc[k, c], color=couleur, lw=2)
            ax.scatter(t.loc[k, c], y[k], s=46, color=couleur, edgecolor="white", zorder=3, label=mot)
        ax.axvline(0, color=ENCRE2, lw=1)
        ax.set_title(titre, loc="left", fontsize=11)
        ax.set(xlabel="corrélation avec le bœuf consommé aux États-Unis", xlim=(-1, 1))
        ax.grid(axis="y", visible=False)
    axes[0].set_yticks(y, [traduction[m] for m in t["expression"]], color=ENCRE)
    axes[0].tick_params(axis="y", length=0)
    axes[0].legend(loc="lower left", fontsize=9)
    _habiller(fig, "« Parking » prédit la baisse du bœuf aussi bien que « graisses saturées »",
              "Corrélation, de 1961 à 2022, entre la fréquence d'un mot dans les livres en anglais et la consommation "
              "de bœuf. À gauche les tendances se ressemblent toutes ; à droite, une fois les tendances ôtées, presque plus rien",
              "Données : Google Books Ngram, FAO via Our World in Data. Calculs de l'auteur.")
    return fig


def cadrage(t: pd.DataFrame):
    fig, (a, b, d) = plt.subplots(1, 3, figsize=(12, 3.7), layout="constrained")
    for c, couleur, mot in (("viande_rouge", ORANGE, "viande rouge"), ("satures", BLEU, "graisses saturées")):
        s = t.set_index("annee")[f"{c}_100k"].rolling(3, center=True, min_periods=2).mean()
        a.plot(s.index, s, color=couleur, lw=2, label=mot)
    a.set_title("articles pour 100 000 publiés", loc="left", fontsize=10.5)
    a.legend(loc="upper left")
    for c, couleur, mot in (("viande_rouge", ORANGE, "viande rouge"),
                            ("poisson_consommation", VERT, "poisson (comparaison)")):
        s = 100 * t.set_index("annee")[f"{c}_risque"]
        b.plot(s.index, s, color=couleur, lw=2, label=mot)
    b.set_title("part qui parle de risque ou de maladie (%)", loc="left", fontsize=10.5)
    b.set(ylim=(0, 100), xlim=a.get_xlim())
    b.legend(loc="lower right")
    for c, couleur, mot in (("viande_rouge_cancer", ORANGE, "cancer"), ("viande_rouge_coeur", BLEU, "cœur, cholestérol")):
        s = 100 * t.set_index("annee")[c]
        d.plot(s.index, s, color=couleur, lw=2, label=mot)
    d.set_title("viande rouge : part qui parle de... (%)", loc="left", fontsize=10.5)
    d.set(ylim=(0, 100), xlim=a.get_xlim())
    d.legend(loc="upper left")
    for ax in (a, b, d):
        ax.grid(axis="x", visible=False)
    _habiller(fig, "La recherche s'est emparée de la viande rouge surtout après 1990",
              "Articles de PubMed dont le titre ou le résumé contient l'expression ; au centre et à droite, moyenne sur cinq ans, "
              "quand il y a au moins vingt articles", "Données : PubMed (NCBI). Calculs de l'auteur.")
    return fig


def tout() -> dict:
    from .pipeline import charger_tout

    style()
    d = charger_tout()
    p, alim, sr = d["adultes"], d["aliments"], d["sr_legacy"]
    lam = {"rouge": analyse.attenuation(p, "rouge", analyse.covariables(p).join(p["age"]))}
    t = features.paires(sr)
    figures = {
        "01_regime": regime(analyse.bilan_regime(d["regime"])),
        "02_viandes": viandes(d["viande"]),
        "03_densite_familles": densite_familles(alim),
        "04_paires": paires(t),
        "05_pertes": pertes(analyse.pertes_par_nutriment(t)),
        "06_evolution_teneurs": evolution(analyse.bilan_evolution(d["evolution"], "ratio_sec")),
        "07_profil": profil(analyse.profil(p)),
        "08_ajustements": ajustements(analyse.ajustements_progressifs(p)),
        "09_temoins": temoins(analyse.temoins(p)),
        "10_injection": injection(pd.read_csv(config.PROCESSED / "injection.csv"), lam["rouge"]),
        "11_etudes_publiees": publiees(),
        "12_echange": echange(analyse.echange(p, analyse.compositions(sr))),
        "13_discours": discours(d["ngrams"], d["viande"]),
        "14_correlations": correlations(analyse.correlations(d["ngrams"], d["viande"])),
        "15_cadrage": cadrage(analyse.cadrage(d["pubmed"])),
    }
    config.FIGURES.mkdir(parents=True, exist_ok=True)
    for nom, f in figures.items():
        f.savefig(config.FIGURES / f"{nom}.png")
        plt.close(f)
    return figures
