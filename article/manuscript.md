---
title: "Unprocessed red meat, cardiovascular mortality and negative control deaths in NHANES: a protocol-based analysis with correction for measurement error"
author: "[Author names]"
---

**Affiliations:** [to be completed]

**Corresponding author:** [to be completed]

## Abstract

**Background.** Red meat is weakly associated with cardiovascular mortality in cohort studies. Residual confounding could explain an association of this size. If so, red meat should also predict causes of death that it does not plausibly affect.

**Objective.** To test whether the association of unprocessed red meat with cardiovascular death can be distinguished from its association with negative control deaths in the US National Health and Nutrition Examination Survey (NHANES), accounting for dietary measurement error.

**Methods.** We wrote a protocol before analysing two replication samples (NHANES 1999-2004 and NHANES III), after exploratory analysis of NHANES 2005-2014. The main estimate pooled adults examined in 1999-2014, followed to 2019. Weighted Cox models with multiple imputation estimated hazard ratios (HR) for cardiovascular and accidental death. We estimated their ratio with a design-based covariance. Regression calibration on repeated 24-hour recalls corrected for within-person error, with bootstrap intervals. The decision rule was fixed in advance.

**Results.** Among 37,105 adults there were 2,266 cardiovascular and 221 accidental deaths. Per 100 g/2,000 kcal of reported red meat, the HR was 1.11 (95% CI 0.98 to 1.27) for cardiovascular death and 1.22 (95% CI 0.97 to 1.53) for accidental death; their ratio was 0.91 (95% CI 0.70 to 1.19). Given covariates, usual intake explained only 8% (one recall) to 15% (two recalls) of the variance in reported intake. After calibration the ratio was 0.32 (95% CI 0.02 to 6.67), "uninformative" under the protocol. The replication samples gave ratios of 0.94 and 1.05, a difference well within chance. The accident association seen in 2005-2014 (HR 1.35) was not confirmed (combined P = 0.82), but the test had only 47% power and an association of the original size cannot be excluded.

**Conclusions.** NHANES can neither distinguish the red meat-cardiovascular association from that with accidental death nor show that they are equivalent. With one or two days of recall and about 200 control deaths, neither a positive nor a null association in this survey is, on its own, sufficient evidence about the cardiovascular effect of red meat.

**Keywords:** red meat; cardiovascular mortality; negative control outcome; measurement error; NHANES; residual confounding

## Introduction

Whether unprocessed red meat raises cardiovascular mortality remains contested. Pooled cohort studies report small positive associations: 9% higher risk of ischaemic heart disease per 50 g/day in one meta-analysis [@papier2023], 10% higher all-cause mortality in a dose-response meta-analysis [@schwingshackl2017], and 18% higher cardiovascular mortality per daily serving in two US professional cohorts [@pan2012]. Similar findings come from other US and European cohorts [@sinha2009; @rohrmann2013; @alshaar2020; @zhong2020]. Yet systematic reviews have rated the evidence as low-certainty [@zeraatkar2019] or weak [@lescinsky2022], largely because people who eat more red meat also differ in smoking, education, activity and the rest of their diet. An association with a hazard ratio near 1.1 is within the range that modest unmeasured confounding could produce.

A negative control outcome offers a direct check. It is an outcome that shares the confounders of the main association but that the exposure should not cause; if the exposure nevertheless predicts it, confounding or another bias is present [@lipsitch2010; @shi2020]. Accidental death has been used in this way with differing conclusions. For physical activity, its association was weaker than that of cardiovascular death and its interval included 1 (HR 0.86; 95% CI 0.69 to 1.07), and the authors judged the cardiovascular association likely causal, though smaller than usually reported [@hamer2019]. For television viewing, adjusted estimates for heart disease (1.09) and accidents (1.06; 0.98 to 1.15) were close, and the authors favoured confounding [@hamer2020]. Consumption of ultra-processed food was positively associated with accidental death [@morales2024]. For red meat the evidence is suggestive but unexploited. In the NIH-AARP cohort, men in the highest fifth of red meat intake had a hazard ratio for death from injuries and sudden deaths of 1.26 (95% CI 1.04 to 1.54), almost identical to their hazard ratio for cardiovascular death (1.27; 1.20 to 1.35), whereas women showed no such association with injuries (0.94; 0.68 to 1.31) [@sinha2009]. The two associations were not formally compared.

