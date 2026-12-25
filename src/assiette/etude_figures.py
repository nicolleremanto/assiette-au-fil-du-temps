"""Figures et tableaux de l'article, en anglais. Tout vient de article/resultats/."""

from __future__ import annotations

import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from . import etude as E
from .viz import BLEU, ENCRE, ENCRE2, GRIS, ORANGE, VERT

FIGURES = E.ARTICLE / "figures"
TABLES = E.ARTICLE / "tables"
NOMS = {"cvd": "Cardiovascular disease", "accident": "Accidents", "flu_pneumonia": "Influenza and pneumonia",
        "respiratory": "Chronic lower respiratory", "controls": "Three control causes combined"}
ALIMENTS = {"rouge": "Unprocessed red meat", "charcuterie": "Processed meat", "volaille": "Poultry", "poisson": "Fish and seafood",
            "legumineuses": "Legumes", "noix": "Nuts and seeds", "fruits": "Fruits", "legumes": "Vegetables", "cereales": "Whole grains",
            "sucres": "Added sugars"}


def style() -> None:
    mpl.rcParams.update({
        "figure.dpi": 110, "savefig.dpi": 300, "savefig.bbox": "tight", "font.size": 10, "axes.spines.top": False, "axes.spines.right": False,
        "axes.edgecolor": "#cccccc", "axes.grid": True, "axes.axisbelow": True, "grid.color": "#ececec", "grid.linewidth": 0.8,
        "xtick.color": ENCRE2, "ytick.color": ENCRE2, "text.color": ENCRE, "axes.labelcolor": ENCRE2, "legend.frameon": False,
        "figure.facecolor": "white", "axes.titlelocation": "left", "axes.titlesize": 11})


def rr(d: dict, n: int = 2) -> str:
    return f"{d['rr']:.{n}f} ({d['bas']:.{n}f} to {d['haut']:.{n}f})"


def _log(ax, reperes) -> None:
    ax.set_xscale("log")
    ax.set_xticks(reperes, [f"{r:g}" for r in reperes])
    ax.xaxis.set_minor_locator(mpl.ticker.NullLocator())
    ax.axvline(1, color=GRIS, lw=1.5, zorder=1)
    ax.grid(axis="y", visible=False)
    ax.tick_params(axis="y", length=0)


def echantillons(p: dict, iii: dict):
    """Figure 1 : cœur, accident et leur rapport, dans chaque échantillon."""
    lignes = [("NHANES 2005-2014 (exploratory)", p["exploratory_2005_2014"]["observed"]), ("NHANES 1999-2004 (replication)", p["replication_1999_2004"]["observed"]),
              ("NHANES 1999-2014 (pooled)", p["pooled_1999_2014"]["observed"]), ("NHANES III, 1988-1994 (replication)", iii["main"])]
    fig, axes = plt.subplots(1, 2, figsize=(11, 4), layout="constrained", sharey=True, width_ratios=[1.35, 1])
    for i, (nom, d) in enumerate(lignes):
        y = len(lignes) - 1 - i + (0.35 if i < 3 else 0)
        for c, coul, dec in (("cvd", ORANGE, 0.14), ("accident", BLEU, -0.14)):
            v = d["hr"]["rouge"][c]
            axes[0].plot([v["bas"], v["haut"]], [y + dec] * 2, color=coul, lw=2.2)
            axes[0].plot(v["rr"], y + dec, "o", color=coul, ms=7, mec="white", label={"cvd": "cardiovascular death", "accident": "accidental death"}[c] if i == 0 else None)
            axes[0].text(1.02, y + dec, f"{rr(v)}  n={d['deaths'][c]}", transform=axes[0].get_yaxis_transform(), va="center", fontsize=8.5)
        v = d["contrast"]["rouge"]["cvd - accident"]
        axes[1].plot([v["bas"], v["haut"]], [y] * 2, color=VERT, lw=2.2)
        axes[1].plot(v["rr"], y, "s", color=VERT, ms=7, mec="white")
        axes[1].text(1.02, y, rr(v), transform=axes[1].get_yaxis_transform(), va="center", fontsize=8.5)
    axes[0].set_yticks([3.35, 2.35, 1.35, 0], [n for n, _ in lignes], color=ENCRE)
    _log(axes[0], [0.7, 1, 1.5, 2])
    _log(axes[1], [0.6, 0.8, 1, 1.25, 1.6])
    axes[0].set(xlabel="hazard ratio per 100 g/2000 kcal (NHANES III: per time/day)", title="Red meat and death, by cause and sample")
    axes[1].set(xlabel="ratio of hazard ratios (cardiovascular / accident)", title="No sample separates the two causes")
    fig.legend(*axes[0].get_legend_handles_labels(), loc="outside lower left", ncols=2, fontsize=9)
    return fig


