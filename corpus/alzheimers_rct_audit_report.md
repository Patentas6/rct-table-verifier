# Alzheimer's & Dementia CC-BY RCT Audit Report

- **Corpus Size:** 122 completed `CC-BY`/`CC0` RCT results papers (415 extracted JATS XML tables)
- **Papers with `>= 1` HARD_ERROR:** 15/122
- **Papers with `>= 1` REGISTRY_FLAG:** 92/122
- **Severity Totals:** {'REGISTRY_FLAG': 116, 'SOFT_CHECK': 271, 'HARD_ERROR': 38, 'OCR_WARNING': 2}

## Breakdown by Check Rule

| Severity | Check ID | Count |
| :--- | :--- | ---: |
| HARD_ERROR | `n_pct_mismatch` | 14 |
| HARD_ERROR | `total_arm_sum_mismatch` | 7 |
| HARD_ERROR | `statcheck_p_mismatch` | 5 |
| HARD_ERROR | `pvalue_from_2x2_mismatch` | 4 |
| HARD_ERROR | `n_gt_N` | 3 |
| HARD_ERROR | `sbp_dbp_inverted` | 3 |
| HARD_ERROR | `min_max_inverted` | 1 |
| HARD_ERROR | `total_sd_impossible` | 1 |
| OCR_WARNING | `comma_decimal_notation` | 1 |
| OCR_WARNING | `garbled_or_rotated_number` | 1 |
| REGISTRY_FLAG | `completed_without_posted_results` | 63 |
| REGISTRY_FLAG | `enrollment_mismatch` | 38 |
| REGISTRY_FLAG | `registry_status_unknown` | 15 |
| SOFT_CHECK | `n_pct_mismatch_rounding` | 151 |
| SOFT_CHECK | `possible_missing_data_or_pct_mismatch` | 94 |
| SOFT_CHECK | `pvalue_from_2x2_mismatch_minor` | 10 |
| SOFT_CHECK | `pvalue_from_mean_sd_mismatch_minor` | 7 |
| SOFT_CHECK | `total_sd_mismatch_minor` | 3 |
| SOFT_CHECK | `grim_integer_scale` | 2 |
| SOFT_CHECK | `grimmer_impossible_sd` | 2 |
| SOFT_CHECK | `baseline_carlisle_stouffer_extreme` | 1 |
| SOFT_CHECK | `total_weighted_mean_mismatch` | 1 |

## All `HARD_ERROR` Findings (For Calibration & Verification)