Two obstacles complicate the comparison. First, comparing two associations "by eye", or concluding from one being significant and the other not, is not a test; the contrast needs its own confidence interval, which must account for both estimates coming from the same people. Second, diet is measured with large error. A day or two of recall says little about habitual intake, so associations are attenuated [@freedman2011; @keogh2020]. An apparently null association with either outcome may then simply reflect a noisy exposure.

The US National Health and Nutrition Examination Survey (NHANES) linked to death records is widely used for such questions, and its accessibility has led to many formulaic papers that select cycles and outcomes without justification [@suchak2025; @byrne2025]. A specification-curve analysis of NHANES 2007-2014 has shown that the sign of the association between red meat and all-cause mortality depends on analytic choices [@wang2024]. In our own exploratory analysis of NHANES 2005-2014, red meat was associated with accidental death more strongly than with cardiovascular death. Because the question was formulated after seeing that result, those data could not test it.

We therefore wrote a protocol, and only then analysed NHANES 1999-2004 and NHANES III. We asked a single question: in NHANES, can the association between unprocessed red meat and cardiovascular mortality be distinguished from its association with causes of death that red meat should not affect, once measurement error is taken into account?

## Methods

### Protocol and reporting

The protocol, including the hypotheses, models, decision rule and sensitivity analyses, was committed to a public version-control repository before any association was computed in the replication data. It states what had already been examined: all associations in NHANES 2005-2018 and, for the replication samples, the number of deaths by cause, the names of variables, and the share of food codes found in the equivalents table. No association, and no exposure by cause of death, had been computed in the replication samples. It was not deposited in a study registry. Deviations are listed in the Supplement (section S2). Reporting follows STROBE [@vonelm2007] and its nutritional extension [@lachat2016].

### Data sources and participants

NHANES is a series of nationally representative, stratified, multistage samples of the civilian non-institutionalised US population. We used public files with mortality follow-up to 31 December 2019, linked by the National Center for Health Statistics (NCHS) to the National Death Index [@nchs2019]. The public version is perturbed by NCHS to protect confidentiality. Three samples had distinct roles:

- **NHANES 2005-2014** (exploratory; associations already seen);
- **NHANES 1999-2004** (replication 1; associations not seen before the protocol);
- **NHANES III, 1988-1994** (replication 2; different dietary instrument, analysed separately).

The prespecified main estimate pooled NHANES 1999-2014. We included adults aged 20 years or older, not reported as pregnant, with a reliable first 24-hour recall of 500 to 6,000 kcal and eligible mortality follow-up. In NHANES III we required answers to the meat frequency questions instead of a recall. A flow table is given in the Supplement (Table S1).

**Cycles 2015-2018 were excluded from all cause-specific analyses, except heart disease alone.** In the public linked files for these cycles, only heart disease, cancer and a residual category are coded, a restriction stated in the file documentation [@nchs2019] and confirmed in the data. Deaths from accidents, stroke, influenza or respiratory disease are placed in the residual category. Treating the detailed categories as if they were available silently sets their number of deaths to zero while adding person-time. An earlier public version of our own report made this mistake; it was corrected, with an erratum, before the protocol was written.

### Dietary exposure

Unprocessed red meat (beef, veal, pork, lamb and game, excluding organ and cured meat) was expressed in grams per 2,000 kcal, averaged over the available recalls, and analysed per 100 g. For 2005-2014 we used the Food Patterns Equivalents Database (FPED) totals of the US Department of Agriculture [@bowman2014]. No FPED file covers 1999-2004. We therefore multiplied the grams of each food reported by its 2005-2006 FPED equivalents; a food missing from that table received the mean of foods sharing the longest leading part of its hierarchical code. The protocol required a correlation of at least 0.95 and a mean difference of at most 5% against official totals before this derivation could be used. Applied to 2005-2006 foods, it reproduced official red meat totals (r = 1.000); applied to 2009-2010 foods, to test sensitivity to the version of the database, it gave r = 0.994 and a mean difference of +2.1% (Table S2).

One recall is available for 1999-2002 and up to two from 2003. In NHANES III we used the food-frequency questionnaire: times per day for beef and for pork and ham, summed (so some cured ham is included). Processed meat was a secondary exposure.