def kappa(p: dict, b: dict):
    """Figure 2 : ce que devient l'estimation selon la confusion prêtée au témoin, avant et après calibration."""
    k = pd.DataFrame(p["kappa"])
    fig, axes = plt.subplots(1, 2, figsize=(11, 4), layout="constrained")
    axes[0].fill_between(k["kappa"], k["bas"], k["haut"], color=ORANGE, alpha=0.18, lw=0)
    axes[0].plot(k["kappa"], k["rr"], color=ORANGE, lw=2.2)
    axes[0].axhline(1, color=GRIS, lw=1.5)
    axes[0].set_yscale("log")
    axes[0].set_yticks([0.5, 0.7, 1, 1.4], ["0.5", "0.7", "1", "1.4"])
    axes[0].yaxis.set_minor_locator(mpl.ticker.NullLocator())
    axes[0].set(xlabel="κ: confounding of cardiovascular death relative to accidental death", ylabel="corrected hazard ratio, per 100 g reported",
                title="Half the accident signal cancels the association")
    for x, t in ((0, "no correction"), (1, "equal confounding")):
        axes[0].annotate(t, (x, float(np.interp(x, k["kappa"], k["rr"]))), xytext=(4, 10), textcoords="offset points", fontsize=9)
    noms = [("cvd", "Cardiovascular", ORANGE), ("accident", "Accidents", BLEU), ("contrast", "Ratio of the two", VERT)]
    for i, (c, nom, coul) in enumerate(noms):
        for v, dec, plein in (("observed", 0.15, True), ("calibrated", -0.15, False)):
            d, y = b[f"{v}_{c}"], 2 - i + dec
            axes[1].plot(np.exp([d["low"], d["high"]]), [y] * 2, color=coul, lw=2.2, ls="-" if plein else (0, (3, 1.2)))
            e = p["pooled_1999_2014"][v]
            point = (e["contrast"]["rouge"]["cvd - accident"] if c == "contrast" else e["hr"]["rouge"][c])["rr"]
            axes[1].plot(point, y, "o", ms=7, color=coul if plein else "white", mec="white" if plein else coul, mew=1.5)
            axes[1].text(1.02, y, f"{point:.2f} ({np.exp(d['low']):.2f} to {np.exp(d['high']):.2f})", transform=axes[1].get_yaxis_transform(),
                         va="center", fontsize=8.5)
    axes[1].set_yticks([2, 1, 0], [n for _, n, _ in noms], color=ENCRE)
    _log(axes[1], [0.01, 0.1, 1, 10, 100])
    axes[1].set(xlabel="hazard ratio per 100 g/2000 kcal (log scale)", title="Correcting intake (dashed) widens every interval")
    return fig


def specifications(s: pd.DataFrame):
    """Figure 3 : les 144 analyses défendables, rangées selon le résultat cardiovasculaire."""
    s = s.sort_values("cvd_rr").reset_index(drop=True)
    choix = [("adjustment", {"+ socioeconomic": "demographic, socioeconomic", "+ smoking, alcohol, activity": "+ smoking, alcohol, activity", "+ rest of diet": "+ rest of diet",
                             "+ BMI and chronic disease": "+ BMI, chronic disease"}),
             ("scale", {"density": "energy density", "residual": "energy residual", "absolute": "absolute grams"}),
             ("population", {"all": "all participants", "under 80": "under 80 years", "no baseline disease": "no baseline disease"}),
             ("extremes", {"truncated": "truncated at 99th percentile"}), ("delay_months", {24: "first 2 years excluded"})]
    lignes = [(c, k, n) for c, d in choix for k, n in d.items()]
    fig, axes = plt.subplots(3, 1, figsize=(10, 8.6), layout="constrained", sharex=True, height_ratios=[2, 2, 2.3])
    for ax, c, coul, nom in ((axes[0], "cvd", ORANGE, "Cardiovascular death: always above 1, seldom clearly"), (axes[1], "accident", BLEU, "Accidental death (negative control): as large, less precise")):
        ax.vlines(s.index, s[f"{c}_low"], s[f"{c}_high"], color=coul, alpha=0.28, lw=1.6)
        ax.plot(s.index, s[f"{c}_rr"], "o", ms=3.2, color=coul)
        ax.axhline(1, color=ENCRE2, lw=1)
        ax.set_yscale("log")
        ax.set_yticks([0.5, 0.7, 1, 1.5, 2, 3], ["0.5", "0.7", "1", "1.5", "2", "3"])
        ax.yaxis.set_minor_locator(mpl.ticker.NullLocator())
        ax.set(title=nom, ylabel="hazard ratio per 100 g/day", ylim=(0.55, 3.2))
        ax.grid(axis="x", visible=False)
    for i, (c, k, _) in enumerate(lignes):
        ok = s.index[s[c] == k]
        axes[2].plot(ok, [len(lignes) - i] * len(ok), "|", color=ENCRE, ms=7, mew=1)
    axes[2].set_yticks(range(len(lignes), 0, -1), [n for *_, n in lignes], fontsize=8.5, color=ENCRE)
    axes[2].tick_params(axis="y", length=0)
    axes[2].grid(visible=False)
    axes[2].set_xlabel("144 specifications, ordered by the cardiovascular estimate")
    return fig


