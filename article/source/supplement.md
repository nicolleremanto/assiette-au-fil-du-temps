---
title: "Supplement: red meat, cardiovascular mortality and negative control deaths in NHANES"
---

All values are produced by the code in the repository; tables are generated from the result files.

# S1. Participants

**Table S1.** Participants remaining after each exclusion, by survey cycle.

<<tableau('tableS_flow')>>

Cause-specific analyses use 1999-2014. Cycles 2015-2018 contribute only to the analysis of heart disease alone.

# S2. Deviations from the protocol

The protocol is `docs/protocole.md` in the repository (in French). The following points differ from it or were not specified.

1. **Energy intake is missing in NHANES III.** The nutrient fields of the public examination file are blank, so the NHANES III models adjust for neither energy nor alcohol from recall. They use usual drinks from the frequency questionnaire. The protocol did not anticipate this.
2. **Pregnancy in NHANES III** could be excluded only for women who attended the examination.
3. **A 15-year follow-up limit, a truncation of frequencies at the 99th percentile, and removal of the first two years** were added as sensitivity analyses in NHANES III. They were not in the protocol.
4. **Added sugars** were included in the exposure panel, which therefore has ten foods including red meat, not nine.
5. **Number of imputations.** Main analyses use 20 imputed datasets as planned. Sensitivity analyses use 10; the two-part model uses 5, for computing time; the specification curve uses 1.
6. **Missing frequencies of other foods in NHANES III** (below 1%) were replaced by the median rather than imputed.
7. **Heart disease contrasted with accidents in 1999-2014** was added, to complete the planned analysis of heart disease alone.
8. **Results per 25 g** of usual intake are given beside the planned unit of 100 g. This is an exact rescaling, added because 100 g of *usual* intake exceeds most of the observed range. The decision rule used the planned unit.
9. **The comparison with death from respiratory disease in NHANES III** was not in the family corrected for multiplicity, which concerned the pooled sample. It is reported as a descriptive finding.
10. **Exploratory estimates differ slightly from those quoted in the protocol**, because the article uses multiple imputation, detailed smoking and an energy criterion applied to each recall. The accident hazard ratio for 2005-2014 is <<o(E,'accident')['rr'].__format__('.2f')>> here and 1.42 in the protocol.

11. **Calibration factors.** Section 6.5 of the protocol states that calibration divides β~CVD~, β~accident~ and Δ by the same factor. This is only approximate. The factors were <<f"{COMP['multipliers']['all']['cvd']:.1f}">>, <<f"{COMP['multipliers']['all']['accident']:.1f}">> and <<f"{COMP['multipliers']['all']['contrast']:.1f}">> (<<f"{COMP['multipliers']['two_recalls']['cvd']:.1f}">>, <<f"{COMP['multipliers']['two_recalls']['accident']:.1f}">> and <<f"{COMP['multipliers']['two_recalls']['contrast']:.1f}">> with two recalls). The protocol file is unchanged.
12. **Signs in the decision rule.** The protocol did not say whether the signs of Δ in the replication samples were to be calibrated. We used uncalibrated estimates, since NHANES III cannot be calibrated. The calibrated sign in 1999-2004 is the same, and the verdict does not depend on this choice.
13. **Truncation in the food panel.** Intakes in Table S5 and Figure S1 were truncated at the 99th percentile. The protocol did not specify this.
14. **Post hoc analyses after internal pre-submission review:** categories and quadratic term (S10), power and heterogeneity of the replication, inverse-variance average.

# S3. Deriving meat intake for 1999-2004

**Table S2.** Intakes derived from individual foods with the 2005-2006 equivalents table, against official totals: same edition (2005-2006) and later edition (2009-2010, a test of version drift). First recall, all ages.

<<tableau('tableS_derivation')>>

Red meat met the protocol criterion (correlation of at least 0.95, mean difference of at most 5%) in both tests. Whole grains did not reach the 5% limit in the second test; they are a covariate only.

# S4. Measurement-error model

For person *i* and day *j*, reported intakes of red and processed meat are W~ij~ = T~i~ + e~ij~, with T~i~ = Zγ + u~i~. The covariance matrix of u was estimated by the weighted cross-product of residuals from two recalls of the same person, and that of e by half the weighted cross-product of their differences. Predicted usual intake is Zγ + Σ~u~(Σ~u~ + Σ~e~/n)^−1^(mean W − Zγ), with n = 1 or 2 recalls. The mean of the second recall, done by telephone, was first aligned with that of the first.

The share of variance due to usual intake, given covariates, was <<f"{tout['reliability']['1']['rouge']:.3f}">> for one recall and <<f"{tout['reliability']['2']['rouge']:.3f}">> for the mean of two recalls (red meat), and <<f"{tout['reliability']['1']['charcuterie']:.3f}">> and <<f"{tout['reliability']['2']['charcuterie']:.3f}">> (processed meat).

