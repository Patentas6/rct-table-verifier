# Parkinson's Disease CC-BY RCT Audit Report

- **Corpus Size:** 84 completed `CC-BY`/`CC0` RCT results papers (266 extracted JATS XML tables)
- **Papers with `>= 1` HARD_ERROR:** 13/84
- **Papers with `>= 1` REGISTRY_FLAG:** 73/84
- **Severity Totals:** {'SOFT_CHECK': 97, 'HARD_ERROR': 29, 'REGISTRY_FLAG': 84, 'OCR_WARNING': 4}

## Breakdown by Check Rule

| Severity | Check ID | Count |
| :--- | :--- | ---: |
| HARD_ERROR | `statcheck_p_mismatch` | 9 |
| HARD_ERROR | `statcheck_inequality_violation` | 7 |
| HARD_ERROR | `n_pct_mismatch` | 3 |
| HARD_ERROR | `iqr_order_inverted` | 3 |
| HARD_ERROR | `pvalue_from_mean_sd_mismatch` | 3 |
| HARD_ERROR | `estimate_outside_ci` | 2 |
| HARD_ERROR | `total_arm_sum_mismatch` | 1 |
| HARD_ERROR | `pvalue_out_of_bounds` | 1 |
| OCR_WARNING | `comma_decimal_notation` | 3 |
| OCR_WARNING | `garbled_or_rotated_number` | 1 |
| REGISTRY_FLAG | `completed_without_posted_results` | 50 |
| REGISTRY_FLAG | `enrollment_mismatch` | 24 |
| REGISTRY_FLAG | `registry_status_unknown` | 10 |
| SOFT_CHECK | `possible_missing_data_or_pct_mismatch` | 33 |
| SOFT_CHECK | `pvalue_from_mean_sd_mismatch_minor` | 23 |
| SOFT_CHECK | `statcheck_p_mismatch` | 16 |
| SOFT_CHECK | `n_pct_mismatch_rounding` | 8 |
| SOFT_CHECK | `grim_integer_scale` | 6 |
| SOFT_CHECK | `ci_pvalue_discordance` | 4 |
| SOFT_CHECK | `total_sd_mismatch_minor` | 3 |
| SOFT_CHECK | `pvalue_from_2x2_mismatch_minor` | 2 |
| SOFT_CHECK | `baseline_carlisle_stouffer_extreme` | 1 |
| SOFT_CHECK | `total_weighted_mean_mismatch` | 1 |

## All `HARD_ERROR` Findings (For Calibration & Verification)

