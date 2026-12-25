---
title: "Supplement: red meat, cardiovascular mortality and negative control deaths in NHANES"
---

All values are produced by the code in the repository; tables are generated from the result files.

# S1. Participants

**Table S1.** Participants remaining after each exclusion, by survey cycle.

| Step | 1999-00 | 2001-02 | 2003-04 | 2005-06 | 2007-08 | 2009-10 | 2011-12 | 2013-14 | 2015-16 | 2017-18 | NHANES III |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| examined or interviewed | 9,965 | 11,039 | 10,122 | 10,348 | 10,149 | 10,537 | 9,756 | 10,175 | 9,971 | 9,254 |  |
| aged 20 years or older | 4,880 | 5,411 | 5,041 | 4,979 | 5,935 | 6,218 | 5,560 | 5,769 | 5,719 | 5,569 |  |
| not pregnant | 4,597 | 5,094 | 4,808 | 4,643 | 5,878 | 6,150 | 5,503 | 5,704 | 5,649 | 5,514 |  |
| eligible for mortality follow-up | 4,184 | 4,725 | 4,511 | 4,446 | 5,642 | 5,977 | 5,250 | 5,512 | 5,388 | 5,173 |  |
| reliable first recall, 500-6000 kcal | 3,917 | 4,385 | 4,168 | 4,139 | 5,287 | 5,627 | 4,693 | 4,889 | 4,876 | 4,585 |  |
| interviewed adults (17+) |  |  |  |  |  |  |  |  |  |  | 20,050 |
| aged 20 years or older |  |  |  |  |  |  |  |  |  |  | 18,825 |
| not pregnant |  |  |  |  |  |  |  |  |  |  | 18,537 |
| eligible for mortality follow-up |  |  |  |  |  |  |  |  |  |  | 18,515 |
| meat frequency reported |  |  |  |  |  |  |  |  |  |  | 18,459 |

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
10. **Exploratory estimates differ slightly from those quoted in the protocol**, because the article uses multiple imputation, detailed smoking and an energy criterion applied to each recall. The accident hazard ratio for 2005-2014 is 1.35 here and 1.42 in the protocol.

11. **Calibration factors.** Section 6.5 of the protocol states that calibration divides β~CVD~, β~accident~ and Δ by the same factor. This is only approximate. The factors were 7.9, 10.0 and 12.3 (6.2, 7.1 and 7.6 with two recalls). The protocol file is unchanged.
12. **Signs in the decision rule.** The protocol did not say whether the signs of Δ in the replication samples were to be calibrated. We used uncalibrated estimates, since NHANES III cannot be calibrated. The calibrated sign in 1999-2004 is the same, and the verdict does not depend on this choice.
13. **Truncation in the food panel.** Intakes in Table S5 and Figure S1 were truncated at the 99th percentile. The protocol did not specify this.
14. **Post hoc analyses after internal pre-submission review:** categories and quadratic term (S10), power and heterogeneity of the replication, inverse-variance average.

# S3. Deriving meat intake for 1999-2004

**Table S2.** Intakes derived from individual foods with the 2005-2006 equivalents table, against official totals: same edition (2005-2006) and later edition (2009-2010, a test of version drift). First recall, all ages.

| Food group | r, 2005-2006 | Mean difference, % | r, 2009-2010 | Mean difference, % |
| --- | ---: | ---: | ---: | ---: |
| Unprocessed red meat | 1.000 | 0.0 | 0.994 | +2.1 |
| Processed meat | 1.000 | 0.0 | 0.992 | -1.3 |
| Poultry | 1.000 | -0.1 | 0.984 | +0.3 |
| Fish and seafood | 1.000 | -0.3 | 0.988 | +2.9 |
| Legumes | 1.000 | 0.0 | 0.990 | -0.2 |
| Nuts and seeds | 1.000 | 0.0 | 0.996 | +2.6 |
| Fruits | 1.000 | -0.1 | 0.997 | +0.6 |
| Vegetables | 1.000 | -0.1 | 0.979 | +4.3 |
| Whole grains | 1.000 | 0.0 | 0.989 | -7.3 |
| Added sugars | 1.000 | 0.0 | 0.982 | -2.5 |