### Outcomes

The main outcome was cardiovascular death (heart disease or cerebrovascular disease). The main negative control was accidental death (unintentional injuries). Two secondary controls were death from influenza and pneumonia, and death from chronic lower respiratory disease, which is dominated by smoking and therefore probes residual confounding by tobacco. We also analysed the three together. None is a perfect control: accidents depend on alcohol, occupation, rural residence and frailty, and an effect of diet on respiratory infection cannot be excluded. The design requires only that any causal effect of red meat on the control be much weaker than its effect on cardiovascular death. We did not use cancer, diabetes, kidney disease or dementia as controls, because absence of an effect is not defensible.

### Covariates and missing data

Models adjusted for sex, survey cycle, energy intake, ethnic origin, education, income-to-poverty ratio, smoking status, pack-years (linear and quadratic), years since quitting, alcohol intake on the recalls, usual drinks per day, leisure-time activity (with a separate term after the 2007 change of questionnaire), and intakes of fruit, vegetables, whole grains, added sugars and nuts. Body mass index and chronic disease may lie on the causal pathway and were added only in sensitivity analysis. Energy intake and alcohol from recall are not available in the public NHANES III files we used, so models there omit them.

Missing covariates were imputed 20 times by chained equations with predictive mean matching, including the event indicators and the Nelson-Aalen cumulative hazard among the predictors [@white2009; @white2011]. Estimates were combined with Rubin's rules [@rubin1987], with small-sample degrees of freedom [@barnard1999].

### Statistical analysis

*Main model.* We fitted weighted Cox models with age as the time scale and entry at the age of examination [@korn1997], one per cause of death, censoring other deaths. Each used the same people and the same covariates. Weights were the first-day dietary weights, rescaled for combined cycles; NHANES III used its interview weights. Variances were design-based (Taylor linearisation over strata and primary sampling units), with t distributions on the design degrees of freedom.

*Contrast.* The target was Δ = β~CVD~ − β~accident~, the difference between the log hazard ratios of red meat for the two causes; exp(Δ) is a ratio of hazard ratios. We obtained the covariance of the two coefficients from the person-level influence functions of both models, summed within sampling units, so that independence is not assumed. If red meat affected only the heart and residual confounding acted equally on both causes, Δ would estimate the causal log hazard ratio, in the spirit of outcome-calibration methods [@tchetgen2014]. Because confounding need not be equal, we also report β~CVD~ − κβ~accident~ for κ between 0 (no correction) and 2.

*Measurement error.* We used regression calibration with replicate recalls [@rosner1990; @keogh2020]. The covariance between two recalls of the same person, given covariates, estimates the variance of usual intake; the remainder is day-to-day error. Red and processed meat were calibrated jointly, and each participant's usual intake was predicted given their one or two recalls and covariates. Participants with one recall borrow the variance components of those with two. Uncertainty was propagated by a Rao-Wu bootstrap of primary sampling units [@rao1988] (500 draws) that repeated the calibration and both models, with a different imputed dataset in turn. Calibration assumes that errors are independent between days, of true intake and of the outcome. Biomarker studies show that recalls violate this assumption for protein and energy [@kipnis2003; @freedman2014], so the correction may be too small.

A property of the design matters here. The same exposure enters both models, so calibration acts on both associations in the same direction. If everyone had the same number of recalls, only one food were calibrated and usual intake were predicted from recalls alone, it would multiply β~CVD~, β~accident~ and Δ by one common factor, and the test of Δ = 0 would not change. Here the number of recalls varies, two foods are calibrated jointly and the replication cycles contain most single recalls, so the factors differ, and we report them. Calibration therefore changes mainly the size and width of the contrast. Tests of single associations are likewise only approximately preserved [@freedman2011].

*Decision rule.* The protocol defined three outcomes for calibrated Δ in NHANES 1999-2014. The associations are **distinguishable** if the bootstrap 95% interval excludes 0 and Δ has the same sign in both replication samples (signs taken from uncalibrated estimates, because intake cannot be calibrated in NHANES III); **equivalent** if the interval of exp(Δ) lies within 0.80 to 1.25; and **uninformative** otherwise. The protocol predicted that the third was most likely, given about 200 accidental deaths. A second hypothesis, that the association between red meat and accidental death seen in 2005-2014 would replicate, was tested by combining the two replication samples with Stouffer's method [@stouffer1949; @whitlock2005], weighted by the square root of the number of accidental deaths.

