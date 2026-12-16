# Cross-Medicine Phase 3 CC-BY RCT Audit Report (2024–2026)

- **Corpus Size:** 73 completed `CC-BY`/`CC0` RCT results papers (229 extracted JATS XML tables)
- **Papers with `>= 1` HARD_ERROR:** 7/73
- **Papers with `>= 1` REGISTRY_FLAG:** 45/73
- **Severity Totals:** {'REGISTRY_FLAG': 56, 'SOFT_CHECK': 126, 'HARD_ERROR': 57}

## Breakdown by Check Rule

| Severity | Check ID | Count |
| :--- | :--- | ---: |
| HARD_ERROR | `n_pct_mismatch` | 52 |
| HARD_ERROR | `total_arm_sum_mismatch` | 3 |
| HARD_ERROR | `subgroup_overflow` | 1 |
| HARD_ERROR | `estimate_outside_ci` | 1 |
| REGISTRY_FLAG | `enrollment_mismatch` | 30 |
| REGISTRY_FLAG | `completed_without_posted_results` | 18 |
| REGISTRY_FLAG | `registry_status_unknown` | 8 |
| SOFT_CHECK | `possible_missing_data_or_pct_mismatch` | 80 |
| SOFT_CHECK | `n_pct_mismatch_rounding` | 45 |
| SOFT_CHECK | `baseline_carlisle_stouffer_extreme` | 1 |

## All `HARD_ERROR` Findings (For Calibration & Verification)