Red meat met the protocol criterion (correlation of at least 0.95, mean difference of at most 5%) in both tests. Whole grains did not reach the 5% limit in the second test; they are a covariate only.

# S4. Measurement-error model

For person *i* and day *j*, reported intakes of red and processed meat are W~ij~ = T~i~ + e~ij~, with T~i~ = Zγ + u~i~. The covariance matrix of u was estimated by the weighted cross-product of residuals from two recalls of the same person, and that of e by half the weighted cross-product of their differences. Predicted usual intake is Zγ + Σ~u~(Σ~u~ + Σ~e~/n)^−1^(mean W − Zγ), with n = 1 or 2 recalls. The mean of the second recall, done by telephone, was first aligned with that of the first.

The share of variance due to usual intake, given covariates, was 0.080 for one recall and 0.148 for the mean of two recalls (red meat), and 0.118 and 0.212 (processed meat).

The two-part model combines a logistic model for eating red meat on a given day and a log-normal model for the amount, with correlated person effects integrated by Gauss-Hermite quadrature. Covariates enter through two scores estimated beforehand. Usual intake is the posterior mean of probability times amount. This is a simplification of the National Cancer Institute method, not that software. In the nonparametric version, the second recall is regressed on a piecewise-linear function of the first, with a jump at zero, and on covariates.

# S5. All sensitivity analyses

**Table S3.** Hazard ratios (95% CI) for unprocessed red meat. Per 100 g/2,000 kcal reported, unless "calibrated" (per 100 g/2,000 kcal of usual intake); NHANES III, per time per day. Intervals of calibrated rows are conditional on the calibration; bootstrap intervals are in the main text. "Complete cases" requires all covariates of the main model; missing body mass index is ignored, because it is not in that model.

| Analysis | Deaths (CVD/accident) | Cardiovascular | Accidents | Ratio |
| --- | ---: | ---: | ---: | ---: |
| Main analysis (10 imputations) | 2,266/221 | 1.11 (0.98 to 1.27) | 1.22 (0.97 to 1.53) | 0.91 (0.70 to 1.19) |
| First 2 years of follow-up excluded (delayed entry) | 1,992/191 | 1.10 (0.96 to 1.26) | 1.17 (0.92 to 1.49) | 0.94 (0.71 to 1.25) |
| Follow-up censored at 10 years | 1,609/163 | 1.10 (0.95 to 1.27) | 1.34 (1.06 to 1.68) | 0.82 (0.62 to 1.08) |
| Under 80 years at baseline | 1,461/174 | 1.11 (0.95 to 1.28) | 1.23 (0.97 to 1.54) | 0.90 (0.69 to 1.19) |
| No heart disease, stroke, diabetes or cancer at baseline | 924/142 | 1.19 (1.00 to 1.41) | 1.19 (0.89 to 1.59) | 1.00 (0.71 to 1.42) |
| Never smokers | 1,015/90 | 1.08 (0.90 to 1.29) | 1.37 (1.00 to 1.88) | 0.79 (0.53 to 1.18) |
| + body mass index and chronic disease | 2,266/221 | 1.12 (0.98 to 1.28) | 1.21 (0.96 to 1.52) | 0.92 (0.71 to 1.20) |
| Without dietary covariates | 2,266/221 | 1.10 (0.97 to 1.26) | 1.25 (0.98 to 1.58) | 0.89 (0.67 to 1.17) |
| Without processed meat in the model | 2,266/221 | 1.10 (0.97 to 1.25) | 1.18 (0.91 to 1.53) | 0.93 (0.70 to 1.25) |
| Two recalls required, two-day weights (2003-2014) | 1,249/114 | 1.17 (0.97 to 1.40) | 1.45 (0.94 to 2.25) | 0.80 (0.49 to 1.32) |
| Two recalls required, first-day weights (2003-2014) | 1,249/114 | 1.15 (0.95 to 1.40) | 1.47 (0.99 to 2.18) | 0.78 (0.50 to 1.24) |
| Calibrated, main | 2,266/221 | 2.30 (0.74 to 7.15) | 7.15 (0.68 to 75.26) | 0.32 (0.02 to 4.82) |
| Calibrated, true variance halved | 2,266/221 | 4.28 (0.49 to 37.35) | 44.79 (0.42 to 4778.93) | 0.10 (<0.01 to 19.90) |
| Calibrated jointly with the whole diet | 2,266/221 | 2.21 (0.75 to 6.52) | 5.70 (0.62 to 52.76) | 0.39 (0.03 to 4.96) |
| Calibrated, nonparametric | 2,266/221 | 1.74 (0.60 to 5.03) | 6.56 (0.40 to 108.02) | 0.27 (0.01 to 5.69) |
| Calibrated, two-part model (5 imputations) | 2,266/221 | 1.56 (0.82 to 2.95) | 6.43 (1.15 to 35.93) | 0.24 (0.04 to 1.61) |
| Complete cases | 1,915/183 | 1.09 (0.94 to 1.26) | 1.28 (1.01 to 1.62) | 0.85 (0.64 to 1.14) |
| Heart disease only instead of cardiovascular (1999-2014) | 1,862/221 | 1.13 (0.98 to 1.30) | 1.22 (0.97 to 1.53) | 0.93 (0.71 to 1.21) |
| Heart disease only, all cycles 1999-2018 | 1,938/not coded | 1.16 (1.01 to 1.33) | not coded | |
| NHANES III, follow-up censored at 15 years | 2,206/131 | 0.91 (0.75 to 1.09) | 0.77 (0.26 to 2.34) | 1.17 (0.39 to 3.47) |
| NHANES III, frequencies truncated at 99th percentile | 3,288/219 | 0.91 (0.80 to 1.02) | 0.75 (0.39 to 1.44) | 1.21 (0.62 to 2.36) |
| NHANES III, first 2 years excluded | 2,990/199 | 0.94 (0.83 to 1.07) | 0.90 (0.46 to 1.77) | 1.05 (0.52 to 2.10) |