def panneau(p: dict):
    """Figure 4 : dix aliments, cœur contre accidents."""
    fig, ax = plt.subplots(figsize=(7.2, 6), layout="constrained")
    ax.axhline(1, color=GRIS, lw=1.2)
    ax.axvline(1, color=GRIS, lw=1.2)
    decal = {"legumes": (6, -13), "noix": (-6, -14), "legumineuses": (6, 6), "poisson": (-88, 6)}
    for e, d in p.items():
        x, y = d["hr"]["exposition"]["accident"], d["hr"]["exposition"]["cvd"]
        c = ORANGE if e == "rouge" else BLEU
        ax.plot([x["bas"], x["haut"]], [y["rr"]] * 2, color=c, alpha=0.3, lw=1.5)
        ax.plot([x["rr"]] * 2, [y["bas"], y["haut"]], color=c, alpha=0.3, lw=1.5)
        ax.plot(x["rr"], y["rr"], "o", color=c, ms=7, mec="white")
        ax.annotate(ALIMENTS[e], (x["rr"], y["rr"]), xytext=decal.get(e, (6, 5)), textcoords="offset points", fontsize=9)
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_title("Most intervals include no association, for either cause")
    for a, g in ((ax.xaxis, [0.6, 0.7, 0.8, 0.9, 1, 1.1, 1.25, 1.4]), (ax.yaxis, [0.85, 0.9, 0.95, 1, 1.05, 1.1, 1.15])):
        a.set_minor_locator(mpl.ticker.NullLocator())
        a.set_ticks(g, [f"{v:g}" for v in g])
    ax.set(xlabel="hazard ratio for accidental death, per SD of intake", ylabel="hazard ratio for cardiovascular death, per SD of intake")
    return fig