The two-part model combines a logistic model for eating red meat on a given day and a log-normal model for the amount, with correlated person effects integrated by Gauss-Hermite quadrature. Covariates enter through two scores estimated beforehand. Usual intake is the posterior mean of probability times amount. This is a simplification of the National Cancer Institute method, not that software. In the nonparametric version, the second recall is regressed on a piecewise-linear function of the first, with a jump at zero, and on covariates.

# S5. All sensitivity analyses

**Table S3.** Hazard ratios (95% CI) for unprocessed red meat. Per 100 g/2,000 kcal reported, unless "calibrated" (per 100 g/2,000 kcal of usual intake); NHANES III, per time per day. Intervals of calibrated rows are conditional on the calibration; bootstrap intervals are in the main text. "Complete cases" requires all covariates of the main model; missing body mass index is ignored, because it is not in that model.

<<tableau('tableS_sensitivity')>>

# S6. Proportional hazards

**Table S4.** Hazard ratio of red meat (per 100 g/2,000 kcal reported) by attained age, NHANES 1999-2014.

<<tableau('tableS_ph')>>

# S7. Other foods

**Table S5.** Hazard ratio per standard deviation of each food, NHANES 1999-2014. Intakes truncated at the 99th percentile. Descriptive, without correction for multiplicity. Each model includes red and processed meat and the other dietary covariates.

<<tableau('tableS_panel')>>

![**Figure S1.** Hazard ratios per standard deviation of ten foods, for cardiovascular death and accidental death (NHANES 1999-2014). Intakes truncated at the 99th percentile. Bars are 95% confidence intervals. Red meat in orange.](figures/figureS1_panel.png)

# S8. Isocaloric substitution

**Table S6.** Hazard ratio for replacing 100 kcal/day of unprocessed red meat by another food, total energy constant, NHANES 1999-2014. Energy per gram of each food group was measured on 2005-2006 foods containing only that group (red meat: <<f"{KCAL['rouge']:.2f}">> kcal/g). Reported intake, not calibrated.

<<tableau('tableS_substitution')>>

# S9. Specification curve

The curve crosses four adjustment sets (demographic and socioeconomic; plus smoking, alcohol and activity; plus the rest of the diet; plus body mass index and chronic disease), three exposure scales (density, energy residual, absolute amount), two treatments of extremes, three populations and two delays: <<C['specifications']>> analyses. All are listed in `article/resultats/specifications.csv`. The specifications are strongly dependent, so the shares reported in the text are descriptions, not tests.

# S10. Shape of the association (post hoc)

**Table S7.** Hazard ratios (95% CI) by category of reported red meat intake, against non-consumers, NHANES 1999-2014. Thirds of consumers; same covariates as the main model. Post hoc, decided after the main results were known.

<<tableau('tableS_categories')>>

Many "non-consumers" are people who eat red meat but not on the recall days, so this contrast is attenuated like the linear one. A quadratic term added to the linear model gave P = <<f"{COMP['quadratic']['hr']['carre']['cvd']['p']:.2f}">> for cardiovascular and P = <<f"{COMP['quadratic']['hr']['carre']['accident']['p']:.2f}">> for accidental death.

# S11. STROBE checklist

| Item | Where |
| --- | --- |
| 1 Title and abstract | Title; structured abstract |
| 2 Background | Introduction, paragraphs 1-4 |
| 3 Objectives | Introduction, last paragraph |
| 4 Study design | Methods: Protocol and reporting; Data sources |
| 5 Setting | Methods: Data sources |
| 6 Participants | Methods: Data sources; Table S1 |
| 7 Variables | Methods: Dietary exposure; Outcomes; Covariates |
| 8 Data sources and measurement (including dietary assessment, STROBE-nut) | Methods: Dietary exposure; S3 |
| 9 Bias | Methods: Statistical analysis (contrast; measurement error); Discussion |
| 10 Study size | Methods: Decision rule; Results (detectable ratio) |
| 11 Quantitative variables | Methods: Dietary exposure; S9 |
| 12 Statistical methods (including measurement error, STROBE-nut) | Methods: Statistical analysis; S4 |
| 13 Participants, flow | Results, first paragraph; Table S1 |
| 14 Descriptive data | Table 1 |
| 15 Outcome data | Tables 1 and 2 |
| 16 Main results | Results; Table 2; Figures 1 and 2 |
| 17 Other analyses | Results; S5 to S10 |
| 18 Key results | Discussion, first paragraph |
| 19 Limitations | Discussion: Strengths and limitations |
| 20 Interpretation | Discussion |
| 21 Generalisability | Discussion: Strengths and limitations |
| 22 Funding | Declarations |
| Ethics (STROBE-nut) | Declarations |
| Data and materials (STROBE-nut) | Declarations |