# S6. Proportional hazards

**Table S4.** Hazard ratio of red meat (per 100 g/2,000 kcal reported) by attained age, NHANES 1999-2014.

| Cause of death | Before age 70 | From age 70 | P for interaction |
| --- | ---: | ---: | ---: |
| Cardiovascular disease | 1.21 (0.96 to 1.52) | 1.07 (0.94 to 1.22) | 0.29 |
| Accidents | 1.20 (0.92 to 1.56) | 1.27 (0.95 to 1.70) | 0.75 |
| All causes | 1.02 (0.93 to 1.12) | 1.02 (0.96 to 1.09) | 0.95 |

# S7. Other foods

**Table S5.** Hazard ratio per standard deviation of each food, NHANES 1999-2014. Intakes truncated at the 99th percentile. Descriptive, without correction for multiplicity. Each model includes red and processed meat and the other dietary covariates.

| Food, per SD | Cardiovascular | Accidents | Influenza, pneumonia | Chronic respiratory | Ratio CVD/accident |
| --- | ---: | ---: | ---: | ---: | ---: |
| Unprocessed red meat | 1.07 (0.98 to 1.16) | 1.15 (0.99 to 1.34) | 1.07 (0.77 to 1.49) | 0.99 (0.88 to 1.11) | 0.93 (0.78 to 1.11) |
| Processed meat | 1.03 (0.97 to 1.10) | 1.12 (0.90 to 1.39) | 0.87 (0.66 to 1.14) | 0.99 (0.88 to 1.10) | 0.92 (0.73 to 1.17) |
| Poultry | 0.98 (0.93 to 1.04) | 1.03 (0.82 to 1.28) | 0.71 (0.57 to 0.88) | 0.99 (0.85 to 1.15) | 0.96 (0.76 to 1.21) |
| Fish and seafood | 1.07 (0.99 to 1.15) | 0.97 (0.76 to 1.23) | 1.06 (0.87 to 1.29) | 0.99 (0.84 to 1.18) | 1.10 (0.85 to 1.43) |
| Legumes | 0.96 (0.90 to 1.03) | 0.84 (0.66 to 1.07) | 1.03 (0.81 to 1.31) | 0.88 (0.75 to 1.03) | 1.15 (0.90 to 1.46) |
| Nuts and seeds | 0.93 (0.86 to 1.00) | 0.80 (0.61 to 1.03) | 1.06 (0.87 to 1.29) | 0.98 (0.81 to 1.17) | 1.16 (0.90 to 1.51) |
| Fruits | 0.99 (0.93 to 1.07) | 1.19 (0.99 to 1.43) | 0.93 (0.74 to 1.16) | 0.98 (0.84 to 1.14) | 0.84 (0.68 to 1.02) |
| Vegetables | 0.94 (0.88 to 1.00) | 0.89 (0.76 to 1.03) | 0.87 (0.73 to 1.03) | 0.83 (0.74 to 0.94) | 1.06 (0.89 to 1.25) |
| Whole grains | 1.03 (0.96 to 1.10) | 0.92 (0.77 to 1.11) | 1.02 (0.79 to 1.32) | 1.16 (1.02 to 1.31) | 1.11 (0.93 to 1.33) |
| Added sugars | 0.99 (0.91 to 1.07) | 0.80 (0.66 to 0.97) | 0.97 (0.73 to 1.28) | 1.11 (0.95 to 1.31) | 1.23 (1.02 to 1.49) |