*Secondary and sensitivity analyses.* Four secondary contrasts formed one family with Holm correction [@holm1979]. Sensitivity analyses covered follow-up (first two years removed by delayed entry; ten-year limit), population (under 80 years; no baseline disease; never smokers; two recalls with two-day weights; complete cases), adjustment, and measurement-error model (true variance halved; joint calibration of the whole diet; nonparametric calibration; a two-part model for episodically consumed foods of the type developed at the National Cancer Institute [@tooze2006; @kipnis2009]). We examined proportionality of hazards by separate effects before and after age 70. We modelled the replacement of 100 kcal/day of red meat by other protein foods at constant total energy [@ibsen2021; @willett1997]. We applied a specification curve [@simonsohn2020] of 144 prespecified, defensible analyses identically to cardiovascular and accidental deaths. We report E-values [@vanderweele2017].

*Post hoc analyses.* After the results were known, and following an internal pre-submission review carried out with an AI assistant, we examined the shape of the association (non-consumers and thirds of consumers; a quadratic term), the power of the replication test, the agreement between exploratory and replication estimates, and the calibration factors with and without participants with one recall.

Analyses used Python with purpose-written Cox and calibration code, tested on simulated data with known effects and known nulls.
## Results

### Participants

The pooled sample included 37,105 adults (median follow-up 10.8 years) and 7,172 deaths, of which 2,266 were cardiovascular, 221 accidental, 415 from chronic lower respiratory disease and 156 from influenza or pneumonia. NHANES III contributed 18,459 adults followed for a median of 26.0 years, with 3,288 cardiovascular and 219 accidental deaths. In 1999-2014, 34% of participants reported no unprocessed red meat on their recall days, and 32% had only one usable recall.

Participants in the upper third of reported red meat differed from the others in the ways expected (Table 1). For example, 43% were women, against 57% of those reporting none, 23% against 30% were college graduates, and 26% against 20% smoked.

**Table 1.** Weighted characteristics by reported unprocessed red meat intake, NHANES 1999-2014. Consumers are divided into thirds. Death counts are unweighted.

| | None | Lower third | Middle third | Upper third |
| --- | ---: | ---: | ---: | ---: |
| Participants, n | 12,710 | 8,132 | 8,131 | 8,132 |
| Unprocessed red meat, g/2000 kcal | 0 | 19 | 57 | 133 |
| Age, years | 47.9 | 45.9 | 47.6 | 46.8 |
| Women, % | 57 | 52 | 50 | 43 |
| College graduate, % | 30 | 27 | 24 | 23 |
| Income-to-poverty ratio | 3.0 | 3.1 | 3.0 | 2.9 |
| Current smoker, % | 20 | 23 | 23 | 26 |
| Pack-years | 8.2 | 8.0 | 9.3 | 10.2 |
| Alcoholic drinks/day | 0.43 | 0.54 | 0.50 | 0.58 |
| Leisure-time activity, % | 61 | 61 | 56 | 56 |
| Body mass index, kg/m² | 28.2 | 28.4 | 28.7 | 29.0 |
| Energy, kcal/day | 1,941 | 2,296 | 2,221 | 2,107 |
| Processed meat, g/2000 kcal | 33 | 30 | 25 | 22 |
| Fruit, cup-eq/2000 kcal | 1.30 | 0.97 | 0.95 | 0.84 |
| Vegetables, cup-eq/2000 kcal | 1.72 | 1.49 | 1.58 | 1.75 |
| Whole grains, oz-eq/2000 kcal | 1.08 | 0.75 | 0.76 | 0.60 |
| Added sugars, tsp-eq/2000 kcal | 16.6 | 17.7 | 17.2 | 15.8 |
| Heart disease or stroke, % | 8 | 7 | 8 | 9 |
| Diabetes, % | 8 | 7 | 9 | 9 |
| Deaths: cardiovascular disease, n | 888 | 372 | 463 | 543 |
| Deaths: accidents, n | 79 | 30 | 58 | 54 |
| Deaths: influenza and pneumonia, n | 61 | 27 | 31 | 37 |
| Deaths: chronic lower respiratory, n | 161 | 82 | 87 | 85 |