### `min_max_inverted` (1 flags)
- **PMC10598907** ([EuropePMC](https://europepmc.org/article/PMC/PMC10598907) | `NCT05744011`) — **Table 1** | row=`MMSE, mean ± SD` | col=`CG (n = 16)` | cell=`4 ± 5 (12–0)` -> Reported min-max range (12.0–0.0) has min > max.

### `n_gt_N` (3 flags)
- **PMC12556587** ([EuropePMC](https://europepmc.org/article/PMC/PMC12556587) | `NCT04741932`) — **Table 1** | row=`Nationality (German), n (%)` | col=`Total sample (n = 391)` | cell=`405 (98.1)` -> Count n=405 exceeds group denominator N=391.
- **PMC12556587** ([EuropePMC](https://europepmc.org/article/PMC/PMC12556587) | `NCT04741932`) — **Table 1** | row=`Nationality (German), n (%)` | col=`Usual care (n = 213)` | cell=`221 (98.7)` -> Count n=221 exceeds group denominator N=213.
- **PMC12556587** ([EuropePMC](https://europepmc.org/article/PMC/PMC12556587) | `NCT04741932`) — **Table 1** | row=`Nationality (German), n (%)` | col=`Intervention group (n = 178)` | cell=`184 (97.4)` -> Count n=184 exceeds group denominator N=178.

### `n_pct_mismatch` (14 flags)
- **PMC13006054** ([EuropePMC](https://europepmc.org/article/PMC/PMC13006054) | `NCT06072274`) — **Table 1** | row=`Married` | col=`Intervention n = 80` | cell=`67 (41.9%)` -> 67/80 = 83.75%, reported 41.9% (diff -41.85 pp; reported % is lower than minimum possible).
- **PMC13006054** ([EuropePMC](https://europepmc.org/article/PMC/PMC13006054) | `NCT06072274`) — **Table 1** | row=`Single (never married)` | col=`Intervention n = 80` | cell=`63 (39.4%)` -> 63/80 = 78.75%, reported 39.4% (diff -39.35 pp; reported % is lower than minimum possible).
- **PMC13006054** ([EuropePMC](https://europepmc.org/article/PMC/PMC13006054) | `NCT06072274`) — **Table 1** | row=`Divorced or widowed` | col=`Intervention n = 80` | cell=`30 (18.7%)` -> 30/80 = 37.50%, reported 18.7% (diff -18.80 pp; reported % is lower than minimum possible).
- **PMC12556587** ([EuropePMC](https://europepmc.org/article/PMC/PMC12556587) | `NCT04741932`) — **Table 1** | row=`Lower secondary school` | col=`Intervention group (n = 178)` | cell=`76 (40.6)` -> 76/178 = 42.70%, reported 40.6% (diff -2.10 pp; reported % is lower than minimum possible).
- **PMC12556587** ([EuropePMC](https://europepmc.org/article/PMC/PMC12556587) | `NCT04741932`) — **Table 1** | row=`Upper secondary school` | col=`Total sample (n = 391)` | cell=`240 (59.9)` -> 240/391 = 61.38%, reported 59.9% (diff -1.48 pp; reported % is lower than minimum possible).
- **PMC12556587** ([EuropePMC](https://europepmc.org/article/PMC/PMC12556587) | `NCT04741932`) — **Table 1** | row=`Upper secondary school` | col=`Intervention group (n = 178)` | cell=`111 (59.4)` -> 111/178 = 62.36%, reported 59.4% (diff -2.96 pp; reported % is lower than minimum possible).
- **PMC12231701** ([EuropePMC](https://europepmc.org/article/PMC/PMC12231701) | `NCT06096090`) — **Table 1** | row=`Antidepressants` | col=`Characteristics of the participants at baseline | All Subjects(n = 38)` | cell=`22(56%)` -> 22/38 = 57.89%, reported 56.0% (diff -1.89 pp; reported % is lower than minimum possible).
- **PMC9972756** ([EuropePMC](https://europepmc.org/article/PMC/PMC9972756) | `NCT01872598`) — **Table 1** | row=`Gender` | col=`Titrated masitinib 6.0 mg/kg/day parallel group | tM6.0 (n=182)` | cell=`118 (63.4%)` -> 118/182 = 64.84%, reported 63.4% (diff -1.44 pp; reported % is lower than minimum possible).
- **PMC9972756** ([EuropePMC](https://europepmc.org/article/PMC/PMC9972756) | `NCT01872598`) — **Table 1** | row=`` | col=`Titrated masitinib 6.0 mg/kg/day parallel group | tM6.0 (n=182)` | cell=`123 (66.1%)` -> 123/182 = 67.58%, reported 66.1% (diff -1.48 pp; reported % is lower than minimum possible).
- **PMC10239917** ([EuropePMC](https://europepmc.org/article/PMC/PMC10239917) | `NCT04043364`) — **Table 3** | row=`Safety` | col=`PwD | n = 50 (61.0%)` | cell=`31 (60.8%)` -> 31/50 = 62.00%, reported 60.8% (diff -1.20 pp; reported % is lower than minimum possible).
- **PMC9979490** ([EuropePMC](https://europepmc.org/article/PMC/PMC9979490) | `NCT04513106`) — **Table 4** | row=`Male` | col=`Control (n = 18)` | cell=`9 (37.5%)` -> 9/18 = 50.00%, reported 37.5% (diff -12.50 pp; reported % is lower than minimum possible).
- **PMC9979490** ([EuropePMC](https://europepmc.org/article/PMC/PMC9979490) | `NCT04513106`) — **Table 4** | row=`Female` | col=`Control (n = 18)` | cell=`9 (37.5%)` -> 9/18 = 50.00%, reported 37.5% (diff -12.50 pp; reported % is lower than minimum possible).
- **PMC9433972** ([EuropePMC](https://europepmc.org/article/PMC/PMC9433972) | `NCT04043364`) — **Table 1** | row=`Missing, n (%)` | col=`Total sample (n = 63)` | cell=`7(9.5)` -> 7/63 = 11.11%, reported 9.5% (diff -1.61 pp; reported % is lower than minimum possible).
- **PMC4431827** ([EuropePMC](https://europepmc.org/article/PMC/PMC4431827) | `NCT02262104`) — **Table 1** | row=`Psychiatric disease n (%)` | col=`Intervention n = 82` | cell=`16 (9.5)` -> 16/82 = 19.51%, reported 9.5% (diff -10.01 pp; reported % is lower than minimum possible).

### `pvalue_from_2x2_mismatch` (4 flags)
- **PMC9486160** ([EuropePMC](https://europepmc.org/article/PMC/PMC9486160) | `NCT03328676`) — **Table 1** | row=`Sedative` | col=`P value` | cell=`12/40 vs 10/20 | p=0.46` -> 2x2 table (12/40 vs 10/20) yields two-sided p in [0.1297, 0.2182] (Pearson/Yates/Fisher), irreconcilable with p=0.46.
- **PMC9486160** ([EuropePMC](https://europepmc.org/article/PMC/PMC9486160) | `NCT03328676`) — **Table 1** | row=`Other` | col=`P value` | cell=`31/40 vs 20/20 | p=0.47` -> 2x2 table (31/40 vs 20/20) yields two-sided p in [0.0214, 0.0552] (Pearson/Yates/Fisher), irreconcilable with p=0.47.
- **PMC9486160** ([EuropePMC](https://europepmc.org/article/PMC/PMC9486160) | `NCT03328676`) — **Table 3** | row=`Weakness` | col=`P` | cell=`8/37 vs 5/20 | p=0.54` -> 2x2 table (8/37 vs 5/20) yields two-sided p in [0.7538, 1.0000] (Pearson/Yates/Fisher), irreconcilable with p=0.54.
- **PMC9486160** ([EuropePMC](https://europepmc.org/article/PMC/PMC9486160) | `NCT03328676`) — **Table 3** | row=`Red/Irritated eyes` | col=`P` | cell=`2/37 vs 1/20 | p=0.61` -> 2x2 table (2/37 vs 1/20) yields two-sided p in [0.9478, 1.0000] (Pearson/Yates/Fisher), irreconcilable with p=0.61.

### `sbp_dbp_inverted` (3 flags)
- **PMC7489025** ([EuropePMC](https://europepmc.org/article/PMC/PMC7489025) | `NCT01453569`) — **Table 1** | row=`Systolic blood pressure (mmHg) vs Diastolic blood pressure (mmHg)` | col=`Placebo (N = 83)` | cell=`SBP=76.0, DBP=126.0` -> Physiological inversion: reported Systolic BP (76.0) < Diastolic BP (126.0) — rows likely swapped.
- **PMC7489025** ([EuropePMC](https://europepmc.org/article/PMC/PMC7489025) | `NCT01453569`) — **Table 1** | row=`Systolic blood pressure (mmHg) vs Diastolic blood pressure (mmHg)` | col=`600 mg (N = 76)` | cell=`SBP=78.0, DBP=124.0` -> Physiological inversion: reported Systolic BP (78.0) < Diastolic BP (124.0) — rows likely swapped.
- **PMC7489025** ([EuropePMC](https://europepmc.org/article/PMC/PMC7489025) | `NCT01453569`) — **Table 1** | row=`Systolic blood pressure (mmHg) vs Diastolic blood pressure (mmHg)` | col=`900 mg (N = 83)` | cell=`SBP=76.0, DBP=126.0` -> Physiological inversion: reported Systolic BP (76.0) < Diastolic BP (126.0) — rows likely swapped.

### `statcheck_p_mismatch` (5 flags)
- **PMC11674981** ([EuropePMC](https://europepmc.org/article/PMC/PMC11674981) | `NCT05232526`) — **Full Text** | row=`Inline chi2-test` | col=`Full Text` | cell=`χ2(2, N = 160) = 1.27, p = 0.28` -> Reported p=0.28, recalculated two-tailed p=0.5299 (diff=0.2499).
- **PMC11674981** ([EuropePMC](https://europepmc.org/article/PMC/PMC11674981) | `NCT05232526`) — **Full Text** | row=`Inline chi2-test` | col=`Full Text` | cell=`χ2(2, N = 160) = 0.19,p = 0.82` -> Reported p=0.82, recalculated two-tailed p=0.9094 (diff=0.0894).
- **PMC11674981** ([EuropePMC](https://europepmc.org/article/PMC/PMC11674981) | `NCT05232526`) — **Full Text** | row=`Inline chi2-test` | col=`Full Text` | cell=`χ2(2, N = 160) = 0.14, p = 0.86` -> Reported p=0.86, recalculated two-tailed p=0.9324 (diff=0.0724).
- **PMC11674981** ([EuropePMC](https://europepmc.org/article/PMC/PMC11674981) | `NCT05232526`) — **Full Text** | row=`Inline chi2-test` | col=`Full Text` | cell=`χ2(2, N = 160) = 2.87, p = 0.06` -> Reported p=0.06, recalculated two-tailed p=0.2381 (diff=0.1781).
- **PMC11674981** ([EuropePMC](https://europepmc.org/article/PMC/PMC11674981) | `NCT05232526`) — **Full Text** | row=`Inline chi2-test` | col=`Full Text` | cell=`χ2(2, N = 160) = 2.37, p = 0.09` -> Reported p=0.09, recalculated two-tailed p=0.3057 (diff=0.2157).

### `total_arm_sum_mismatch` (7 flags)
- **PMC10976912** ([EuropePMC](https://europepmc.org/article/PMC/PMC10976912) | `NCT04043364`) — **Table 1** | row=`Child` | col=`Total (N = 225)` | cell=`Total=3 vs Arms=1 + 1 (2)` -> Arm counts sum to 2, which disagrees with reported Total 3.
- **PMC8527762** ([EuropePMC](https://europepmc.org/article/PMC/PMC8527762) | `NCT01892579`) — **Table 1** | row=`≤High school` | col=`Total(n = 250)` | cell=`Total=115 vs Arms=25 + 21 (46)` -> Arm counts sum to 46, which disagrees with reported Total 115.
- **PMC8527762** ([EuropePMC](https://europepmc.org/article/PMC/PMC8527762) | `NCT01892579`) — **Table 1** | row=`Some college` | col=`Total(n = 250)` | cell=`Total=44 vs Arms=45 + 41 (86)` -> Arm counts sum to 86, which disagrees with reported Total 44.
- **PMC8527762** ([EuropePMC](https://europepmc.org/article/PMC/PMC8527762) | `NCT01892579`) — **Table 1** | row=`≥College` | col=`Total(n = 250)` | cell=`Total=90 vs Arms=55 + 62 (117)` -> Arm counts sum to 117, which disagrees with reported Total 90.
- **PMC8527762** ([EuropePMC](https://europepmc.org/article/PMC/PMC8527762) | `NCT01892579`) — **Table 1** | row=`≤High school` | col=`Total(n = 250)` | cell=`Total=46 vs Arms=58 + 57 (115)` -> Arm counts sum to 115, which disagrees with reported Total 46.
- **PMC8527762** ([EuropePMC](https://europepmc.org/article/PMC/PMC8527762) | `NCT01892579`) — **Table 1** | row=`Some college` | col=`Total(n = 250)` | cell=`Total=86 vs Arms=24 + 20 (44)` -> Arm counts sum to 44, which disagrees with reported Total 86.
- **PMC8527762** ([EuropePMC](https://europepmc.org/article/PMC/PMC8527762) | `NCT01892579`) — **Table 1** | row=`≥College` | col=`Total(n = 250)` | cell=`Total=117 vs Arms=44 + 46 (90)` -> Arm counts sum to 90, which disagrees with reported Total 117.

### `total_sd_impossible` (1 flags)
- **PMC8442311** ([EuropePMC](https://europepmc.org/article/PMC/PMC8442311) | `NCT04043364`) — **Table 2** | row=`PADL scored` | col=`Total population n = 276` | cell=`Total=10.3 ± 3.3 | Technology | No n = 74 (26.5)=8.6±0.4, Technology | Yes n = 202 (73.5)=11.0±0.2` -> Reported Total SD (3.3) violates pooled ANOVA Law of Total Variance: exact pooled SD lies in [1.002, 1.197].

## `SOFT_CHECK` Summary (Sample up to 25)

### `baseline_carlisle_stouffer_extreme` (1 flags)
- **PMC12687098** (Table 1, `16 baseline continuous variables`): Combined Carlisle-Stouffer baseline check across 16 independent continuous rows shows unusually close baseline similarity (p_comb=1); could reflect stratified/minimized randomization, correlated outcomes, SD-vs-SE confusion, or baseline data-entry errors.

### `grim_integer_scale` (2 flags)
- **PMC7017567** (Table 2, `MMSE, mean (SD)`): Mean 1.32 is inconsistent with integer scale & N=46 (could reflect imputed/ITT mean or completer sub-N).
- **PMC11674981** (Table 1, `MMSE`): Mean 23.41 is inconsistent with integer scale & N=53 (could reflect imputed/ITT mean or completer sub-N).

### `grimmer_impossible_sd` (2 flags)
- **PMC4506459** (Table 1, `Occupational disruptiveness (NPI-NH)`): GRIMMER check: mean=2.67, SD=1.61 cannot arise from any 6 integer scale values (could reflect missing data, imputed ITT scores, or a reporting typo).
- **PMC4506459** (Table 1, `Occupational disruptiveness (NPI-NH)`): GRIMMER check: mean=3.00, SD=1.49 cannot arise from any 7 integer scale values (could reflect missing data, imputed ITT scores, or a reporting typo).

### `n_pct_mismatch_rounding` (151 flags)
- **PMC13006054** (Table 1, `Senior high school`): 23/80 = 28.75%, reported 29.1% (diff 0.35 pp).
- **PMC13006054** (Table 1, `Senior high school`): 14/80 = 17.50%, reported 17.4% (diff 0.10 pp).
- **PMC13006054** (Table 1, `University or higher`): 51/80 = 63.75%, reported 64.6% (diff 0.85 pp).
- **PMC12556587** (Table 1, `Lower secondary school`): 161/391 = 41.18%, reported 40.2% (diff 0.98 pp).
- **PMC12556587** (Table 1, `Lower secondary school`): 85/213 = 39.91%, reported 39.7% (diff 0.21 pp).
- **PMC12556587** (Table 1, `Upper secondary school`): 129/213 = 60.56%, reported 60.3% (diff 0.26 pp).
- **PMC12556587** (Table 1, `Advanced vocational school`): 54/391 = 13.81%, reported 13.5% (diff 0.31 pp).
- **PMC12556587** (Table 1, `Advanced vocational school`): 21/178 = 11.80%, reported 11.2% (diff 0.60 pp).
- **PMC12556587** (Table 1, `Non‐university tertiary institution`): 31/391 = 7.93%, reported 7.7% (diff 0.23 pp).
- **PMC12556587** (Table 1, `Non‐university tertiary institution`): 12/178 = 6.74%, reported 6.4% (diff 0.34 pp).
- **PMC12556587** (Table 1, `University`): 54/391 = 13.81%, reported 13.5% (diff 0.31 pp).
- **PMC12556587** (Table 1, `University`): 28/213 = 13.15%, reported 12.9% (diff 0.25 pp).
- **PMC12556587** (Table 1, `University`): 26/178 = 14.61%, reported 14.1% (diff 0.51 pp).
- **PMC13123222** (Table 1, `Females, N (%)`): 166/232 = 71.55%, reported 71.0% (diff 0.55 pp).
- **PMC12231701** (Table 1, `Female`): 11/19 = 57.89%, reported 58.8% (diff 0.91 pp).
- *...and 136 more.*

### `possible_missing_data_or_pct_mismatch` (94 flags)
- **PMC13006054** (Table 1, `Married`): 31/80 = 38.75%, reported 46.3% (diff +7.55 pp; may reflect missing-data denominator N_valid < 80).
- **PMC13006054** (Table 1, `Single (never married)`): 34/80 = 42.50%, reported 54.0% (diff +11.50 pp; may reflect missing-data denominator N_valid < 80).
- **PMC11667912** (Table 1, `Current smoking, no`): 29/35 = 82.86%, reported 87.9% (diff +5.04 pp; may reflect missing-data denominator N_valid < 35).
- **PMC11667912** (Table 1, `Current smoking, no`): 30/35 = 85.71%, reported 96.8% (diff +11.09 pp; may reflect missing-data denominator N_valid < 35).
- **PMC11667912** (Table 1, `Type II diabetes, yes`): 6/35 = 17.14%, reported 19.4% (diff +2.26 pp; may reflect missing-data denominator N_valid < 35).
- **PMC11138035** (Table 1, `Sweden`): 12/30 = 40.00%, reported 44.0% (diff +4.00 pp; may reflect missing-data denominator N_valid < 30).
- **PMC11221015** (Table 1, `Sex female, n (%)`): 14/30 = 46.67%, reported 47.7% (diff +1.03 pp; may reflect missing-data denominator N_valid < 30).
- **PMC9269742** (Table 1, `Sub/Urban Resident`): 58/61 = 95.08%, reported 97.0% (diff +1.92 pp; may reflect missing-data denominator N_valid < 61).
- **PMC9269742** (Table 1, `Sub/Urban Resident`): 21/23 = 91.30%, reported 95.0% (diff +3.70 pp; may reflect missing-data denominator N_valid < 23).
- **PMC8527762** (Table 1, `White`): 79/126 = 62.70%, reported 63.71% (diff +1.01 pp; may reflect missing-data denominator N_valid < 126).
- **PMC8527762** (Table 1, `White`): 76/126 = 60.32%, reported 61.79% (diff +1.47 pp; may reflect missing-data denominator N_valid < 126).
- **PMC8527762** (Table 1, `White`): 145/250 = 58.00%, reported 59.18% (diff +1.18 pp; may reflect missing-data denominator N_valid < 250).
- **PMC9979490** (Table 4, `Yes`): 12/18 = 66.67%, reported 70.6% (diff +3.93 pp; may reflect missing-data denominator N_valid < 18).
- **PMC9979490** (Table 4, `No`): 5/18 = 27.78%, reported 29.4% (diff +1.62 pp; may reflect missing-data denominator N_valid < 18).
- **PMC8317398** (Table 3, `6`): 24/36 = 66.67%, reported 68.6% (diff +1.93 pp; may reflect missing-data denominator N_valid < 36).
- *...and 79 more.*

### `pvalue_from_2x2_mismatch_minor` (10 flags)
- **PMC9486160** (Table 1, `Renal`): 2x2 p in [0.4642, 0.8548] vs reported p=> 0.99.
- **PMC9486160** (Table 1, `Antihypertensive`): 2x2 p in [0.5820, 0.7836] vs reported p=0.85.
- **PMC9486160** (Table 1, `Antidepressant`): 2x2 p in [0.2002, 0.3142] vs reported p=0.14.
- **PMC9486160** (Table 3, `Dry mouth`): 2x2 p in [0.2765, 0.4695] vs reported p=0.17.
- **PMC9486160** (Table 3, `Confusion and disorientation`): 2x2 p in [0.2416, 0.3744] vs reported p=0.18.
- **PMC9486160** (Table 3, `Fear`): 2x2 p in [0.4099, 0.6286] vs reported p=0.34.
- **PMC9486160** (Table 3, `Restlessness`): 2x2 p in [0.5300, 0.7455] vs reported p=0.39.
- **PMC9486160** (Table 3, `Blurred vision`): 2x2 p in [0.4592, 0.8029] vs reported p=0.41.
- **PMC9486160** (Table 3, `Dizziness`): 2x2 p in [0.5190, 0.8062] vs reported p=0.47.
- **PMC9486160** (Table 3, `Headaches`): 2x2 p in [0.8096, 1.0000] vs reported p=0.66.

### `pvalue_from_mean_sd_mismatch_minor` (7 flags)
- **PMC13123222** (Table 1, `Age, mean (SD)`): Summary t-test p in [0.0269, 0.0461] vs reported p=0.227 (could reflect unstated missing data or non-parametric test).
- **PMC13123222** (Table 1, `NPI-NH total score (Mean, SD)`): Summary t-test p in [0.4738, 0.5315] vs reported p=0.968 (could reflect unstated missing data or non-parametric test).
- **PMC9486160** (Table 1, `Years since diagnosis, mean ± SD`): Summary t-test p in [0.1737, 0.2098] vs reported p=0.27 (could reflect unstated missing data or non-parametric test).
- **PMC9979490** (Table 4, `Montreal Cognitive Assessment score^`): Summary t-test p in [0.2046, 0.2658] vs reported p=.067 (could reflect unstated covariate adjustment or subgroup N).
- **PMC5946471** (Table 1, `Age, Mean ± S.D.`): Summary t-test p in [0.1572, 0.1875] vs reported p=0.102 (could reflect unstated covariate adjustment or subgroup N).
- **PMC5946471** (Table 1, `MMSE (0–30),Mean ± S.D.`): Summary t-test p in [0.1593, 0.1943] vs reported p=0.091 (could reflect unstated covariate adjustment or subgroup N).
- **PMC8277089** (Table 2, `Age (y)`): Summary t-test p in [0.9115, 0.9294] vs reported p=.85 (could reflect unstated covariate adjustment or subgroup N).

### `total_sd_mismatch_minor` (3 flags)
- **PMC12687098** (Table 1, `ADAS-Cog-13 score`): Reported Total SD (5.4) slightly outside pooled SD interval [4.932, 5.033].
- **PMC8442311** (Table 2, `Cg age (years)`): Reported Total SD (12.4) slightly outside pooled SD interval [11.643, 11.796].
- **PMC4481070** (Table 2, `ADCS-ADL`): Reported Total SD (13.76) slightly outside pooled SD interval [13.171, 13.185].

### `total_weighted_mean_mismatch` (1 flags)
- **PMC11881633** (Table 2, `RUD‐Supervision hours/months`): Reported Total mean (94.4) differs from N-weighted mean (96.27); may reflect item missingness.

## `REGISTRY_FLAG` Summary

### `completed_without_posted_results` (63 flags)
- **PMC13546512** (`NCT06179667` | BMC geriatrics 2026): Trial marked COMPLETED (primary completion 2025-06-20, >12 months ago) with hasResults=False on ClinicalTrials.gov.
- **PMC13501581** (`NCT02236416` | Frontiers in aging 2026): Trial marked COMPLETED (primary completion 2020-07, >12 months ago) with hasResults=False on ClinicalTrials.gov.
- **PMC13581808** (`NCT06506487` | Frontiers in public health 2026): Trial marked COMPLETED (primary completion 2025-12-31, >12 months ago) with hasResults=False on ClinicalTrials.gov.
- **PMC13641323** (`NCT04769024` | JMIR formative research 2026): Trial marked COMPLETED (primary completion 2024-03-04, >12 months ago) with hasResults=False on ClinicalTrials.gov.
- **PMC12687098** (`NCT05643326` | JAMA network open 2025): Trial marked COMPLETED (primary completion 2024-10-15, >12 months ago) with hasResults=False on ClinicalTrials.gov.
- **PMC13006054** (`NCT06072274` | Innovation in aging 2026): Trial marked COMPLETED (primary completion 2024-03-16, >12 months ago) with hasResults=False on ClinicalTrials.gov.
- **PMC13071408** (`NCT05186090` | Age and ageing 2026): Trial marked COMPLETED (primary completion 2022-12-11, >12 months ago) with hasResults=False on ClinicalTrials.gov.
- **PMC12556587** (`NCT04741932` | Alzheimer's & dementia : the journal of the Alzheimer's Association 2025): Trial marked COMPLETED (primary completion 2023-08-31, >12 months ago) with hasResults=False on ClinicalTrials.gov.
- **PMC12349711** (`NCT04628702` | PloS one 2025): Trial marked COMPLETED (primary completion 2022-07-01, >12 months ago) with hasResults=False on ClinicalTrials.gov.
- **PMC12465570** (`NCT04555941` | Journal of neuroengineering and rehabilitation 2025): Trial marked COMPLETED (primary completion 2022-01-31, >12 months ago) with hasResults=False on ClinicalTrials.gov.
- **PMC12121370** (`NCT05784298` | Frontiers in neurology 2025): Trial marked COMPLETED (primary completion 2023-09-28, >12 months ago) with hasResults=False on ClinicalTrials.gov.
- **PMC12149738** (`NCT01463813` | The journals of gerontology. Series A, Biological sciences and medical sciences 2025): Trial marked COMPLETED (primary completion 2018-10, >12 months ago) with hasResults=False on ClinicalTrials.gov.
- **PMC11888014** (`NCT06717971` | Journal of medical Internet research 2025): Trial marked COMPLETED (primary completion 2024-06-18, >12 months ago) with hasResults=False on ClinicalTrials.gov.
- **PMC11667912** (`NCT03673722` | BMC medicine 2024): Trial marked COMPLETED (primary completion 2021-02-26, >12 months ago) with hasResults=False on ClinicalTrials.gov.
- **PMC11441324** (`NCT04809545` | Innovation in aging 2024): Trial marked COMPLETED (primary completion 2022-06-30, >12 months ago) with hasResults=False on ClinicalTrials.gov.
- **PMC11186782** (`NCT03069014` | Nature medicine 2024): Trial marked COMPLETED (primary completion 2020-06-08, >12 months ago) with hasResults=False on ClinicalTrials.gov.
- **PMC10898038** (`NCT06163716` | Alzheimer's research & therapy 2024): Trial marked COMPLETED (primary completion 2020-03-01, >12 months ago) with hasResults=False on ClinicalTrials.gov.
- **PMC11046341** (`NCT05172687` | JAMA network open 2024): Trial marked COMPLETED (primary completion 2018-12-31, >12 months ago) with hasResults=False on ClinicalTrials.gov.
- **PMC11138035** (`NCT03249688` | Alzheimer's research & therapy 2024): Trial marked COMPLETED (primary completion 2019-12-23, >12 months ago) with hasResults=False on ClinicalTrials.gov.
- **PMC9879258** (`NCT04044131` | Translational neurodegeneration 2023): Trial marked COMPLETED (primary completion 2021-03-15, >12 months ago) with hasResults=False on ClinicalTrials.gov.
- **PMC9486160** (`NCT03328676` | Frontiers in medicine 2022): Trial marked COMPLETED (primary completion 2019-08-18, >12 months ago) with hasResults=False on ClinicalTrials.gov.
- **PMC11221015** (`NCT03249688` | Alzheimer's research & therapy 2024): Trial marked COMPLETED (primary completion 2019-12-23, >12 months ago) with hasResults=False on ClinicalTrials.gov.
- **PMC9972756** (`NCT01872598` | Alzheimer's research & therapy 2023): Trial marked COMPLETED (primary completion 2020-12, >12 months ago) with hasResults=False on ClinicalTrials.gov.
- **PMC9531625** (`NCT05168098` | Frontiers in psychology 2022): Trial marked COMPLETED (primary completion 2020-08-31, >12 months ago) with hasResults=False on ClinicalTrials.gov.
- **PMC8527762** (`NCT01892579` | BMC geriatrics 2021): Trial marked COMPLETED (primary completion 2017-08-23, >12 months ago) with hasResults=False on ClinicalTrials.gov.
- *...and 38 more.*

### `enrollment_mismatch` (38 flags)
- **PMC13006054** (`NCT06072274` | Innovation in aging 2026): Registry enrollment (227) differs >25% from paper Table 1 N (160); could reflect sub-study, multi-cohort trial, or drop-out/early stop.
- **PMC12121370** (`NCT05784298` | Frontiers in neurology 2025): Registry enrollment (27) differs >25% from paper Table 1 N (14); could reflect sub-study, multi-cohort trial, or drop-out/early stop.
- **PMC12089073** (`NCT05108922` | Alzheimer's & dementia : the journal of the Alzheimer's Association 2025): Registry enrollment (148) differs >25% from paper Table 1 N (71); could reflect sub-study, multi-cohort trial, or drop-out/early stop.
- **PMC10598907** (`NCT05744011` | BMC geriatrics 2023): Registry enrollment (124) differs >25% from paper Table 1 N (31); could reflect sub-study, multi-cohort trial, or drop-out/early stop.
- **PMC11448378** (`NCT01144338` | Alzheimer's research & therapy 2024): Registry enrollment (14752) differs >25% from paper Table 1 N (3973); could reflect sub-study, multi-cohort trial, or drop-out/early stop.
- **PMC11046341** (`NCT05172687` | JAMA network open 2024): Registry enrollment (336460) differs >25% from paper Table 1 N (48530); could reflect sub-study, multi-cohort trial, or drop-out/early stop.
- **PMC11895359** (`NCT03061474` | Alzheimer's research & therapy 2025): Registry enrollment (46) differs >25% from paper Table 1 N (19); could reflect sub-study, multi-cohort trial, or drop-out/early stop.
- **PMC9513684** (`NCT02521558` | JMIR formative research 2022): Registry enrollment (30) differs >25% from paper Table 1 N (19); could reflect sub-study, multi-cohort trial, or drop-out/early stop.
- **PMC11325727** (`NCT04321889` | Frontiers in pharmacology 2024): Registry enrollment (134) differs >25% from paper Table 1 N (30); could reflect sub-study, multi-cohort trial, or drop-out/early stop.
- **PMC9879258** (`NCT04044131` | Translational neurodegeneration 2023): Registry enrollment (120) differs >25% from paper Table 1 N (69); could reflect sub-study, multi-cohort trial, or drop-out/early stop.
- **PMC9972756** (`NCT01872598` | Alzheimer's research & therapy 2023): Registry enrollment (721) differs >25% from paper Table 1 N (182); could reflect sub-study, multi-cohort trial, or drop-out/early stop.
- **PMC10724064** (`NCT03352557` | Nature aging 2023): Registry enrollment (654) differs >25% from paper Table 1 N (116); could reflect sub-study, multi-cohort trial, or drop-out/early stop.
- **PMC9531625** (`NCT05168098` | Frontiers in psychology 2022): Registry enrollment (28) differs >25% from paper Table 1 N (56); could reflect sub-study, multi-cohort trial, or drop-out/early stop.
- **PMC10666448** (`NCT05787028` | BMC medicine 2023): Registry enrollment (70) differs >25% from paper Table 1 N (26); could reflect sub-study, multi-cohort trial, or drop-out/early stop.
- **PMC8887647** (`NCT04104568` | BMC geriatrics 2022): Registry enrollment (184) differs >25% from paper Table 1 N (43); could reflect sub-study, multi-cohort trial, or drop-out/early stop.
- **PMC9433972** (`NCT04043364` | Frontiers in psychiatry 2022): Registry enrollment (280) differs >25% from paper Table 1 N (63); could reflect sub-study, multi-cohort trial, or drop-out/early stop.
- **PMC8211849** (`NCT04009629` | Scientific reports 2021): Registry enrollment (61) differs >25% from paper Table 1 N (16); could reflect sub-study, multi-cohort trial, or drop-out/early stop.
- **PMC9768996** (`NCT01767311` | Alzheimer's research & therapy 2022): Registry enrollment (856) differs >25% from paper Table 1 N (332); could reflect sub-study, multi-cohort trial, or drop-out/early stop.
- **PMC12481106** (`NCT04445831` | EBioMedicine 2025): Registry enrollment (57) differs >25% from paper Table 1 N (41); could reflect sub-study, multi-cohort trial, or drop-out/early stop.
- **PMC12184016** (`NCT04314934` | The journal of prevention of Alzheimer's disease 2025): Registry enrollment (300) differs >25% from paper Table 1 N (760); could reflect sub-study, multi-cohort trial, or drop-out/early stop.
- **PMC13403223** (`NCT03672201` | Alzheimer's & dementia : the journal of the Alzheimer's Association 2026): Registry enrollment (187) differs >25% from paper Table 1 N (93); could reflect sub-study, multi-cohort trial, or drop-out/early stop.
- **PMC12029112** (`NCT05203523` | Medicina (Kaunas, Lithuania) 2025): Registry enrollment (73) differs >25% from paper Table 1 N (42); could reflect sub-study, multi-cohort trial, or drop-out/early stop.
- **PMC12268216** (`NCT05565170` | JMIR aging 2025): Registry enrollment (156) differs >25% from paper Table 1 N (66); could reflect sub-study, multi-cohort trial, or drop-out/early stop.
- **PMC7137681** (`NCT01569997` | JAMA network open 2020): Registry enrollment (1428) differs >25% from paper Table 1 N (64); could reflect sub-study, multi-cohort trial, or drop-out/early stop.
- **PMC5946471** (`NCT02420535` | BMC geriatrics 2018): Registry enrollment (114) differs >25% from paper Table 1 N (57); could reflect sub-study, multi-cohort trial, or drop-out/early stop.
- *...and 13 more.*

### `registry_status_unknown` (15 flags)
- **PMC13451873** (`NCT03325699` | Journal of medical Internet research 2026): ClinicalTrials.gov status is UNKNOWN (primary completion '2019-10-01', hasResults=False) despite published paper.
- **PMC12231701** (`NCT06096090` | Alzheimer's research & therapy 2025): ClinicalTrials.gov status is UNKNOWN (primary completion '2025-12-30', hasResults=False) despite published paper.
- **PMC11074813** (`NCT04260724` | JAMA network open 2024): ClinicalTrials.gov status is UNKNOWN (primary completion '2021-02-07', hasResults=False) despite published paper.
- **PMC12823385** (`NCT01843075` | Nature medicine 2026): ClinicalTrials.gov status is UNKNOWN (primary completion '2019-12', hasResults=False) despite published paper.
- **PMC11881633** (`NCT04043364` | Alzheimer's & dementia : the journal of the Alzheimer's Association 2025): ClinicalTrials.gov status is UNKNOWN (primary completion '2022-06-10', hasResults=False) despite published paper.
- **PMC10598907** (`NCT05744011` | BMC geriatrics 2023): ClinicalTrials.gov status is UNKNOWN (primary completion '2023-06-16', hasResults=False) despite published paper.
- **PMC11325727** (`NCT04321889` | Frontiers in pharmacology 2024): ClinicalTrials.gov status is UNKNOWN (primary completion '2020-12-10', hasResults=False) despite published paper.
- **PMC10976912** (`NCT04043364` | Innovation in aging 2024): ClinicalTrials.gov status is UNKNOWN (primary completion '2022-06-10', hasResults=False) despite published paper.
- **PMC10239917** (`NCT04043364` | Frontiers in aging neuroscience 2023): ClinicalTrials.gov status is UNKNOWN (primary completion '2022-06-10', hasResults=False) despite published paper.
- **PMC9433972** (`NCT04043364` | Frontiers in psychiatry 2022): ClinicalTrials.gov status is UNKNOWN (primary completion '2022-06-10', hasResults=False) despite published paper.
- **PMC8442311** (`NCT04043364` | BMC medical informatics and decision making 2021): ClinicalTrials.gov status is UNKNOWN (primary completion '2022-06-10', hasResults=False) despite published paper.
- **PMC11870990** (`NCT04495686` | Aging clinical and experimental research 2025): ClinicalTrials.gov status is UNKNOWN (primary completion '2025-09', hasResults=False) despite published paper.
- **PMC8524211** (`NCT03615027` | BMC geriatrics 2021): ClinicalTrials.gov status is UNKNOWN (primary completion '2019-09-30', hasResults=False) despite published paper.
- **PMC12714390** (`NCT05242614` | The Gerontologist 2025): ClinicalTrials.gov status is UNKNOWN (primary completion '2023-10-01', hasResults=False) despite published paper.
- **PMC11674981** (`NCT05232526` | Brain sciences 2024): ClinicalTrials.gov status is UNKNOWN (primary completion '2024-06-01', hasResults=False) despite published paper.