### `estimate_outside_ci` (1 flags)
- **PMC13540314** ([EuropePMC](https://europepmc.org/article/PMC/PMC13540314) | `NCT02009747`) — **Table 1** | row=`Median follow‐up—months (95% CI)` | col=`hATG+CsA + EPAG (Arm B) (N = 96)` | cell=`23 (23.9–24.1)` -> Point estimate 23.0 lies outside its reported CI [23.9, 24.1].

### `n_pct_mismatch` (52 flags)
- **PMC13634175** ([EuropePMC](https://europepmc.org/article/PMC/PMC13634175) | `NCT04009317`) — **Table 2** | row=`Women` | col=`Subgroup 3 (N = 71)` | cell=`35 (47.30)` -> 35/71 = 49.30%, reported 47.3% (diff -2.00 pp; reported % is lower than minimum possible).
- **PMC13634175** ([EuropePMC](https://europepmc.org/article/PMC/PMC13634175) | `NCT04009317`) — **Table 2** | row=`Men` | col=`Subgroup 3 (N = 71)` | cell=`39 (52.7)` -> 39/71 = 54.93%, reported 52.7% (diff -2.23 pp; reported % is lower than minimum possible).
- **PMC13634175** ([EuropePMC](https://europepmc.org/article/PMC/PMC13634175) | `NCT04009317`) — **Table 2** | row=`No` | col=`Subgroup 3 (N = 71)` | cell=`52 (70.27)` -> 52/71 = 73.24%, reported 70.27% (diff -2.97 pp; reported % is lower than minimum possible).
- **PMC13634175** ([EuropePMC](https://europepmc.org/article/PMC/PMC13634175) | `NCT04009317`) — **Table 2** | row=`Yes` | col=`Subgroup 3 (N = 71)` | cell=`22 (29.73)` -> 22/71 = 30.99%, reported 29.73% (diff -1.26 pp; reported % is lower than minimum possible).
- **PMC13634175** ([EuropePMC](https://europepmc.org/article/PMC/PMC13634175) | `NCT04009317`) — **Table 2** | row=`No` | col=`Subgroup 3 (N = 71)` | cell=`56 (75.68)` -> 56/71 = 78.87%, reported 75.68% (diff -3.19 pp; reported % is lower than minimum possible).
- **PMC13634175** ([EuropePMC](https://europepmc.org/article/PMC/PMC13634175) | `NCT04009317`) — **Table 2** | row=`Yes` | col=`Subgroup 3 (N = 71)` | cell=`18 (24.32)` -> 18/71 = 25.35%, reported 24.32% (diff -1.03 pp; reported % is lower than minimum possible).
- **PMC13715975** ([EuropePMC](https://europepmc.org/article/PMC/PMC13715975) | `NCT04020341`) — **Table 2** | row=`Escherichia coli` | col=`Micro-ITT NTF-S Population | Gepotidacin (N = 628)` | cell=`573 (89)` -> 573/628 = 91.24%, reported 89.0% (diff -2.24 pp; reported % is lower than minimum possible).
- **PMC13715975** ([EuropePMC](https://europepmc.org/article/PMC/PMC13715975) | `NCT04020341`) — **Table 2** | row=`Escherichia coli` | col=`Micro-ITT NTF-S Population | Nitrofurantoin (N = 573)` | cell=`524 (90)` -> 524/573 = 91.45%, reported 90.0% (diff -1.45 pp; reported % is lower than minimum possible).
- **PMC13715975** ([EuropePMC](https://europepmc.org/article/PMC/PMC13715975) | `NCT04020341`) — **Table 2** | row=`Escherichia coli` | col=`Micro-ITT NTF-S Population | Total (N = 1201)` | cell=`1097 (90)` -> 1097/1201 = 91.34%, reported 90.0% (diff -1.34 pp; reported % is lower than minimum possible).
- **PMC13715975** ([EuropePMC](https://europepmc.org/article/PMC/PMC13715975) | `NCT04020341`) — **Table 2** | row=`Escherichia coli` | col=`Micro-ITT NTF-NS Population | Gepotidacin (N = 104)` | cell=`25 (20)` -> 25/104 = 24.04%, reported 20.0% (diff -4.04 pp; reported % is lower than minimum possible).
- **PMC13715975** ([EuropePMC](https://europepmc.org/article/PMC/PMC13715975) | `NCT04020341`) — **Table 2** | row=`Escherichia coli` | col=`Micro-ITT NTF-NS Population | Nitrofurantoin (N = 116)` | cell=`37 (27)` -> 37/116 = 31.90%, reported 27.0% (diff -4.90 pp; reported % is lower than minimum possible).
- **PMC13715975** ([EuropePMC](https://europepmc.org/article/PMC/PMC13715975) | `NCT04020341`) — **Table 2** | row=`Escherichia coli` | col=`Micro-ITT NTF-NS Population | Total (N = 220)` | cell=`62 (24)` -> 62/220 = 28.18%, reported 24.0% (diff -4.18 pp; reported % is lower than minimum possible).
- **PMC13715975** ([EuropePMC](https://europepmc.org/article/PMC/PMC13715975) | `NCT04020341`) — **Table 2** | row=`ESBL+` | col=`Micro-ITT NTF-NS Population | Gepotidacin (N = 104)` | cell=`10 (8)` -> 10/104 = 9.62%, reported 8.0% (diff -1.62 pp; reported % is lower than minimum possible).
- **PMC13715975** ([EuropePMC](https://europepmc.org/article/PMC/PMC13715975) | `NCT04020341`) — **Table 2** | row=`ESBL+` | col=`Micro-ITT NTF-NS Population | Nitrofurantoin (N = 116)` | cell=`11 (8)` -> 11/116 = 9.48%, reported 8.0% (diff -1.48 pp; reported % is lower than minimum possible).
- **PMC13715975** ([EuropePMC](https://europepmc.org/article/PMC/PMC13715975) | `NCT04020341`) — **Table 2** | row=`ESBL+` | col=`Micro-ITT NTF-NS Population | Total (N = 220)` | cell=`21 (8)` -> 21/220 = 9.55%, reported 8.0% (diff -1.55 pp; reported % is lower than minimum possible).
- **PMC13715975** ([EuropePMC](https://europepmc.org/article/PMC/PMC13715975) | `NCT04020341`) — **Table 2** | row=`FQ-R` | col=`Micro-ITT NTF-NS Population | Gepotidacin (N = 104)` | cell=`13 (11)` -> 13/104 = 12.50%, reported 11.0% (diff -1.50 pp; reported % is lower than minimum possible).
- **PMC13715975** ([EuropePMC](https://europepmc.org/article/PMC/PMC13715975) | `NCT04020341`) — **Table 2** | row=`FQ-R` | col=`Micro-ITT NTF-NS Population | Nitrofurantoin (N = 116)` | cell=`23 (17)` -> 23/116 = 19.83%, reported 17.0% (diff -2.83 pp; reported % is lower than minimum possible).
- **PMC13715975** ([EuropePMC](https://europepmc.org/article/PMC/PMC13715975) | `NCT04020341`) — **Table 2** | row=`FQ-R` | col=`Micro-ITT NTF-NS Population | Total (N = 220)` | cell=`36 (14)` -> 36/220 = 16.36%, reported 14.0% (diff -2.36 pp; reported % is lower than minimum possible).
- **PMC13715975** ([EuropePMC](https://europepmc.org/article/PMC/PMC13715975) | `NCT04020341`) — **Table 2** | row=`NTF-R` | col=`Micro-ITT NTF-NS Population | Total (N = 220)` | cell=`14 (5)` -> 14/220 = 6.36%, reported 5.0% (diff -1.36 pp; reported % is lower than minimum possible).
- **PMC13715975** ([EuropePMC](https://europepmc.org/article/PMC/PMC13715975) | `NCT04020341`) — **Table 2** | row=`SXT-R` | col=`Micro-ITT NTF-NS Population | Gepotidacin (N = 104)` | cell=`11 (9)` -> 11/104 = 10.58%, reported 9.0% (diff -1.58 pp; reported % is lower than minimum possible).
- **PMC13715975** ([EuropePMC](https://europepmc.org/article/PMC/PMC13715975) | `NCT04020341`) — **Table 2** | row=`SXT-R` | col=`Micro-ITT NTF-NS Population | Nitrofurantoin (N = 116)` | cell=`15 (11)` -> 15/116 = 12.93%, reported 11.0% (diff -1.93 pp; reported % is lower than minimum possible).
- **PMC13715975** ([EuropePMC](https://europepmc.org/article/PMC/PMC13715975) | `NCT04020341`) — **Table 2** | row=`SXT-R` | col=`Micro-ITT NTF-NS Population | Total (N = 220)` | cell=`26 (10)` -> 26/220 = 11.82%, reported 10.0% (diff -1.82 pp; reported % is lower than minimum possible).
- **PMC13715975** ([EuropePMC](https://europepmc.org/article/PMC/PMC13715975) | `NCT04020341`) — **Table 2** | row=`MDR` | col=`Micro-ITT NTF-NS Population | Gepotidacin (N = 104)` | cell=`14 (11)` -> 14/104 = 13.46%, reported 11.0% (diff -2.46 pp; reported % is lower than minimum possible).
- **PMC13715975** ([EuropePMC](https://europepmc.org/article/PMC/PMC13715975) | `NCT04020341`) — **Table 2** | row=`MDR` | col=`Micro-ITT NTF-NS Population | Nitrofurantoin (N = 116)` | cell=`21 (15)` -> 21/116 = 18.10%, reported 15.0% (diff -3.10 pp; reported % is lower than minimum possible).
- **PMC13715975** ([EuropePMC](https://europepmc.org/article/PMC/PMC13715975) | `NCT04020341`) — **Table 2** | row=`MDR` | col=`Micro-ITT NTF-NS Population | Total (N = 220)` | cell=`35 (13)` -> 35/220 = 15.91%, reported 13.0% (diff -2.91 pp; reported % is lower than minimum possible).
- **PMC13715975** ([EuropePMC](https://europepmc.org/article/PMC/PMC13715975) | `NCT04020341`) — **Table 2** | row=`Klebsiella pneumoniae` | col=`Micro-ITT NTF-NS Population | Gepotidacin (N = 104)` | cell=`41 (34)` -> 41/104 = 39.42%, reported 34.0% (diff -5.42 pp; reported % is lower than minimum possible).
- **PMC13715975** ([EuropePMC](https://europepmc.org/article/PMC/PMC13715975) | `NCT04020341`) — **Table 2** | row=`Klebsiella pneumoniae` | col=`Micro-ITT NTF-NS Population | Nitrofurantoin (N = 116)` | cell=`41 (29)` -> 41/116 = 35.34%, reported 29.0% (diff -6.34 pp; reported % is lower than minimum possible).
- **PMC13715975** ([EuropePMC](https://europepmc.org/article/PMC/PMC13715975) | `NCT04020341`) — **Table 2** | row=`Klebsiella pneumoniae` | col=`Micro-ITT NTF-NS Population | Total (N = 220)` | cell=`82 (31)` -> 82/220 = 37.27%, reported 31.0% (diff -6.27 pp; reported % is lower than minimum possible).
- **PMC13715975** ([EuropePMC](https://europepmc.org/article/PMC/PMC13715975) | `NCT04020341`) — **Table 2** | row=`ESBL+` | col=`Micro-ITT NTF-NS Population | Gepotidacin (N = 104)` | cell=`9 (7)` -> 9/104 = 8.65%, reported 7.0% (diff -1.65 pp; reported % is lower than minimum possible).
- **PMC13715975** ([EuropePMC](https://europepmc.org/article/PMC/PMC13715975) | `NCT04020341`) — **Table 2** | row=`NTF-R` | col=`Micro-ITT NTF-NS Population | Gepotidacin (N = 104)` | cell=`13 (11)` -> 13/104 = 12.50%, reported 11.0% (diff -1.50 pp; reported % is lower than minimum possible).
- **PMC13715975** ([EuropePMC](https://europepmc.org/article/PMC/PMC13715975) | `NCT04020341`) — **Table 2** | row=`NTF-R` | col=`Micro-ITT NTF-NS Population | Nitrofurantoin (N = 116)` | cell=`15 (11)` -> 15/116 = 12.93%, reported 11.0% (diff -1.93 pp; reported % is lower than minimum possible).
- **PMC13715975** ([EuropePMC](https://europepmc.org/article/PMC/PMC13715975) | `NCT04020341`) — **Table 2** | row=`NTF-R` | col=`Micro-ITT NTF-NS Population | Total (N = 220)` | cell=`28 (11)` -> 28/220 = 12.73%, reported 11.0% (diff -1.73 pp; reported % is lower than minimum possible).
- **PMC13715975** ([EuropePMC](https://europepmc.org/article/PMC/PMC13715975) | `NCT04020341`) — **Table 2** | row=`SXT-R` | col=`Micro-ITT NTF-NS Population | Gepotidacin (N = 104)` | cell=`9 (7)` -> 9/104 = 8.65%, reported 7.0% (diff -1.65 pp; reported % is lower than minimum possible).
- **PMC13715975** ([EuropePMC](https://europepmc.org/article/PMC/PMC13715975) | `NCT04020341`) — **Table 2** | row=`SXT-R` | col=`Micro-ITT NTF-NS Population | Nitrofurantoin (N = 116)` | cell=`10 (7)` -> 10/116 = 8.62%, reported 7.0% (diff -1.62 pp; reported % is lower than minimum possible).
- **PMC13715975** ([EuropePMC](https://europepmc.org/article/PMC/PMC13715975) | `NCT04020341`) — **Table 2** | row=`SXT-R` | col=`Micro-ITT NTF-NS Population | Total (N = 220)` | cell=`19 (7)` -> 19/220 = 8.64%, reported 7.0% (diff -1.64 pp; reported % is lower than minimum possible).
- **PMC13715975** ([EuropePMC](https://europepmc.org/article/PMC/PMC13715975) | `NCT04020341`) — **Table 2** | row=`MDR` | col=`Micro-ITT NTF-NS Population | Gepotidacin (N = 104)` | cell=`11 (9)` -> 11/104 = 10.58%, reported 9.0% (diff -1.58 pp; reported % is lower than minimum possible).
- **PMC13715975** ([EuropePMC](https://europepmc.org/article/PMC/PMC13715975) | `NCT04020341`) — **Table 2** | row=`MDR` | col=`Micro-ITT NTF-NS Population | Nitrofurantoin (N = 116)` | cell=`9 (6)` -> 9/116 = 7.76%, reported 6.0% (diff -1.76 pp; reported % is lower than minimum possible).
- **PMC13715975** ([EuropePMC](https://europepmc.org/article/PMC/PMC13715975) | `NCT04020341`) — **Table 2** | row=`MDR` | col=`Micro-ITT NTF-NS Population | Total (N = 220)` | cell=`20 (8)` -> 20/220 = 9.09%, reported 8.0% (diff -1.09 pp; reported % is lower than minimum possible).
- **PMC13715975** ([EuropePMC](https://europepmc.org/article/PMC/PMC13715975) | `NCT04020341`) — **Table 2** | row=`Proteus mirabilis` | col=`Micro-ITT NTF-NS Population | Gepotidacin (N = 104)` | cell=`34 (28)` -> 34/104 = 32.69%, reported 28.0% (diff -4.69 pp; reported % is lower than minimum possible).
- **PMC13715975** ([EuropePMC](https://europepmc.org/article/PMC/PMC13715975) | `NCT04020341`) — **Table 2** | row=`Proteus mirabilis` | col=`Micro-ITT NTF-NS Population | Nitrofurantoin (N = 116)` | cell=`33 (24)` -> 33/116 = 28.45%, reported 24.0% (diff -4.45 pp; reported % is lower than minimum possible).
- **PMC13715975** ([EuropePMC](https://europepmc.org/article/PMC/PMC13715975) | `NCT04020341`) — **Table 2** | row=`Proteus mirabilis` | col=`Micro-ITT NTF-NS Population | Total (N = 220)` | cell=`67 (26)` -> 67/220 = 30.45%, reported 26.0% (diff -4.45 pp; reported % is lower than minimum possible).
- **PMC13715975** ([EuropePMC](https://europepmc.org/article/PMC/PMC13715975) | `NCT04020341`) — **Table 2** | row=`FQ-R` | col=`Micro-ITT NTF-NS Population | Gepotidacin (N = 104)` | cell=`11 (9)` -> 11/104 = 10.58%, reported 9.0% (diff -1.58 pp; reported % is lower than minimum possible).
- **PMC13715975** ([EuropePMC](https://europepmc.org/article/PMC/PMC13715975) | `NCT04020341`) — **Table 2** | row=`FQ-R` | col=`Micro-ITT NTF-NS Population | Total (N = 220)` | cell=`14 (5)` -> 14/220 = 6.36%, reported 5.0% (diff -1.36 pp; reported % is lower than minimum possible).
- **PMC13715975** ([EuropePMC](https://europepmc.org/article/PMC/PMC13715975) | `NCT04020341`) — **Table 2** | row=`SXT-R` | col=`Micro-ITT NTF-NS Population | Gepotidacin (N = 104)` | cell=`12 (10)` -> 12/104 = 11.54%, reported 10.0% (diff -1.54 pp; reported % is lower than minimum possible).
- **PMC13715975** ([EuropePMC](https://europepmc.org/article/PMC/PMC13715975) | `NCT04020341`) — **Table 2** | row=`MDR` | col=`Micro-ITT NTF-NS Population | Gepotidacin (N = 104)` | cell=`16 (13)` -> 16/104 = 15.38%, reported 13.0% (diff -2.38 pp; reported % is lower than minimum possible).
- **PMC13715975** ([EuropePMC](https://europepmc.org/article/PMC/PMC13715975) | `NCT04020341`) — **Table 2** | row=`MDR` | col=`Micro-ITT NTF-NS Population | Total (N = 220)` | cell=`21 (8)` -> 21/220 = 9.55%, reported 8.0% (diff -1.55 pp; reported % is lower than minimum possible).
- **PMC13715975** ([EuropePMC](https://europepmc.org/article/PMC/PMC13715975) | `NCT04020341`) — **Table 2** | row=`Enterobacter cloacae complex` | col=`Micro-ITT NTF-NS Population | Nitrofurantoin (N = 116)` | cell=`7 (5)` -> 7/116 = 6.03%, reported 5.0% (diff -1.03 pp; reported % is lower than minimum possible).
- **PMC13715975** ([EuropePMC](https://europepmc.org/article/PMC/PMC13715975) | `NCT04020341`) — **Table 2** | row=`Gram-negative nonfermenters` | col=`Micro-ITT NTF-NS Population | Nitrofurantoin (N = 116)` | cell=`6 (4)` -> 6/116 = 5.17%, reported 4.0% (diff -1.17 pp; reported % is lower than minimum possible).
- **PMC13715975** ([EuropePMC](https://europepmc.org/article/PMC/PMC13715975) | `NCT04020341`) — **Table 2** | row=`Gram-negative nonfermenters` | col=`Micro-ITT NTF-NS Population | Total (N = 220)` | cell=`9 (3)` -> 9/220 = 4.09%, reported 3.0% (diff -1.09 pp; reported % is lower than minimum possible).
- **PMC13206187** ([EuropePMC](https://europepmc.org/article/PMC/PMC13206187) | `NCT01026142`) — **Table 3** | row=`No` | col=`Yes (n = 248)` | cell=`198 (66.9)` -> 198/248 = 79.84%, reported 66.9% (diff -12.94 pp; reported % is lower than minimum possible).
- **PMC13206187** ([EuropePMC](https://europepmc.org/article/PMC/PMC13206187) | `NCT01026142`) — **Table 3** | row=`No` | col=`No (n = 116)` | cell=`98 (33.1)` -> 98/116 = 84.48%, reported 33.1% (diff -51.38 pp; reported % is lower than minimum possible).
- **PMC13369339** ([EuropePMC](https://europepmc.org/article/PMC/PMC13369339) | `NCT03350620`) — **Table 4** | row=`2` | col=`Atropine sulphate 0.02–0.01% N = 52 | Number of participants, n (%)` | cell=`8 (5.3)` -> 8/52 = 15.38%, reported 5.3% (diff -10.08 pp; reported % is lower than minimum possible).

### `subgroup_overflow` (1 flags)
- **PMC13634175** ([EuropePMC](https://europepmc.org/article/PMC/PMC13634175) | `NCT04009317`) — **Table 2** | row=`Male + Female` | col=`Subgroup 3 (N = 71)` | cell=`39 + 35` -> Subgroup sum 74 exceeds group denominator N=71.

### `total_arm_sum_mismatch` (3 flags)
- **PMC12875868** ([EuropePMC](https://europepmc.org/article/PMC/PMC12875868) | `NCT03117816`) — **Table 2** | row=`ponatinib` | col=`All patients (n = 203)` | cell=`Total=1 vs Arms=1 + 1 (2)` -> Arm counts sum to 2, which disagrees with reported Total 1.
- **PMC13016965** ([EuropePMC](https://europepmc.org/article/PMC/PMC13016965) | `NCT03443869`) — **Table 1** | row=`White` | col=`Total (N = 586)` | cell=`Total=496 vs Arms=250 + 243 (493)` -> Arm counts sum to 493, which disagrees with reported Total 496.
- **PMC13016965** ([EuropePMC](https://europepmc.org/article/PMC/PMC13016965) | `NCT03443869`) — **Table 1** | row=`Use of lymphocyte-depleting induction immunosuppression, n (%)` | col=`Total (N = 586)` | cell=`Total=272 vs Arms=131 + 138 (269)` -> Arm counts sum to 269, which disagrees with reported Total 272.

## `SOFT_CHECK` Summary (Sample up to 25)

### `baseline_carlisle_stouffer_extreme` (1 flags)
- **PMC13550677** (Table 1, `9 baseline continuous variables`): Combined Carlisle-Stouffer baseline check across 9 independent continuous rows shows unusually close baseline similarity (p_comb=0.999999); could reflect stratified/minimized randomization, correlated outcomes, SD-vs-SE confusion, or baseline data-entry errors.

### `n_pct_mismatch_rounding` (45 flags)
- **PMC13715975** (Table 1, `White`): 530/628 = 84.39%, reported 85.0% (diff 0.61 pp).
- **PMC13715975** (Table 1, `Mild impairment (≥60 to <90)`): 116/573 = 20.24%, reported 21.0% (diff 0.76 pp).
- **PMC13715975** (Table 1, `Mild impairment (≥60 to <90)`): 232/1201 = 19.32%, reported 20.0% (diff 0.68 pp).
- **PMC13715975** (Table 1, `Mild impairment (≥60 to <90)`): 36/220 = 16.36%, reported 17.0% (diff 0.64 pp).
- **PMC13715975** (Table 1, `9–12 (severe)`): 210/628 = 33.44%, reported 34.0% (diff 0.56 pp).
- **PMC13715975** (Table 2, `NTF-R`): 6/104 = 5.77%, reported 5.0% (diff 0.77 pp).
- **PMC13715975** (Table 2, `NTF-R`): 8/116 = 6.90%, reported 6.0% (diff 0.90 pp).
- **PMC13715975** (Table 2, `SXT-R`): 161/628 = 25.64%, reported 25.0% (diff 0.64 pp).
- **PMC13715975** (Table 2, `SXT-R`): 295/1201 = 24.56%, reported 24.0% (diff 0.56 pp).
- **PMC13715975** (Table 2, `MDR`): 161/628 = 25.64%, reported 25.0% (diff 0.64 pp).
- **PMC13715975** (Table 2, `ESBL+`): 13/220 = 5.91%, reported 5.0% (diff 0.91 pp).
- **PMC13715975** (Table 2, `FQ-R`): 7/104 = 6.73%, reported 6.0% (diff 0.73 pp).
- **PMC13715975** (Table 2, `FQ-R`): 3/116 = 2.59%, reported 2.0% (diff 0.59 pp).
- **PMC13715975** (Table 2, `Other Klebsiella spp.`): 3/104 = 2.88%, reported 2.0% (diff 0.88 pp).
- **PMC13715975** (Table 2, `FQ-R`): 3/116 = 2.59%, reported 2.0% (diff 0.59 pp).
- *...and 30 more.*

### `possible_missing_data_or_pct_mismatch` (80 flags)
- **PMC13781277** (Table 1, `Male`): 22/37 = 59.46%, reported 69.5% (diff +10.04 pp; may reflect missing-data denominator N_valid < 37).
- **PMC13781277** (Table 1, `Collection >3 mm on MRI, n (%)`): 18/37 = 48.65%, reported 51.4% (diff +2.75 pp; may reflect missing-data denominator N_valid < 37).
- **PMC13781277** (Table 1, `Collection >3 mm on MRI, n (%)`): 17/37 = 45.95%, reported 47.2% (diff +1.25 pp; may reflect missing-data denominator N_valid < 37).
- **PMC13634175** (Table 2, `Women`): 3/7 = 42.86%, reported 50.0% (diff +7.14 pp; may reflect missing-data denominator N_valid < 7).
- **PMC13634175** (Table 2, `Women`): 13/40 = 32.50%, reported 38.24% (diff +5.74 pp; may reflect missing-data denominator N_valid < 40).
- **PMC13634175** (Table 2, `Men`): 3/7 = 42.86%, reported 50.0% (diff +7.14 pp; may reflect missing-data denominator N_valid < 7).
- **PMC13634175** (Table 2, `Men`): 21/40 = 52.50%, reported 61.76% (diff +9.26 pp; may reflect missing-data denominator N_valid < 40).
- **PMC13634175** (Table 2, `No`): 4/7 = 57.14%, reported 66.67% (diff +9.53 pp; may reflect missing-data denominator N_valid < 7).
- **PMC13634175** (Table 2, `No`): 27/40 = 67.50%, reported 79.41% (diff +11.91 pp; may reflect missing-data denominator N_valid < 40).
- **PMC13634175** (Table 2, `Yes`): 2/7 = 28.57%, reported 33.33% (diff +4.76 pp; may reflect missing-data denominator N_valid < 7).
- **PMC13634175** (Table 2, `Yes`): 7/40 = 17.50%, reported 20.59% (diff +3.09 pp; may reflect missing-data denominator N_valid < 40).
- **PMC13634175** (Table 2, `No`): 5/7 = 71.43%, reported 83.33% (diff +11.90 pp; may reflect missing-data denominator N_valid < 7).
- **PMC13634175** (Table 2, `No`): 22/40 = 55.00%, reported 64.71% (diff +9.71 pp; may reflect missing-data denominator N_valid < 40).
- **PMC13634175** (Table 2, `Yes`): 1/7 = 14.29%, reported 16.67% (diff +2.38 pp; may reflect missing-data denominator N_valid < 7).
- **PMC13634175** (Table 2, `Yes`): 12/40 = 30.00%, reported 35.29% (diff +5.29 pp; may reflect missing-data denominator N_valid < 40).
- *...and 65 more.*

## `REGISTRY_FLAG` Summary

### `completed_without_posted_results` (18 flags)
- **PMC13808618** (`NCT06131554` | Vaccines 2026): Trial marked COMPLETED (primary completion 2024-07-12, >12 months ago) with hasResults=False on ClinicalTrials.gov.
- **PMC13004695** (`NCT03100786` | Nature medicine 2026): Trial marked COMPLETED (primary completion 2023-03-09, >12 months ago) with hasResults=False on ClinicalTrials.gov.
- **PMC13017578** (`NCT05453136` | Sleep 2026): Trial marked COMPLETED (primary completion 2023-12-05, >12 months ago) with hasResults=False on ClinicalTrials.gov.
- **PMC12875868** (`NCT03117816` | Leukemia 2026): Trial marked COMPLETED (primary completion 2022-01-26, >12 months ago) with hasResults=False on ClinicalTrials.gov.
- **PMC13533956** (`NCT06120751` | Frontiers in immunology 2026): Trial marked COMPLETED (primary completion 2024-04-30, >12 months ago) with hasResults=False on ClinicalTrials.gov.
- **PMC12858396** (`NCT04908787` | Nature cancer 2026): Trial marked COMPLETED (primary completion 2023-12-08, >12 months ago) with hasResults=False on ClinicalTrials.gov.
- **PMC12881390** (`NCT05680155` | Nature communications 2026): Trial marked COMPLETED (primary completion 2024-06-12, >12 months ago) with hasResults=False on ClinicalTrials.gov.
- **PMC12714862** (`NCT05375461` | Signal transduction and targeted therapy 2025): Trial marked COMPLETED (primary completion 2024-01-16, >12 months ago) with hasResults=False on ClinicalTrials.gov.
- **PMC12705446** (`NCT04940741` | Nature medicine 2025): Trial marked COMPLETED (primary completion 2024-03-26, >12 months ago) with hasResults=False on ClinicalTrials.gov.
- **PMC12737780** (`NCT04841369` | Vaccines 2025): Trial marked COMPLETED (primary completion 2022-03-30, >12 months ago) with hasResults=False on ClinicalTrials.gov.
- **PMC12628279** (`NCT05265923` | Clinical and translational allergy 2025): Trial marked COMPLETED (primary completion 2023-10-31, >12 months ago) with hasResults=False on ClinicalTrials.gov.
- **PMC13588796** (`NCT06553456` | Signal transduction and targeted therapy 2026): Trial marked COMPLETED (primary completion 2025-05-14, >12 months ago) with hasResults=False on ClinicalTrials.gov.
- **PMC13550677** (`NCT05440383` | Human reproduction (Oxford, England) 2026): Trial marked COMPLETED (primary completion 2024-08-21, >12 months ago) with hasResults=False on ClinicalTrials.gov.
- **PMC13646863** (`NCT04061252` | The Journal of dermatology 2026): Trial marked COMPLETED (primary completion 2021-08-11, >12 months ago) with hasResults=False on ClinicalTrials.gov.
- **PMC13582098** (`NCT06412107` | Supportive care in cancer : official journal of the Multinational Association of Supportive Care in Cancer 2026): Trial marked COMPLETED (primary completion 2025-07-15, >12 months ago) with hasResults=False on ClinicalTrials.gov.
- **PMC13364796** (`NCT04350229` | Cancer chemotherapy and pharmacology 2026): Trial marked COMPLETED (primary completion 2022-06-20, >12 months ago) with hasResults=False on ClinicalTrials.gov.
- **PMC13452872** (`NCT05503901` | Japanese journal of ophthalmology 2026): Trial marked COMPLETED (primary completion 2024-01-30, >12 months ago) with hasResults=False on ClinicalTrials.gov.
- **PMC13452788** (`NCT05495061` | Japanese journal of ophthalmology 2026): Trial marked COMPLETED (primary completion 2023-04-18, >12 months ago) with hasResults=False on ClinicalTrials.gov.

### `enrollment_mismatch` (30 flags)
- **PMC13808618** (`NCT06131554` | Vaccines 2026): Registry enrollment (1480) differs >25% from paper Table 1 N (1067); could reflect sub-study, multi-cohort trial, or drop-out/early stop.
- **PMC13768182** (`NCT04136171` | Nature medicine 2026): Registry enrollment (1438) differs >25% from paper Table 1 N (717); could reflect sub-study, multi-cohort trial, or drop-out/early stop.
- **PMC13634175** (`NCT04009317` | MedComm 2026): Registry enrollment (260) differs >25% from paper Table 1 N (118); could reflect sub-study, multi-cohort trial, or drop-out/early stop.
- **PMC13278949** (`NCT05671510` | Nature medicine 2026): Registry enrollment (630) differs >25% from paper Table 1 N (87); could reflect sub-study, multi-cohort trial, or drop-out/early stop.
- **PMC13190300** (`NCT04483739` | Nature medicine 2026): Registry enrollment (302) differs >25% from paper Table 1 N (151); could reflect sub-study, multi-cohort trial, or drop-out/early stop.
- **PMC13189680** (`NCT06067230` | Clinical infectious diseases : an official publication of the Infectious Diseases Society of America 2026): Registry enrollment (1153) differs >25% from paper Table 1 N (150); could reflect sub-study, multi-cohort trial, or drop-out/early stop.
- **PMC13164208** (`NCT03240523` | Journal of clinical medicine 2026): Registry enrollment (766) differs >25% from paper Table 1 N (89); could reflect sub-study, multi-cohort trial, or drop-out/early stop.
- **PMC12933228** (`NCT03746522` | Obesity (Silver Spring, Md.) 2026): Registry enrollment (52) differs >25% from paper Table 1 N (37); could reflect sub-study, multi-cohort trial, or drop-out/early stop.
- **PMC13017578** (`NCT05453136` | Sleep 2026): Registry enrollment (1155) differs >25% from paper Table 1 N (589); could reflect sub-study, multi-cohort trial, or drop-out/early stop.
- **PMC12875868** (`NCT03117816` | Leukemia 2026): Registry enrollment (214) differs >25% from paper Table 1 N (108); could reflect sub-study, multi-cohort trial, or drop-out/early stop.
- **PMC12923111** (`NCT04912271` | The oncologist 2026): Registry enrollment (140) differs >25% from paper Table 1 N (300); could reflect sub-study, multi-cohort trial, or drop-out/early stop.
- **PMC13713518** (`NCT04839016` | Frontiers in immunology 2026): Registry enrollment (660) differs >25% from paper Table 1 N (482); could reflect sub-study, multi-cohort trial, or drop-out/early stop.
- **PMC13533956** (`NCT06120751` | Frontiers in immunology 2026): Registry enrollment (1000) differs >25% from paper Table 1 N (494); could reflect sub-study, multi-cohort trial, or drop-out/early stop.
- **PMC12862366** (`NCT04181762` | Rheumatology (Oxford, England) 2026): Registry enrollment (275) differs >25% from paper Table 1 N (91); could reflect sub-study, multi-cohort trial, or drop-out/early stop.
- **PMC12737780** (`NCT04841369` | Vaccines 2025): Registry enrollment (3420) differs >25% from paper Table 1 N (526); could reflect sub-study, multi-cohort trial, or drop-out/early stop.
- **PMC12628279** (`NCT05265923` | Clinical and translational allergy 2025): Registry enrollment (500) differs >25% from paper Table 1 N (251); could reflect sub-study, multi-cohort trial, or drop-out/early stop.
- **PMC13517642** (`NCT06178991` | Vaccines 2026): Registry enrollment (8795) differs >25% from paper Table 1 N (4690); could reflect sub-study, multi-cohort trial, or drop-out/early stop.
- **PMC13473019** (`NCT05620823` | Nature medicine 2026): Registry enrollment (608) differs >25% from paper Table 1 N (412); could reflect sub-study, multi-cohort trial, or drop-out/early stop.
- **PMC13640251** (`NCT04878354` | Allergy, asthma, and clinical immunology : official journal of the Canadian Society of Allergy and Clinical Immunology 2026): Registry enrollment (952) differs >25% from paper Table 1 N (87); could reflect sub-study, multi-cohort trial, or drop-out/early stop.
- **PMC13644246** (`NCT03015727` | BMC medicine 2026): Registry enrollment (440) differs >25% from paper Table 1 N (220); could reflect sub-study, multi-cohort trial, or drop-out/early stop.
- **PMC12635004** (`NCT04026113` | Journal of patient-reported outcomes 2025): Registry enrollment (438) differs >25% from paper Table 1 N (328); could reflect sub-study, multi-cohort trial, or drop-out/early stop.
- **PMC13646863** (`NCT04061252` | The Journal of dermatology 2026): Registry enrollment (126) differs >25% from paper Table 1 N (20); could reflect sub-study, multi-cohort trial, or drop-out/early stop.
- **PMC12497957** (`NCT03979313` | Clinical infectious diseases : an official publication of the Infectious Diseases Society of America 2025): Registry enrollment (3012) differs >25% from paper Table 1 N (852); could reflect sub-study, multi-cohort trial, or drop-out/early stop.
- **PMC13502855** (`NCT03443869` | Transplantation direct 2026): Registry enrollment (601) differs >25% from paper Table 1 N (55); could reflect sub-study, multi-cohort trial, or drop-out/early stop.
- **PMC13478025** (`NCT03257033` | Cancer chemotherapy and pharmacology 2026): Registry enrollment (190) differs >25% from paper Table 1 N (16); could reflect sub-study, multi-cohort trial, or drop-out/early stop.
- *...and 5 more.*

### `registry_status_unknown` (8 flags)
- **PMC13634175** (`NCT04009317` | MedComm 2026): ClinicalTrials.gov status is UNKNOWN (primary completion '2021-10-30', hasResults=False) despite published paper.
- **PMC12923111** (`NCT04912271` | The oncologist 2026): ClinicalTrials.gov status is UNKNOWN (primary completion '2022-06-10', hasResults=False) despite published paper.
- **PMC13713518** (`NCT04839016` | Frontiers in immunology 2026): ClinicalTrials.gov status is UNKNOWN (primary completion '2023-08-30', hasResults=False) despite published paper.
- **PMC13286926** (`NCT06299982` | Frontiers in immunology 2026): ClinicalTrials.gov status is UNKNOWN (primary completion '2025-01-30', hasResults=False) despite published paper.
- **PMC12831337** (`NCT04800055` | Malaria journal 2025): ClinicalTrials.gov status is UNKNOWN (primary completion '2023-07-31', hasResults=False) despite published paper.
- **PMC12698704** (`NCT04205565` | Signal transduction and targeted therapy 2025): ClinicalTrials.gov status is UNKNOWN (primary completion '2024-08-30', hasResults=False) despite published paper.
- **PMC13644246** (`NCT03015727` | BMC medicine 2026): ClinicalTrials.gov status is UNKNOWN (primary completion '2022-12', hasResults=False) despite published paper.
- **PMC13706075** (`NCT05279846` | Journal of fungi (Basel, Switzerland) 2026): ClinicalTrials.gov status is UNKNOWN (primary completion '2025-01', hasResults=False) despite published paper.