### Main contrast

In every sample, current smoking was associated with all-cause mortality (pooled HR 1.88; 95% CI 1.66 to 2.14), so none was discarded under the positive control rule.

In the pooled sample, 100 g/2,000 kcal more reported red meat was associated with an HR of 1.11 (95% CI 0.98 to 1.27) for cardiovascular death and 1.22 (95% CI 0.97 to 1.53) for accidental death (Table 2, Figure 1). The ratio of the two was 0.91 (95% CI 0.70 to 1.19). The point estimate for the outcome red meat should not affect was therefore the larger of the two, but the interval is compatible with either being larger. The corresponding HR for all-cause mortality was 1.02 (95% CI 0.97 to 1.08).

**Table 2.** Hazard ratios (95% CI) for unprocessed red meat and number of deaths, and ratios of hazard ratios. Per 100 g/2,000 kcal reported. *NHANES III: per one time per day, a different scale; compare directions, not sizes.

| Cause of death | Exploratory, 2005-2014 | Replication, 1999-2004 | Pooled, 1999-2014 | NHANES III* |
| --- | ---: | ---: | ---: | ---: |
| Cardiovascular disease | 1.14 (0.93 to 1.40); 1,048 | 1.08 (0.91 to 1.29); 1,218 | 1.11 (0.98 to 1.27); 2,266 | 0.93 (0.82 to 1.05); 3,288 |
| Accidents | 1.35 (1.02 to 1.78); 103 | 1.16 (0.85 to 1.58); 118 | 1.22 (0.97 to 1.53); 221 | 0.88 (0.46 to 1.68); 219 |
| Influenza and pneumonia | 0.74 (0.36 to 1.52); 67 | 1.32 (0.72 to 2.41); 89 | 1.14 (0.66 to 1.96); 156 | 0.99 (0.63 to 1.57); 253 |
| Chronic lower respiratory | 1.11 (0.83 to 1.48); 204 | 0.90 (0.70 to 1.14); 211 | 0.98 (0.81 to 1.18); 415 | 1.43 (1.05 to 1.96); 382 |
| Three control causes combined | 1.11 (0.91 to 1.36); 374 | 1.05 (0.87 to 1.28); 418 | 1.07 (0.93 to 1.23); 792 | 1.19 (0.89 to 1.60); 854 |
| All causes | 0.98 (0.90 to 1.07); 3,414 | 1.05 (0.98 to 1.12); 3,758 | 1.02 (0.97 to 1.08); 7,172 | 1.01 (0.91 to 1.12); 8,523 |
| Ratio: cardiovascular / accidents | 0.85 (0.59 to 1.21) | 0.94 (0.66 to 1.32) | 0.91 (0.70 to 1.19) | 1.05 (0.54 to 2.04) |
| Ratio: cardiovascular / influenza and pneumonia | 1.54 (0.73 to 3.24) | 0.82 (0.44 to 1.54) | 0.98 (0.56 to 1.71) | 0.93 (0.60 to 1.46) |
| Ratio: cardiovascular / chronic lower respiratory | 1.03 (0.72 to 1.47) | 1.21 (0.88 to 1.67) | 1.14 (0.89 to 1.45) | 0.65 (0.45 to 0.92) |
| Ratio: cardiovascular / three control causes combined | 1.03 (0.76 to 1.39) | 1.03 (0.78 to 1.35) | 1.04 (0.85 to 1.27) | 0.78 (0.56 to 1.07) |

![**Figure 1.** Unprocessed red meat and death from cardiovascular disease (orange) and accidents (blue), and the ratio of the two hazard ratios (green), by sample. Bars are 95% confidence intervals; n is the number of deaths.](figures/figure1_samples.png)

### Measurement error

Given covariates, usual intake accounted for 8% of the variance of red meat reported on one day, and 15% of the mean of two days. A true hazard ratio of 1.25 per 100 g would thus appear as about 1.03 with two recalls.

After calibration, the HR per 100 g/2,000 kcal of usual intake was 2.31 (bootstrap 95% CI 0.66 to 7.26) for cardiovascular death and 7.20 (0.50 to 83.41) for accidental death, with a ratio of 0.32 (0.02 to 6.67; Figure 2). A difference of 100 g in *usual* intake is large. Calibration multiplied the log hazard ratio by 7.9 for cardiovascular death and 10.0 for accidental death, and Δ by 12.3. In participants with two recalls the factors were closer (6.2, 7.1 and 7.6). Rescaled to 25 g, the ratio was 0.75 (0.37 to 1.61).