### `estimate_outside_ci` (2 flags)
- **PMC11415969** ([EuropePMC](https://europepmc.org/article/PMC/PMC11415969) | `NCT03963388`) — **Table 3** | row=`Intervention` | col=`Difference intervention group between T2 and T1 | Mean (95% CI)` | cell=`0.05 (0.08–0.18)` -> Point estimate 0.05 lies outside its reported CI [0.08, 0.18].
- **PMC11415969** ([EuropePMC](https://europepmc.org/article/PMC/PMC11415969) | `NCT03963388`) — **Table 3** | row=`Control group` | col=`Difference intervention group between T2 and T1 | Mean (95% CI)` | cell=`0.05 (0.08–0.18)` -> Point estimate 0.05 lies outside its reported CI [0.08, 0.18].

### `iqr_order_inverted` (3 flags)
- **PMC10511565** ([EuropePMC](https://europepmc.org/article/PMC/PMC10511565) | `NCT03552068`) — **Table 1** | row=`Median (min–max)` | col=`Placebo` | cell=`9 (4–2)` -> Reported median/IQR 9.0 (4.0–2.0) violates Q1 <= median <= Q3.
- **PMC10511565** ([EuropePMC](https://europepmc.org/article/PMC/PMC10511565) | `NCT03552068`) — **Table 1** | row=`Median (min–max)` | col=`Clonidine` | cell=`11 (3–3)` -> Reported median/IQR 11.0 (3.0–3.0) violates Q1 <= median <= Q3.
- **PMC7774928** ([EuropePMC](https://europepmc.org/article/PMC/PMC7774928) | `NCT04451096`) — **Table 2** | row=`Age, years (median (IQR)]` | col=`Placebo | n = 28` | cell=`70.5 (62.0–70.3)` -> Reported median/IQR 70.5 (62.0–70.3) violates Q1 <= median <= Q3.

### `n_pct_mismatch` (3 flags)
- **PMC13612825** ([EuropePMC](https://europepmc.org/article/PMC/PMC13612825) | `NCT06174948`) — **Table 1** | row=`Most affected side, right` | col=`Sham device group (n = 23)` | cell=`14 (56.0%)` -> 14/23 = 60.87%, reported 56.0% (diff -4.87 pp; reported % is lower than minimum possible).
- **PMC13203444** ([EuropePMC](https://europepmc.org/article/PMC/PMC13203444) | `NCT04087031`) — **Table 2** | row=`Female` | col=`TG | n = 22` | cell=`12 (45.5%)` -> 12/22 = 54.55%, reported 45.5% (diff -9.05 pp; reported % is lower than minimum possible).
- **PMC7774928** ([EuropePMC](https://europepmc.org/article/PMC/PMC7774928) | `NCT04451096`) — **Table 4** | row=`Often (≥25%)` | col=`Probiotic | n = 22` | cell=`7(27.3)` -> 7/22 = 31.82%, reported 27.3% (diff -4.52 pp; reported % is lower than minimum possible).

### `pvalue_from_mean_sd_mismatch` (3 flags)
- **PMC10707212** ([EuropePMC](https://europepmc.org/article/PMC/PMC10707212) | `NCT04803565`) — **Table 2** | row=`Age (years)` | col=`p Value` | cell=`72.0 (7.05) vs 72.0 (5.02) | p=0.659` -> Summary stats (72.0±7.05, N=21 vs 72.0±5.02, N=21) yield two-sided t-test p in [0.9580, 1.0000] across Student/Welch & rounding, irreconcilable with reported p=0.659.
- **PMC5707237** ([EuropePMC](https://europepmc.org/article/PMC/PMC5707237) | `NCT02118480`) — **Table 1** | row=`Hits` | col=`p` | cell=`9.73 (4.46) vs 9.71 (3.58) | p=.643` -> Summary stats (9.73±4.46, N=15 vs 9.71±3.58, N=15) yield two-sided t-test p in [0.9839, 0.9947] across Student/Welch & rounding, irreconcilable with reported p=.643.
- **PMC5707237** ([EuropePMC](https://europepmc.org/article/PMC/PMC5707237) | `NCT02118480`) — **Table 1** | row=`False Negatives` | col=`p` | cell=`5.13 (4.38) vs 5.21 (3.59) | p=.627` -> Summary stats (5.13±4.38, N=15 vs 5.21±3.59, N=15) yield two-sided t-test p in [0.9513, 0.9622] across Student/Welch & rounding, irreconcilable with reported p=.627.

### `pvalue_out_of_bounds` (1 flags)
- **PMC9475118** ([EuropePMC](https://europepmc.org/article/PMC/PMC9475118) | `NCT03592420`) — **Table 7** | row=`Balance scales` | col=`Fitness to the rasch model | Item-trait interaction | P` | cell=`1.202` -> Reported p-value 1.202 outside [0, 1].

### `statcheck_inequality_violation` (7 flags)
- **PMC5992388** ([EuropePMC](https://europepmc.org/article/PMC/PMC5992388) | `NCT03228888`) — **Full Text** | row=`Inline t-test` | col=`Full Text` | cell=`t(22) = 2.666; p < 0.01` -> Reported p < 0.01, but recalculated p=0.0141.
- **PMC5992388** ([EuropePMC](https://europepmc.org/article/PMC/PMC5992388) | `NCT03228888`) — **Full Text** | row=`Inline t-test` | col=`Full Text` | cell=`t(31) = 1.797; p < 0.05` -> Reported p < 0.05, but recalculated p=0.0821.
- **PMC5992388** ([EuropePMC](https://europepmc.org/article/PMC/PMC5992388) | `NCT03228888`) — **Full Text** | row=`Inline t-test` | col=`Full Text` | cell=`t(30) = 2.037; p < 0.05` -> Reported p < 0.05, but recalculated p=0.0506.
- **PMC5992388** ([EuropePMC](https://europepmc.org/article/PMC/PMC5992388) | `NCT03228888`) — **Full Text** | row=`Inline t-test` | col=`Full Text` | cell=`t(31) = 2.598; p < 0.01` -> Reported p < 0.01, but recalculated p=0.0142.
- **PMC5992388** ([EuropePMC](https://europepmc.org/article/PMC/PMC5992388) | `NCT03228888`) — **Full Text** | row=`Inline t-test` | col=`Full Text` | cell=`t(29) = 1.997; p < 0.05` -> Reported p < 0.05, but recalculated p=0.0553.
- **PMC5992388** ([EuropePMC](https://europepmc.org/article/PMC/PMC5992388) | `NCT03228888`) — **Full Text** | row=`Inline t-test` | col=`Full Text` | cell=`t(29) = 2.556; p < 0.01` -> Reported p < 0.01, but recalculated p=0.0161.
- **PMC5992388** ([EuropePMC](https://europepmc.org/article/PMC/PMC5992388) | `NCT03228888`) — **Full Text** | row=`Inline F-test` | col=`Full Text` | cell=`F(2, 58) = 7.343; p < 0.001` -> Reported p < 0.001, but recalculated p=0.0014.

### `statcheck_p_mismatch` (9 flags)
- **PMC13401142** ([EuropePMC](https://europepmc.org/article/PMC/PMC13401142) | `NCT07240272`) — **Full Text** | row=`Inline t-test` | col=`Full Text` | cell=`t(10) = 1.51, p = 0.228` -> Reported p=0.228, recalculated two-tailed p=0.1620 (diff=0.0660).
- **PMC13401142** ([EuropePMC](https://europepmc.org/article/PMC/PMC13401142) | `NCT07240272`) — **Full Text** | row=`Inline F-test` | col=`Full Text` | cell=`F(1, 19) = 0.22, p = 0.839` -> Reported p=0.839, recalculated two-tailed p=0.6444 (diff=0.1946).
- **PMC11299373** ([EuropePMC](https://europepmc.org/article/PMC/PMC11299373) | `NCT04017481`) — **Full Text** | row=`Inline t-test` | col=`Full Text` | cell=`t(35.06) = 2.05, p = 0.05` -> Reported p=0.05, recalculated two-tailed p=0.0479 (diff=0.0021).
- **PMC5445595** ([EuropePMC](https://europepmc.org/article/PMC/PMC5445595) | `NCT01882010`) — **Full Text** | row=`Inline F-test` | col=`Full Text` | cell=`F(2, 9) = 3.321, P = 0.06` -> Reported p=0.06, recalculated two-tailed p=0.0831 (diff=0.0231).
- **PMC5445595** ([EuropePMC](https://europepmc.org/article/PMC/PMC5445595) | `NCT01882010`) — **Full Text** | row=`Inline F-test` | col=`Full Text` | cell=`F(2, 9) = 3.050, P = 0.07` -> Reported p=0.07, recalculated two-tailed p=0.0974 (diff=0.0274).
- **PMC4896907** ([EuropePMC](https://europepmc.org/article/PMC/PMC4896907) | `NCT01867827`) — **Full Text** | row=`Inline F-test` | col=`Full Text` | cell=`F(1,24) = 0.32, p = 0.7` -> Reported p=0.7, recalculated two-tailed p=0.5769 (diff=0.1231).
- **PMC4896907** ([EuropePMC](https://europepmc.org/article/PMC/PMC4896907) | `NCT01867827`) — **Full Text** | row=`Inline F-test` | col=`Full Text` | cell=`F(1,24) = 0.22, p = 0.7` -> Reported p=0.7, recalculated two-tailed p=0.6433 (diff=0.0567).
- **PMC4896907** ([EuropePMC](https://europepmc.org/article/PMC/PMC4896907) | `NCT01867827`) — **Full Text** | row=`Inline F-test` | col=`Full Text` | cell=`F(1,24) = 0.55, p = 0.7` -> Reported p=0.7, recalculated two-tailed p=0.4655 (diff=0.2345).
- **PMC4896907** ([EuropePMC](https://europepmc.org/article/PMC/PMC4896907) | `NCT01867827`) — **Full Text** | row=`Inline F-test` | col=`Full Text` | cell=`F(1,24) = 1.91, p = 0.7` -> Reported p=0.7, recalculated two-tailed p=0.1797 (diff=0.5203).

### `total_arm_sum_mismatch` (1 flags)
- **PMC11299373** ([EuropePMC](https://europepmc.org/article/PMC/PMC11299373) | `NCT04017481`) — **Table 1** | row=`Sex, N of males (%)` | col=`All participants(n = 40)` | cell=`Total=28 vs Arms=7 + 7 + 7 + 6 (27)` -> Arm counts sum to 27, which disagrees with reported Total 28.

## `SOFT_CHECK` Summary (Sample up to 25)

### `baseline_carlisle_stouffer_extreme` (1 flags)
- **PMC10707212** (Table 2, `5 baseline continuous variables`): Combined Carlisle-Stouffer baseline check across 5 independent continuous rows shows unusually close baseline similarity (p_comb=0.999961); could reflect stratified/minimized randomization, correlated outcomes, SD-vs-SE confusion, or baseline data-entry errors.

### `ci_pvalue_discordance` (4 flags)
- **PMC13125604** (Table 5, `IL-12p70 (pg/mL)`): 95% CI [0.1, 0.4] excludes null=0.0, yet p=0.25 > 0.10 (may reflect multiplicity adjustment).
- **PMC13125604** (Table 5, `IL-5 (pg/mL)`): 95% CI [0.1, 0.2] excludes null=0.0, yet p=0.83 > 0.10 (may reflect multiplicity adjustment).
- **PMC13125604** (Table 5, `IL-6 (pg/mL)`): 95% CI [0.3, 2.5] excludes null=0.0, yet p=0.67 > 0.10 (may reflect multiplicity adjustment).
- **PMC13125604** (Table 5, `TNFα (pg/mL)`): 95% CI [0.1, 0.3] excludes null=0.0, yet p=0.79 > 0.10 (may reflect multiplicity adjustment).

### `grim_integer_scale` (6 flags)
- **PMC12190367** (Table 2, `MoCA`): Mean 21.09 is inconsistent with integer scale & N=20 (could reflect imputed/ITT mean or completer sub-N).
- **PMC12190367** (Table 2, `MoCA`): Mean 22.89 is inconsistent with integer scale & N=20 (could reflect imputed/ITT mean or completer sub-N).
- **PMC7367523** (Table 3, `MMSEa`): Mean 28.32 is inconsistent with integer scale & N=21 (could reflect imputed/ITT mean or completer sub-N).
- **PMC7367523** (Table 3, `MMSEa`): Mean 28.40 is inconsistent with integer scale & N=16 (could reflect imputed/ITT mean or completer sub-N).
- **PMC5707237** (Table 1, `MMSE`): Mean 26.56 is inconsistent with integer scale & N=15 (could reflect imputed/ITT mean or completer sub-N).
- **PMC11608732** (Table 1, `MMSE`): Mean 24.06 is inconsistent with integer scale & N=40 (could reflect imputed/ITT mean or completer sub-N).

### `n_pct_mismatch_rounding` (8 flags)
- **PMC6026338** (Table 1, `High school`): 41/163 = 25.15%, reported 26.0% (diff 0.85 pp).
- **PMC6026338** (Table 1, `College/university/graduate`): 46/163 = 28.22%, reported 29.0% (diff 0.78 pp).
- **PMC6026338** (Table 1, `None/other`): 7/158 = 4.43%, reported 5.0% (diff 0.57 pp).
- **PMC11608732** (Table 1, `Sex`): 25/40 = 62.50%, reported 62.1% (diff 0.40 pp).
- **PMC11608732** (Table 1, `Sex`): 15/40 = 37.50%, reported 37.9% (diff 0.40 pp).
- **PMC10724826** (Table 1, `Antidepressants (N (%))`): 5/56 = 8.93%, reported 9.1% (diff 0.17 pp).
- **PMC10724826** (Table 1, `Antidepressants (N (%))`): 4/51 = 7.84%, reported 8.0% (diff 0.16 pp).
- **PMC10724826** (Table 1, `Cholinesterase inhibitors (N (%))`): 2/56 = 3.57%, reported 3.8% (diff 0.23 pp).

### `possible_missing_data_or_pct_mismatch` (33 flags)
- **PMC6026338** (Table 1, `Elementary/middle school`): 67/158 = 42.41%, reported 44.0% (diff +1.59 pp; may reflect missing-data denominator N_valid < 158).
- **PMC6026338** (Table 1, `Elementary/middle school`): 68/163 = 41.72%, reported 43.0% (diff +1.28 pp; may reflect missing-data denominator N_valid < 163).
- **PMC6026338** (Table 1, `High school`): 45/158 = 28.48%, reported 30.0% (diff +1.52 pp; may reflect missing-data denominator N_valid < 158).
- **PMC6026338** (Table 1, `College/university/graduate`): 33/158 = 20.89%, reported 22.0% (diff +1.11 pp; may reflect missing-data denominator N_valid < 158).
- **PMC13612825** (Table 1, `Most affected side, left`): 13/25 = 52.00%, reported 56.5% (diff +4.50 pp; may reflect missing-data denominator N_valid < 25).
- **PMC9065877** (Table 2, `Recovered (%)`): 1/8 = 12.50%, reported 100.0% (diff +87.50 pp; may reflect missing-data denominator N_valid < 8).
- **PMC9065877** (Table 2, `Recovered (%)`): 5/24 = 20.83%, reported 100.0% (diff +79.17 pp; may reflect missing-data denominator N_valid < 24).
- **PMC9065877** (Table 2, `Recovered (%)`): 5/6 = 83.33%, reported 100.0% (diff +16.67 pp; may reflect missing-data denominator N_valid < 6).
- **PMC9065877** (Table 2, `Recovered (%)`): 10/18 = 55.56%, reported 100.0% (diff +44.44 pp; may reflect missing-data denominator N_valid < 18).
- **PMC9065877** (Table 2, `Recovered (%)`): 6/12 = 50.00%, reported 100.0% (diff +50.00 pp; may reflect missing-data denominator N_valid < 12).
- **PMC9065877** (Table 2, `Mild (%)`): 1/8 = 12.50%, reported 100.0% (diff +87.50 pp; may reflect missing-data denominator N_valid < 8).
- **PMC9065877** (Table 2, `Mild (%)`): 5/24 = 20.83%, reported 100.0% (diff +79.17 pp; may reflect missing-data denominator N_valid < 24).
- **PMC9065877** (Table 2, `Mild (%)`): 5/6 = 83.33%, reported 100.0% (diff +16.67 pp; may reflect missing-data denominator N_valid < 6).
- **PMC9065877** (Table 2, `Mild (%)`): 9/18 = 50.00%, reported 90.0% (diff +40.00 pp; may reflect missing-data denominator N_valid < 18).
- **PMC9065877** (Table 2, `Mild (%)`): 6/12 = 50.00%, reported 100.0% (diff +50.00 pp; may reflect missing-data denominator N_valid < 12).
- *...and 18 more.*

### `pvalue_from_2x2_mismatch_minor` (2 flags)
- **PMC11608732** (Table 1, `Sex`): 2x2 p in [0.1165, 0.1785] vs reported p=.238.
- **PMC11608732** (Table 1, `Sex`): 2x2 p in [0.1165, 0.1785] vs reported p=.238.

### `pvalue_from_mean_sd_mismatch_minor` (23 flags)
- **PMC12710184** (Table 1, `LEDD (mg/day)`): Summary t-test p in [0.9229, 0.9232] vs reported p=0.801 (could reflect unstated covariate adjustment or subgroup N).
- **PMC12710184** (Table 1, `On‐MDS‐UPDRS part III`): Summary t-test p in [0.9282, 0.9323] vs reported p=0.830 (could reflect unstated covariate adjustment or subgroup N).
- **PMC12710184** (Table 1, `MDS‐UPDRS part IV`): Summary t-test p in [0.9573, 0.9745] vs reported p=0.861 (could reflect unstated covariate adjustment or subgroup N).
- **PMC12710184** (Table 1, `NMSS`): Summary t-test p in [0.1419, 0.1465] vs reported p=0.308 (could reflect unstated missing data or non-parametric test).
- **PMC12710184** (Table 1, `Frequency of any bowel movements per week`): Summary t-test p in [0.5875, 0.6160] vs reported p=0.915 (could reflect unstated missing data or non-parametric test).
- **PMC12710184** (Table 1, `Frequency of laxatives per week`): Summary t-test p in [0.7756, 0.7933] vs reported p=0.897 (could reflect unstated missing data or non-parametric test).
- **PMC12081955** (Table 1, `BMI (kg/m2)`): Summary t-test p in [0.0445, 0.0512] vs reported p=0.805 (could reflect unstated missing data or non-parametric test).
- **PMC10707212** (Table 2, `UPDRS III (points)`): Summary t-test p in [0.8053, 0.8448] vs reported p=0.93 (could reflect unstated missing data or non-parametric test).
- **PMC10707212** (Table 2, `Speed (m/s)`): Summary t-test p in [0.8561, 1.0000] vs reported p=0.801 (could reflect unstated covariate adjustment or subgroup N).
- **PMC10707212** (Table 2, `TUG (s)`): Summary t-test p in [0.5140, 0.5227] vs reported p=0.654 (could reflect unstated missing data or non-parametric test).
- **PMC9110743** (Table 1, `Age (Avg ± SD)`): Summary t-test p in [0.8209, 0.8284] vs reported p=0.772 (could reflect unstated covariate adjustment or subgroup N).
- **PMC5707237** (Table 1, `Years of education`): Summary t-test p in [0.4752, 0.4830] vs reported p=.530 (could reflect unstated missing data or non-parametric test).
- **PMC5707237** (Table 1, `Disease duration (years)`): Summary t-test p in [0.2995, 0.3049] vs reported p=.234 (could reflect unstated covariate adjustment or subgroup N).
- **PMC5707237** (Table 1, `UPDRS Motor score`): Summary t-test p in [0.0732, 0.0755] vs reported p=.119 (could reflect unstated missing data or non-parametric test).
- **PMC5707237** (Table 1, `NPI-Q`): Summary t-test p in [0.3950, 0.4046] vs reported p=.784 (could reflect unstated missing data or non-parametric test).
- *...and 8 more.*

### `statcheck_p_mismatch` (16 flags)
- **PMC5992388** (Full Text, `Inline t-test`): Reported p=0.01, recalculated two-tailed p=0.0201 (diff=0.0101).
- **PMC5992388** (Full Text, `Inline t-test`): Reported p=0.01, recalculated two-tailed p=0.0197 (diff=0.0097).
- **PMC13401142** (Full Text, `Inline F-test`): Reported p=0.017, recalculated two-tailed p=0.0085 (diff=0.0085).
- **PMC11299373** (Full Text, `Inline t-test`): Reported p=0.84, recalculated two-tailed p=0.8349 (diff=0.0051).
- **PMC11299373** (Full Text, `Inline t-test`): Reported p=0.86, recalculated two-tailed p=0.8660 (diff=0.0060).
- **PMC11299373** (Full Text, `Inline t-test`): Reported p=0.59, recalculated two-tailed p=0.5995 (diff=0.0095).
- **PMC11299373** (Full Text, `Inline t-test`): Reported p=0.52, recalculated two-tailed p=0.5263 (diff=0.0063).
- **PMC11299373** (Full Text, `Inline F-test`): Reported p=0.5, recalculated two-tailed p=0.4923 (diff=0.0077).
- **PMC7779796** (Full Text, `Inline t-test`): Reported p=0.07, recalculated two-tailed p=0.0760 (diff=0.0060).
- **PMC7779796** (Full Text, `Inline t-test`): Reported p=0.041, recalculated two-tailed p=0.0344 (diff=0.0066).
- **PMC7779796** (Full Text, `Inline F-test`): Reported p=0.0132, recalculated two-tailed p=0.0042 (diff=0.0090).
- **PMC4896907** (Full Text, `Inline F-test`): Reported p=0.03, recalculated two-tailed p=0.0378 (diff=0.0078).
- **PMC4896907** (Full Text, `Inline F-test`): Reported p=0.11, recalculated two-tailed p=0.1192 (diff=0.0092).
- **PMC4896907** (Full Text, `Inline F-test`): Reported p=0.31, recalculated two-tailed p=0.3215 (diff=0.0115).
- **PMC7162490** (Full Text, `Inline t-test`): Reported p=0.43, recalculated two-tailed p=0.4248 (diff=0.0052).
- *...and 1 more.*

### `total_sd_mismatch_minor` (3 flags)
- **PMC9290129** (Table 2, `MDS‐UPDRS part 3: motor score (r 1–132), mean (SD)`): Reported Total SD (12.3) slightly outside pooled SD interval [11.794, 11.904].
- **PMC9290129** (Table 2, `Parkinson Anxiety Scale subscale B episodic anxiety (0–16), mean (SD)`): Reported Total SD (0.5) slightly outside pooled SD interval [0.898, 1.118].
- **PMC9290129** (Table 2, `Parkinson Anxiety Scale subscale C avoidance behavior (0–12), mean (SD)`): Reported Total SD (0.4) slightly outside pooled SD interval [0.824, 1.045].

### `total_weighted_mean_mismatch` (1 flags)
- **PMC9290129** (Table 2, `MDS‐UPDRS part 2: EDL score (r 0–52), mean (SD)`): Reported Total mean (11.9) differs from N-weighted mean (12.40); may reflect item missingness.

## `REGISTRY_FLAG` Summary

### `completed_without_posted_results` (50 flags)
- **PMC5992388** (`NCT03228888` | Frontiers in neurology 2018): Trial marked COMPLETED (primary completion 2016-12-31, >12 months ago) with hasResults=False on ClinicalTrials.gov.
- **PMC5055076** (`NCT02452723` | Scientific reports 2016): Trial marked COMPLETED (primary completion 2025-06-18, >12 months ago) with hasResults=False on ClinicalTrials.gov.
- **PMC13401142** (`NCT07240272` | CNS neuroscience & therapeutics 2026): Trial marked COMPLETED (primary completion 2025-05-01, >12 months ago) with hasResults=False on ClinicalTrials.gov.
- **PMC13125604** (`NCT03968133` | NPJ Parkinson's disease 2026): Trial marked COMPLETED (primary completion 2023-12-01, >12 months ago) with hasResults=False on ClinicalTrials.gov.
- **PMC13598829** (`NCT07306169` | Frontiers in aging neuroscience 2026): Trial marked COMPLETED (primary completion 2025-06-01, >12 months ago) with hasResults=False on ClinicalTrials.gov.
- **PMC12081955** (`NCT05781711` | Frontiers in pharmacology 2025): Trial marked COMPLETED (primary completion 2024-08-20, >12 months ago) with hasResults=False on ClinicalTrials.gov.
- **PMC11733689** (`NCT04044131` | Brain communications 2025): Trial marked COMPLETED (primary completion 2021-03-15, >12 months ago) with hasResults=False on ClinicalTrials.gov.
- **PMC11513109** (`NCT03548506` | NPJ Parkinson's disease 2024): Trial marked COMPLETED (primary completion 2023-12-31, >12 months ago) with hasResults=False on ClinicalTrials.gov.
- **PMC11299373** (`NCT04017481` | Journal of neuroengineering and rehabilitation 2024): Trial marked COMPLETED (primary completion 2018-12-20, >12 months ago) with hasResults=False on ClinicalTrials.gov.
- **PMC11055236** (`NCT04569981` | Journal of neuroengineering and rehabilitation 2024): Trial marked COMPLETED (primary completion 2019-07-29, >12 months ago) with hasResults=False on ClinicalTrials.gov.
- **PMC10019775** (`NCT03671785` | Frontiers in neurology 2023): Trial marked COMPLETED (primary completion 2022-10-09, >12 months ago) with hasResults=False on ClinicalTrials.gov.
- **PMC9475118** (`NCT03592420` | Frontiers in neurology 2022): Trial marked COMPLETED (primary completion 2016-12-31, >12 months ago) with hasResults=False on ClinicalTrials.gov.
- **PMC7754502** (`NCT02775591` | Movement disorders : official journal of the Movement Disorder Society 2020): Trial marked COMPLETED (primary completion 2018-06, >12 months ago) with hasResults=False on ClinicalTrials.gov.
- **PMC7779796** (`NCT03243214` | Frontiers in neurology 2020): Trial marked COMPLETED (primary completion 2020-02-14, >12 months ago) with hasResults=False on ClinicalTrials.gov.
- **PMC10943138** (`NCT04182399` | Neurological sciences : official journal of the Italian Neurological Society and of the Italian Society of Clinical Neurophysiology 2024): Trial marked COMPLETED (primary completion 2022-12-01, >12 months ago) with hasResults=False on ClinicalTrials.gov.
- **PMC10511565** (`NCT03552068` | Journal of neurology 2023): Trial marked COMPLETED (primary completion 2021-07-15, >12 months ago) with hasResults=False on ClinicalTrials.gov.
- **PMC7242852** (`NCT02627885` | Journal of Parkinson's disease 2020): Trial marked COMPLETED (primary completion 2017-03, >12 months ago) with hasResults=False on ClinicalTrials.gov.
- **PMC11415969** (`NCT03963388` | EClinicalMedicine 2024): Trial marked COMPLETED (primary completion 2021-11-10, >12 months ago) with hasResults=False on ClinicalTrials.gov.
- **PMC9065877** (`NCT04208152` | EBioMedicine 2022): Trial marked COMPLETED (primary completion 2020-08-04, >12 months ago) with hasResults=False on ClinicalTrials.gov.
- **PMC6175318** (`NCT02157714` | Movement disorders : official journal of the Movement Disorder Society 2018): Trial marked COMPLETED (primary completion 2016-09, >12 months ago) with hasResults=False on ClinicalTrials.gov.
- **PMC6155540** (`NCT02125032` | PloS one 2018): Trial marked COMPLETED (primary completion 2017-10, >12 months ago) with hasResults=False on ClinicalTrials.gov.
- **PMC5445595** (`NCT01882010` | NPJ Parkinson's disease 2017): Trial marked COMPLETED (primary completion 2016-01-01, >12 months ago) with hasResults=False on ClinicalTrials.gov.
- **PMC5388322** (`NCT02554370` | PloS one 2017): Trial marked COMPLETED (primary completion 2013-09, >12 months ago) with hasResults=False on ClinicalTrials.gov.
- **PMC4896907** (`NCT01867827` | Frontiers in behavioral neuroscience 2016): Trial marked COMPLETED (primary completion 2014-01, >12 months ago) with hasResults=False on ClinicalTrials.gov.
- **PMC13800539** (`NCT05008289` | Brain sciences 2026): Trial marked COMPLETED (primary completion 2025-05-01, >12 months ago) with hasResults=False on ClinicalTrials.gov.
- *...and 25 more.*

### `enrollment_mismatch` (24 flags)
- **PMC13612825** (`NCT06174948` | NPJ Parkinson's disease 2026): Registry enrollment (70) differs >25% from paper Table 1 N (48); could reflect sub-study, multi-cohort trial, or drop-out/early stop.
- **PMC11733689** (`NCT04044131` | Brain communications 2025): Registry enrollment (120) differs >25% from paper Table 1 N (48); could reflect sub-study, multi-cohort trial, or drop-out/early stop.
- **PMC9804489** (`NCT04658186` | Movement disorders : official journal of the Movement Disorder Society 2022): Registry enrollment (496) differs >25% from paper Table 1 N (45); could reflect sub-study, multi-cohort trial, or drop-out/early stop.
- **PMC9541463** (`NCT03187301` | Clinical pharmacology in drug development 2022): Registry enrollment (48) differs >25% from paper Table 1 N (88); could reflect sub-study, multi-cohort trial, or drop-out/early stop.
- **PMC7737147** (`NCT03205488` | JAMA neurology 2021): Registry enrollment (76) differs >25% from paper Table 1 N (26); could reflect sub-study, multi-cohort trial, or drop-out/early stop.
- **PMC6990742** (`NCT02954978` | JAMA neurology 2020): Registry enrollment (75) differs >25% from paper Table 1 N (25); could reflect sub-study, multi-cohort trial, or drop-out/early stop.
- **PMC13435197** (`NCT03213873` | Journal of Parkinson's disease 2026): Registry enrollment (95) differs >25% from paper Table 1 N (35); could reflect sub-study, multi-cohort trial, or drop-out/early stop.
- **PMC13168863** (`NCT04928287` | Parkinson's disease 2026): Registry enrollment (24) differs >25% from paper Table 1 N (48); could reflect sub-study, multi-cohort trial, or drop-out/early stop.
- **PMC9065877** (`NCT04208152` | EBioMedicine 2022): Registry enrollment (68) differs >25% from paper Table 1 N (26); could reflect sub-study, multi-cohort trial, or drop-out/early stop.
- **PMC5838770** (`NCT01602549` | Movement disorders : official journal of the Movement Disorder Society 2018): Registry enrollment (58) differs >25% from paper Table 1 N (36); could reflect sub-study, multi-cohort trial, or drop-out/early stop.
- **PMC13203444** (`NCT04087031` | Bioengineering (Basel, Switzerland) 2026): Registry enrollment (195) differs >25% from paper Table 1 N (58); could reflect sub-study, multi-cohort trial, or drop-out/early stop.
- **PMC13796341** (`NCT07697664` | Frontiers in psychology 2026): Registry enrollment (210) differs >25% from paper Table 1 N (39); could reflect sub-study, multi-cohort trial, or drop-out/early stop.
- **PMC9266068** (`NCT05184608` | International journal of environmental research and public health 2022): Registry enrollment (15) differs >25% from paper Table 1 N (30); could reflect sub-study, multi-cohort trial, or drop-out/early stop.
- **PMC9104168** (`NCT02721212` | Journal of clinical medicine 2022): Registry enrollment (54) differs >25% from paper Table 1 N (24); could reflect sub-study, multi-cohort trial, or drop-out/early stop.
- **PMC8698595** (`NCT03462680` | Biomedicines 2021): Registry enrollment (47) differs >25% from paper Table 1 N (21); could reflect sub-study, multi-cohort trial, or drop-out/early stop.
- **PMC9290129** (`NCT01792843` | Movement disorders : official journal of the Movement Disorder Society 2021): Registry enrollment (158) differs >25% from paper Table 1 N (48); could reflect sub-study, multi-cohort trial, or drop-out/early stop.
- **PMC8301858** (`NCT00123084` | Brain sciences 2021): Registry enrollment (620) differs >25% from paper Table 1 N (77); could reflect sub-study, multi-cohort trial, or drop-out/early stop.
- **PMC8192917** (`NCT04569981` | NPJ Parkinson's disease 2021): Registry enrollment (48) differs >25% from paper Table 1 N (24); could reflect sub-study, multi-cohort trial, or drop-out/early stop.
- **PMC7930321** (`NCT04638777` | Frontiers in neurology 2020): Registry enrollment (60) differs >25% from paper Table 1 N (39); could reflect sub-study, multi-cohort trial, or drop-out/early stop.
- **PMC5808069** (`NCT01628848` | Journal of neurology 2018): Registry enrollment (174) differs >25% from paper Table 1 N (345); could reflect sub-study, multi-cohort trial, or drop-out/early stop.
- **PMC5707237** (`NCT02118480` | Brain imaging and behavior 2017): Registry enrollment (44) differs >25% from paper Table 1 N (30); could reflect sub-study, multi-cohort trial, or drop-out/early stop.
- **PMC13673806** (`NCT06942533` | Journal of neuroengineering and rehabilitation 2026): Registry enrollment (30) differs >25% from paper Table 1 N (20); could reflect sub-study, multi-cohort trial, or drop-out/early stop.
- **PMC11608732** (`NCT06009471` | Medicine 2024): Registry enrollment (200) differs >25% from paper Table 1 N (80); could reflect sub-study, multi-cohort trial, or drop-out/early stop.
- **PMC10670131** (`NCT04876339` | Brain sciences 2023): Registry enrollment (120) differs >25% from paper Table 1 N (19); could reflect sub-study, multi-cohort trial, or drop-out/early stop.

### `registry_status_unknown` (10 flags)
- **PMC13612825** (`NCT06174948` | NPJ Parkinson's disease 2026): ClinicalTrials.gov status is UNKNOWN (primary completion '2025-03-31', hasResults=False) despite published paper.
- **PMC13253261** (`NCT05452655` | Frontiers in cellular neuroscience 2026): ClinicalTrials.gov status is UNKNOWN (primary completion '2023-09', hasResults=False) despite published paper.
- **PMC12710184** (`NCT05146921` | Movement disorders : official journal of the Movement Disorder Society 2025): ClinicalTrials.gov status is UNKNOWN (primary completion '2023-07-15', hasResults=False) despite published paper.
- **PMC13380101** (`NCT06078397` | EClinicalMedicine 2026): ClinicalTrials.gov status is UNKNOWN (primary completion '2025-01-30', hasResults=False) despite published paper.
- **PMC12190367** (`NCT04045080` | Brain sciences 2025): ClinicalTrials.gov status is UNKNOWN (primary completion '2019-12-01', hasResults=False) despite published paper.
- **PMC9104168** (`NCT02721212` | Journal of clinical medicine 2022): ClinicalTrials.gov status is UNKNOWN (primary completion '2016-05', hasResults=False) despite published paper.
- **PMC8399749** (`NCT03741959` | Journal of personalized medicine 2021): ClinicalTrials.gov status is UNKNOWN (primary completion '2018-06-01', hasResults=False) despite published paper.
- **PMC5878188** (`NCT02100176` | Journal of neurology 2018): ClinicalTrials.gov status is UNKNOWN (primary completion '2014-03', hasResults=False) despite published paper.
- **PMC12627231** (`NCT04528147` | CNS neuroscience & therapeutics 2025): ClinicalTrials.gov status is UNKNOWN (primary completion '2022-12-31', hasResults=False) despite published paper.
- **PMC11608732** (`NCT06009471` | Medicine 2024): ClinicalTrials.gov status is UNKNOWN (primary completion '2025-08', hasResults=False) despite published paper.