![**Figure S1.** Hazard ratios per standard deviation of ten foods, for cardiovascular death and accidental death (NHANES 1999-2014). Intakes truncated at the 99th percentile. Bars are 95% confidence intervals. Red meat in orange.](figures/figureS1_panel.png)

# S8. Isocaloric substitution

**Table S6.** Hazard ratio for replacing 100 kcal/day of unprocessed red meat by another food, total energy constant, NHANES 1999-2014. Energy per gram of each food group was measured on 2005-2006 foods containing only that group (red meat: 2.71 kcal/g). Reported intake, not calibrated.

| 100 kcal/day of red meat replaced by | Cardiovascular | Accidents | Ratio | All causes |
| --- | ---: | ---: | ---: | ---: |
| Processed meat | 0.98 (0.92 to 1.05) | 1.09 (0.91 to 1.29) | 0.90 (0.75 to 1.10) | 0.98 (0.94 to 1.02) |
| Poultry | 0.93 (0.88 to 0.99) | 0.95 (0.84 to 1.08) | 0.98 (0.85 to 1.13) | 0.98 (0.96 to 1.01) |
| Fish and seafood | 1.00 (0.91 to 1.09) | 0.89 (0.72 to 1.09) | 1.12 (0.89 to 1.41) | 1.00 (0.96 to 1.03) |
| Legumes | 0.93 (0.87 to 1.01) | 0.81 (0.66 to 1.01) | 1.15 (0.92 to 1.43) | 0.94 (0.90 to 0.99) |
| Nuts and seeds | 0.92 (0.83 to 1.02) | 0.86 (0.70 to 1.05) | 1.07 (0.87 to 1.32) | 0.96 (0.92 to 1.00) |

# S9. Specification curve

The curve crosses four adjustment sets (demographic and socioeconomic; plus smoking, alcohol and activity; plus the rest of the diet; plus body mass index and chronic disease), three exposure scales (density, energy residual, absolute amount), two treatments of extremes, three populations and two delays: 144 analyses. All are listed in `article/resultats/specifications.csv`. The specifications are strongly dependent, so the shares reported in the text are descriptions, not tests.

# S10. Shape of the association (post hoc)

**Table S7.** Hazard ratios (95% CI) by category of reported red meat intake, against non-consumers, NHANES 1999-2014. Thirds of consumers; same covariates as the main model. Post hoc, decided after the main results were known.

| Red meat reported | Cardiovascular | Accidents | Ratio |
| --- | ---: | ---: | ---: |
| None (reference) | 1 | 1 | 1 |
| Lower third of consumers | 0.91 (0.79 to 1.05) | 0.71 (0.39 to 1.30) | 1.28 (0.69 to 2.38) |
| Middle third of consumers | 0.98 (0.84 to 1.16) | 1.49 (0.95 to 2.36) | 0.66 (0.41 to 1.06) |
| Upper third of consumers | 1.06 (0.88 to 1.29) | 1.25 (0.73 to 2.14) | 0.85 (0.48 to 1.53) |

Many "non-consumers" are people who eat red meat but not on the recall days, so this contrast is attenuated like the linear one. A quadratic term added to the linear model gave P = 0.17 for cardiovascular and P = 0.21 for accidental death.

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