The interval does not exclude 1, and it extends far beyond 0.80 to 1.25. **Under the protocol, the result is uninformative**: the two associations are neither distinguishable nor equivalent. The smallest ratio of hazard ratios that the design could detect with 80% power was 1.46 per 100 g *reported*, in either direction.

Subtracting the control association in full (κ = 1) changed the direction of the cardiovascular estimate, from 1.11 to 0.91 per 100 g reported. If confounding of cardiovascular death were half as strong as that of accidental death, the corrected estimate would be 1.01 (0.85 to 1.20). The E-value of the uncorrected cardiovascular estimate was 1.46, and 1 for its lower confidence limit, which already includes no association.

![**Figure 2.** Left: cardiovascular hazard ratio after subtracting κ times the log hazard ratio of accidental death (shaded: 95% confidence interval). Right: hazard ratios per 100 g/2,000 kcal of reported intake (solid) and of calibrated usual intake (dashed), with bootstrap 95% intervals. The right-hand scale is logarithmic and spans four orders of magnitude.](figures/figure2_correction.png)

### Replication

The accident association that prompted this study was an HR of 1.35 (95% CI 1.02 to 1.78) in 2005-2014 (103 deaths). It was 1.16 (95% CI 0.85 to 1.58) in 1999-2004 (118 deaths) and 0.88 (95% CI 0.46 to 1.68) per time per day in NHANES III (219 deaths). The combined test of the replication samples gave P = 0.82. The association was therefore not confirmed. This is not evidence that it is absent. If the 2005-2014 estimate were the true value, and one time per day in NHANES III were equivalent to 100 g/2,000 kcal, the combined test would have detected it with a probability of only 47%. The 1999-2004 interval contains the original estimate, and the two did not differ detectably (P for heterogeneity = 0.46). A post hoc inverse-variance average of the replication estimates was 1.10 (95% CI 0.84 to 1.44), although it mixes two exposure scales.

The ratio was 0.94 (95% CI 0.66 to 1.32) in 1999-2004 and 1.05 (95% CI 0.54 to 2.04) in NHANES III. The change of direction carries no information, given the width of these intervals. In NHANES III red meat was not associated with cardiovascular death (HR 0.93; 95% CI 0.82 to 1.05 per time per day). It was associated with death from chronic lower respiratory disease (1.43; 95% CI 1.05 to 1.96), despite adjustment for pack-years; the ratio of cardiovascular to respiratory HR was 0.65 (95% CI 0.45 to 0.92). This was not seen in 1999-2014 (HR 0.98; 95% CI 0.81 to 1.18).

### Secondary and sensitivity analyses

None of the four secondary contrasts differed from 1 (smallest Holm-corrected P = 1.00).

Across the sensitivity analyses of the pooled sample, every interval for the contrast included 1 (Table S3). The ratio was 0.94 (95% CI 0.71 to 1.25) without the first two years, 0.79 (95% CI 0.53 to 1.18) in never smokers (90 accidental deaths) and 0.85 (95% CI 0.64 to 1.14) in complete cases. Alternative measurement-error models changed the size of the calibrated estimates, not the conclusion about the contrast, although the two-part model gave a narrower interval for accidental death that excluded 1. Using all cycles to 2018, the HR for heart disease alone was 1.16 (95% CI 1.01 to 1.33) (1,938 deaths).

Some individual associations did exclude 1, and we report them because they qualify the picture above. The heart disease estimate just cited is one. Cardiovascular death was also associated with red meat, at the limit of the interval, in people without chronic disease at baseline (1.19; 95% CI 1.00 to 1.41). Accidental death was associated with red meat when follow-up was limited to ten years (1.34; 95% CI 1.06 to 1.68) and in complete cases (1.28; 95% CI 1.01 to 1.62). None was corrected for multiplicity.

The effect of red meat did not differ detectably before and after age 70 (P for interaction 0.29 for cardiovascular and 0.75 for accidental death; Table S4). Replacing 100 kcal/day of red meat by poultry was associated with lower cardiovascular mortality (0.93; 95% CI 0.88 to 0.99), but the ratio to the accident estimate was 0.98 (95% CI 0.85 to 1.13); no substitution separated the two causes (Table S6).