def tables(p: dict, iii: dict, s: dict, d: dict, comp: dict) -> None:
    """Tableaux en Markdown, insérés tels quels dans le manuscrit et le supplément."""
    TABLES.mkdir(parents=True, exist_ok=True)
    g = ["none", "lower", "middle", "upper"]
    noms = {"red_meat_g": ("Unprocessed red meat, g/2000 kcal", 0), "age": ("Age, years", 1), "women_pct": ("Women, %", 0), "college_pct": ("College graduate, %", 0),
            "income_ratio": ("Income-to-poverty ratio", 1), "current_smoker_pct": ("Current smoker, %", 0), "pack_years": ("Pack-years", 1), "drinks_per_day": ("Alcoholic drinks/day", 2),
            "active_pct": ("Leisure-time activity, %", 0), "bmi": ("Body mass index, kg/m²", 1), "kcal": ("Energy, kcal/day", 0), "processed_meat_g": ("Processed meat, g/2000 kcal", 0),
            "fruit_cups": ("Fruit, cup-eq/2000 kcal", 2), "vegetable_cups": ("Vegetables, cup-eq/2000 kcal", 2), "whole_grain_oz": ("Whole grains, oz-eq/2000 kcal", 2),
            "added_sugar_tsp": ("Added sugars, tsp-eq/2000 kcal", 1), "heart_disease_pct": ("Heart disease or stroke, %", 0), "diabetes_pct": ("Diabetes, %", 0)}
    l = ["| | None | Lower third | Middle third | Upper third |", "| --- | ---: | ---: | ---: | ---: |", "| Participants, n | " + " | ".join(f"{d['n'][k]:,}" for k in g) + " |"]
    l += [f"| {n} | " + " | ".join(f"{d['means'][c][k]:,.{r}f}" for k in g) + " |" for c, (n, r) in noms.items()]
    l += [f"| Deaths: {NOMS[c].lower()}, n | " + " | ".join(f"{d['deaths'][c][k]:,}" for k in g) + " |" for c in ("cvd", "accident", "flu_pneumonia", "respiratory")]
    (TABLES / "table1.md").write_text("\n".join(l) + "\n", encoding="utf-8")
    ech = [("Exploratory, 2005-2014", p["exploratory_2005_2014"]["observed"]), ("Replication, 1999-2004", p["replication_1999_2004"]["observed"]), ("Pooled, 1999-2014", p["pooled_1999_2014"]["observed"]),
           ("NHANES III*", iii["main"])]
    l = ["| Cause of death | " + " | ".join(n for n, _ in ech) + " |", "| --- | " + " | ".join("---:" for _ in ech) + " |"]
    l += [f"| {n} | " + " | ".join(f"{rr(e['hr']['rouge'][c])}; {e['deaths'][c]:,}" for _, e in ech) + " |" for c, n in [*NOMS.items(), ("all_cause", "All causes")]]
    l += [f"| Ratio: cardiovascular / {NOMS[c].lower()} | " + " | ".join(rr(e["contrast"]["rouge"][f"cvd - {c}"]) for _, e in ech) + " |" for c in list(NOMS)[1:]]
    (TABLES / "table2.md").write_text("\n".join(l) + "\n", encoding="utf-8")
    noms = {"main": "Main analysis (10 imputations)", "no_first_2_years": "First 2 years of follow-up excluded (delayed entry)", "first_10_years": "Follow-up censored at 10 years", "under_80": "Under 80 years at baseline",
            "no_disease_at_baseline": "No heart disease, stroke, diabetes or cancer at baseline", "never_smokers": "Never smokers", "bmi_and_disease_added": "+ body mass index and chronic disease",
            "no_dietary_covariates": "Without dietary covariates", "no_processed_meat": "Without processed meat in the model", "two_recalls_day2_weights": "Two recalls required, two-day weights (2003-2014)",
            "two_recalls_day1_weights": "Two recalls required, first-day weights (2003-2014)", "calibrated_main": "Calibrated, main", "calibrated_half_reliability": "Calibrated, true variance halved",
            "calibrated_whole_diet": "Calibrated jointly with the whole diet", "calibrated_nonparametric": "Calibrated, nonparametric", "calibrated_two_part": "Calibrated, two-part model (5 imputations)"}
    l = ["| Analysis | Deaths (CVD/accident) | Cardiovascular | Accidents | Ratio |", "| --- | ---: | ---: | ---: | ---: |"]
    for k, n in noms.items():
        v = s["variants"][k]
        l.append(f"| {n} | {v['deaths']['cvd']:,}/{v['deaths']['accident']} | {rr(v['hr']['rouge']['cvd'])} | {rr(v['hr']['rouge']['accident'])} | {rr(v['contrast']['rouge']['cvd - accident'])} |")
    v = s["complete_cases"]
    l.append(f"| Complete cases | {v['deaths']['cvd']:,}/{v['deaths']['accident']} | {rr(v['hr']['rouge']['cvd'])} | {rr(v['hr']['rouge']['accident'])} | {rr(v['contrast']['rouge']['cvd - accident'])} |")
    v = s["variants"]["heart_vs_accident_1999_2014"]
    l.append(f"| Heart disease only instead of cardiovascular (1999-2014) | {v['deaths']['heart']:,}/{v['deaths']['accident']} | {rr(v['hr']['rouge']['heart'])} | {rr(v['hr']['rouge']['accident'])} | {rr(v['contrast']['rouge']['heart - accident'])} |")
    v = s["variants"]["heart_only_1999_2018"]
    l.append(f"| Heart disease only, all cycles 1999-2018 | {v['deaths']['heart']:,}/not coded | {rr(v['hr']['rouge']['heart'])} | not coded | |")
    for k, n in (("first_15_years", "NHANES III, follow-up censored at 15 years"), ("truncated_p99", "NHANES III, frequencies truncated at 99th percentile"), ("no_first_2_years", "NHANES III, first 2 years excluded")):
        v = iii[k]
        l.append(f"| {n} | {v['deaths']['cvd']:,}/{v['deaths']['accident']} | {rr(v['hr']['rouge']['cvd'])} | {rr(v['hr']['rouge']['accident'])} | {rr(v['contrast']['rouge']['cvd - accident'])} |")
    (TABLES / "tableS_sensitivity.md").write_text("\n".join(l) + "\n", encoding="utf-8")
    l = ["| Food, per SD | Cardiovascular | Accidents | Influenza, pneumonia | Chronic respiratory | Ratio CVD/accident |", "| --- | ---: | ---: | ---: | ---: | ---: |"]
    l += [f"| {ALIMENTS[e]} | " + " | ".join(rr(v["hr"]["exposition"][c]) for c in ("cvd", "accident", "flu_pneumonia", "respiratory")) + f" | {rr(v['contrast']['exposition']['cvd - accident'])} |" for e, v in s["panel"].items()]
    (TABLES / "tableS_panel.md").write_text("\n".join(l) + "\n", encoding="utf-8")
    l = ["| 100 kcal/day of red meat replaced by | Cardiovascular | Accidents | Ratio | All causes |", "| --- | ---: | ---: | ---: | ---: |"]
    l += [f"| {ALIMENTS[k]} | {rr(v['cvd'])} | {rr(v['accident'])} | {rr(v['contrast'])} | {rr(v['all_cause'])} |" for k, v in s["substitution"].items()]
    (TABLES / "tableS_substitution.md").write_text("\n".join(l) + "\n", encoding="utf-8")
    l = ["| Cause of death | Before age 70 | From age 70 | P for interaction |", "| --- | ---: | ---: | ---: |"]
    l += [f"| {n} | {rr(v['before_70'])} | {rr(v['after_70'])} | {v['interaction']['p']:.2f} |" for n, v in (("Cardiovascular disease", s["proportional_hazards"]["cvd"]), ("Accidents", s["proportional_hazards"]["accident"]), ("All causes", s["proportional_hazards"]["all_cause"]))]
    (TABLES / "tableS_ph.md").write_text("\n".join(l) + "\n", encoding="utf-8")
    c, noms = comp["categories"], (("lower", "Lower third"), ("middle", "Middle third"), ("upper", "Upper third"))
    l = ["| Red meat reported | Cardiovascular | Accidents | Ratio |", "| --- | ---: | ---: | ---: |", "| None (reference) | 1 | 1 | 1 |"]
    l += [f"| {n} of consumers | {rr(c['hr'][k]['cvd'])} | {rr(c['hr'][k]['accident'])} | {rr(c['contrast'][k]['cvd - accident'])} |" for k, n in noms]
    (TABLES / "tableS_categories.md").write_text("\n".join(l) + "\n", encoding="utf-8")
    from . import etude_donnees as D
    v = pd.read_csv(D.VALIDATION)
    l = ["| Food group | r, 2005-2006 | Mean difference, % | r, 2009-2010 | Mean difference, % |", "| --- | ---: | ---: | ---: | ---: |"]
    for k, n in ALIMENTS.items():
        a, b = (v[(v["aliment"] == k) & (v["cycle"] == y)].iloc[0] for y in (2005, 2009))
        l.append(f"| {n} | {a['correlation']:.3f} | {a['ecart_moyen_pct']:+.1f} | {b['correlation']:.3f} | {b['ecart_moyen_pct']:+.1f} |")
    (TABLES / "tableS_derivation.md").write_text(_zero("\n".join(l) + "\n"), encoding="utf-8")
    f = pd.read_csv(D.config.PROCESSED / "etude_flux.csv")
    c = [x for x in f if x != "step"]
    l = ["| Step | " + " | ".join(f"{x}-{(int(x) + 1) % 100:02d}" if x.isdigit() else x for x in c) + " |", "| --- | " + " | ".join("---:" for _ in c) + " |"]
    l += [f"| {r['step']} | " + " | ".join("" if pd.isna(r[x]) else f"{int(r[x]):,}" for x in c) + " |" for _, r in f.iterrows()]
    (TABLES / "tableS_flow.md").write_text("\n".join(l) + "\n", encoding="utf-8")


def _zero(texte: str) -> str:
    return texte.replace("| -0.0 |", "| 0.0 |").replace("| +0.0 |", "| 0.0 |").replace("| -0.0 |", "| 0.0 |").replace("| +0.0 |", "| 0.0 |").replace("(0.00 to", "(<0.01 to")


def tout() -> None:
    style()
    p, iii, b, s = (E.lire(n) for n in ("principal", "nhanes3", "bootstrap", "sensibilite"))
    FIGURES.mkdir(parents=True, exist_ok=True)
    for nom, f in {"figure1_samples": echantillons(p, iii), "figure2_correction": kappa(p, b),
                   "figure3_specifications": specifications(pd.read_csv(E.SORTIES / "specifications.csv")), "figureS1_panel": panneau(s["panel"])}.items():
        f.savefig(FIGURES / f"{nom}.png")
        plt.close(f)
    tables(p, iii, s, E.lire("description"), E.lire("complements"))


if __name__ == "__main__":
    tout()