In the specification curve, every cardiovascular estimate was above 1 (median 1.15, range 1.10 to 1.30) and 31% had P < 0.05. The same specifications gave accident estimates of similar size (median 1.14, range 0.92 to 1.36), of which 2% had P < 0.05 (Figure 3). The ratio had a median of 1.02 and never reached P < 0.05. The accident estimate was the larger in 47% of specifications. Three choices drive this: the exposure scale (83% of specifications using energy density, 29% and 29% of those using residuals and absolute grams), the start of follow-up (72% with all follow-up, 22% without the first two years), and the population (58% in all participants, 67% under 80 years, 17% without baseline disease).

Among other foods, added sugars had a ratio that excluded 1 (1.23; 95% CI 1.02 to 1.49 per standard deviation), because of an inverse association with accidental death. It is one of ten descriptive comparisons, uncorrected for multiplicity (Table S5).

In post hoc categories, cardiovascular hazard ratios against non-consumers were 0.91, 0.98 and 1.06 in rising thirds of consumers. Accident estimates (0.71, 1.49 and 1.25) did not rise steadily. All intervals included 1, and quadratic terms were not detectable (Table S7).

![**Figure 3.** 144 prespecified analyses of the pooled sample, ordered by the cardiovascular estimate. The same specifications are applied to accidental death. Per 100 g/day (or per 100 g/2,000 kcal for energy density). Bars are 95% confidence intervals.](figures/figure3_specifications.png)
## Discussion

### Principal findings

We asked whether the association of unprocessed red meat with cardiovascular death in NHANES stands out from its association with accidental death. The answer is that NHANES cannot tell. In 37,105 adults the ratio of the two hazard ratios was 0.91 per 100 g reported, with an interval from 0.70 to 1.19. Once intake was corrected for day-to-day variation, the interval covered more than two orders of magnitude. By a rule fixed before the replication data were analysed, this is an uninformative result. It is not evidence that red meat is harmless, that it is harmful, or that its association with cardiovascular mortality is pure confounding.

The accident association that motivated the work was not confirmed. We had seen it in 2005-2014 and had read it as a warning of residual confounding. That reading went further than 103 deaths allowed. The replication samples do not settle the matter either: they were underpowered, and remain compatible with no association and with one as large as the original. The estimate in the pooled sample includes the exploratory cycles, whose result prompted the question, and may be inflated for that reason.

### Interpretation

Three features limit what this design can deliver. First, the exposure is nearly invisible. After covariates, about nine tenths of the variation in one day's red meat is noise with respect to habit. A causal hazard ratio of the size suggested by large cohorts, applied to usual intake, would be attenuated almost to 1. This helps to explain why NHANES analyses of red meat scatter around the null and change sign with specification [@wang2024].

Second, correction for measurement error does not restore information. Because the same exposure enters both models, calibration enlarges both associations and their difference together, by factors that are similar but not equal. It widens the interval, but adds little or no power to the comparison. Only better exposure measurement or more control deaths could. If standard errors shrink with the square root of the number of deaths, detecting a ratio of 1.25 per 100 g reported with 80% power would need about 2.8 times as many deaths as in the pooled sample. Detecting the same ratio per 100 g of usual intake would need several hundred times as many.

Third, a negative control is only as informative as its similarity in confounding. Subtracting the accident association in full moves the cardiovascular hazard ratio from 1.11 to 0.91. That number should not be read as a protective effect: accidents may be more strongly confounded than cardiovascular disease by occupation, rural life or alcohol, and its interval includes 1. The association with chronic respiratory death in NHANES III, despite detailed adjustment for smoking, suggests that residual confounding by tobacco or its correlates can appear in these data. It was one of several secondary comparisons, was absent in 1999-2014, and needs confirmation.

### Relation to other studies

NHANES III has been analysed before for meat and mortality, without a consistent association [@kappeler2013]; our cardiovascular estimate agrees, and we add the control outcomes. In the NIH-AARP cohort the hazard ratios of injury death and cardiovascular death in men were nearly equal, but not in women [@sinha2009]. With 343 and 61 injury deaths in the highest fifths of intake for men and women, that cohort holds more control deaths than all of NHANES. Applying the present contrast there, and in other cohorts with repeated dietary assessment, would be far more informative than any further analysis of NHANES. Published uses of external or accidental causes as controls have pointed both ways. They supported a partly causal reading for physical activity [@hamer2019], and suggested confounding for television viewing [@hamer2020] and for mammography screening, where participants also had fewer deaths from external causes [@lousdal2020]. We suggest that nutritional cohorts report them routinely, with a formal contrast rather than two separate tests.

Our cardiovascular estimates were consistently above 1 in 1999-2014, in every specification and for heart disease alone, though not in NHANES III. This is compatible with a small causal effect. It is equally compatible with confounding, since the control outcome gave estimates of the same size.

Our findings do not contradict those of large cohorts. Associations of about 10% to 20% [@pan2012; @schwingshackl2017; @papier2023] lie within our intervals, as does their absence.

### Implications for users of NHANES

Two practical points may help others. First, analyses of accidental, cerebrovascular, respiratory, renal or other detailed causes should not include 2015-2018 when using the public mortality files, because deaths from those causes are placed in the residual category. The restriction is documented [@nchs2019], but the data give no warning when it is ignored, and we made the error ourselves. Second, null associations with episodically consumed foods in NHANES should be accompanied by the smallest effect that the analysis could have detected.

### Strengths and limitations

Strengths include a protocol separating exploratory from replication data, a decision rule that allowed for an uninformative result, a formal contrast with design-based covariance, measurement error propagated to the final interval, identical specifications applied to outcome and control, and public code that regenerates every number.

Limitations are substantial. The replication samples were new to us but not to the literature, and the protocol was time-stamped in a repository rather than registered. The pooled estimate includes the exploratory cycles. Regression calibration assumes recall errors that are independent of true intake and of each other; person-specific bias would make the attenuation worse than estimated. The variance components for 1999-2002 were borrowed from later cycles. Calibration is also a linear approximation, and at hazard ratios of the size obtained here its accuracy is doubtful; the calibrated values are best read as a measure of ignorance. Diet was measured once, up to 20 years before death, and in NHANES III up to 31 years. Accidental deaths are defined by the underlying cause on the death certificate and mix falls, road accidents and poisonings, whose confounding differs. Diet could also affect some of them directly, for example falls through muscle mass, bone or frailty; the control would then be imperfect in either direction. Leisure activity was reduced to a yes/no variable, and occupational activity was not included, so residual confounding by physical activity is likely. The main models assume a log-linear association; post hoc analyses did not reveal a clear departure but had little power to do so (Table S7). Age is top-coded at 80 or 85 years in continuous NHANES and at 90 years in NHANES III; results were similar under 80 years in the former. The public mortality files are perturbed, which may add noise to causes and dates of death. In NHANES III, energy intake was unavailable, the exposure was a frequency, and its scale cannot be converted to grams. Deaths from other causes were censored, so estimates are cause-specific and not absolute risks. Findings concern adults living in the United States.

### Conclusion

In NHANES, the association of unprocessed red meat with cardiovascular death can be neither separated from nor equated with its association with accidental death. One or two days of recall and about 200 control deaths do not contain the answer. Claims about red meat and cardiovascular mortality, in either direction, should not rest on this survey.

## Declarations

**Data availability.** All source data are public: NHANES and NHANES III (<https://wwwn.cdc.gov/nchs/nhanes/>), the NCHS public-use linked mortality files, and the USDA Food Patterns Equivalents Database. The derived analysis tables are in the repository.

**Code availability.** Code, protocol, tests and result files are in the project repository [URL and archived version to be completed]. The command `make article` regenerates all figures, tables and documents, and a script checks every number in the text against the result files.

**Ethics.** This study used de-identified public data. NHANES was approved by the NCHS ethics review board and participants gave informed consent. [To be confirmed by the authors against institutional requirements.]

**Author contributions.** [To be completed by the authors.]

**Competing interests.** [To be completed by the authors.]

**Funding.** [To be completed by the authors.]

**Use of artificial intelligence.** The analysis code, statistical analysis and drafting of this manuscript were carried out with the assistance of Claude (Anthropic), a large language model. It is not an author. [The human authors must describe their own review of the code, results, references and text, and accept responsibility for the content.]

## References

::: {#refs}
:::
