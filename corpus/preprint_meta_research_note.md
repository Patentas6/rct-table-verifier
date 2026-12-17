# Automated Deterministic Verification of Published Clinical Trial Tables and ClinicalTrials.gov Alignment Across 279 Open-Access RCTs (`2015–2026`)

**Author:** Nikolas Panagiotou  
**Date:** December 2026  
**Code & Data Status:** Multi-cohort `CC-BY`/`CC0` open-access evaluation (`279` validated completed RCT results papers, `910` JATS XML tables, `266` cohort-unique ClinicalTrials.gov trials); `24/24` targeted `HARD_ERROR` papers (`15/15` Alzheimer's + `4/4` Parkinson's + `5/5` Phase 3 cross-medicine) visually confirmed verbatim.

---

## Abstract

**Background:** Baseline and outcome tables in randomized controlled trials (RCTs) feed downstream systematic reviews, meta-analyses, and clinical guidelines, yet numerical inconsistencies and clinical trial registry gaps frequently pass peer review undetected. Because generative large language models (LLMs) can hallucinate numbers when reading scientific tables, strictly deterministic verification is essential to detect genuine reporting errors without introducing false critiques.

**Methods:** We screened three `CC-BY`/`CC0` open-access Europe PMC cohorts containing structured JATS XML tables and linked `NCT` identifiers: Cohort 1 (`2015–2026` Alzheimer's disease & dementia, `229` candidates), Cohort 2 (`2015–2026` Parkinson's disease, `306` candidates from `550` hits), and Cohort 3 (`2024–2026` cross-medicine `Phase 3` RCTs, `215` candidates from `250` newest hits). We applied a 21-rule deterministic Python/SciPy verification engine (`rct-table-verifier v0.3.0`; `±0.5` unit-in-last-place rounding bounds; Student/Welch, Pearson/Yates/Fisher, and Normal/`t` test envelopes; Law of Total Variance; Altman–Bland CI-implied *p*-values; physiological bounds; `statcheck`; copy-paste block detection; Carlisle–Stouffer baseline tests; GRIM/GRIMMER; and ClinicalTrials.gov API v2 cross-checks) with **zero LLM inference**. Every Alzheimer's `HARD_ERROR` paper (`15/15`) and the top serious Parkinson's (`4/4`) and `Phase 3` (`5/5`) hard-error papers were visually verified verbatim against published PDFs or live PubMed Central HTML pages.

**Results:** Across `750` filtered candidates, **`279` validated completed RCT results papers (`910` JATS XML tables; `266` cohort-unique NCT records)** met full inclusion criteria (`122` Alzheimer's, `84` Parkinson's, `73` cross-medicine `Phase 3`). Deterministic auditing flagged **`35/279` papers (`12.5%`, `124` `HARD_ERROR` flags)** (`15/122` [`12.3%`] in Alzheimer's, `13/84` [`15.5%`] in Parkinson's, and `7/73` [`9.6%`] in `Phase 3` across oncology, hematology, infectious diseases, and ophthalmology). All **`24/24` targeted `HARD_ERROR` papers (`100%`)** were confirmed verbatim in published renderings—including swapped systolic/diastolic blood pressures, transposed Patient/Caregiver `Total` blocks, an `eClinicalMedicine` point estimate (`0.05`) outside its 95% CI (`0.08–0.18`), an inverted `9 (4–2)` min–max range, a `Leukemia` adverse-event count mismatch (`1 + 1 = 1` alongside swapped Table 1/Table 2 captions), numerator `n > N` overflows (`35 + 39 = 74 > 71`), wrong arm denominators, and ANOVA/`χ²` label swaps. Additionally, **`210/279` papers (`75.3%`, `256` flags)** carried ClinicalTrials.gov alignment flags (`131` `COMPLETED` >12 months without posted results, `92` `>25%` enrollment discrepancies, and `33` `UNKNOWN` status). Carlisle–Stouffer baseline screening also flagged 3 trials (`p_comb >= 0.99996`); because stratified or minimized randomization and correlated covariates can legitimately produce extreme baseline balance, these are reported as aggregate counts only and do not imply misconduct.

**Conclusions:** Deterministic mathematical and physiological table verification generalizes cleanly across medical specialties, surfacing concrete, correctable table errors in roughly **1 in 8** published open-access RCTs (`12.5%`) and ClinicalTrials.gov reporting gaps in **`75.3%`**, using **no AI at all when checking a study**.

---

## 1. Introduction

Meta-analyses, clinical guidelines, and medical AI training corpora rely on the numeric accuracy of published RCT summary tables. Prior meta-research tools (`statcheck` in psychology; `GRIM`/`GRIMMER` and Carlisle–Stouffer baseline checks in anesthesiology and clinical medicine) established that typesetting slips, copy-paste errors, and statistical inconsistencies routinely survive peer review. However, automated screening tools only earn researchers' trust if false positives are aggressively calibrated out and confidential pre-submission drafts never require external cloud LLM APIs.

This study evaluates an open-source, strictly deterministic 21-rule verification engine (`rct-table-verifier v0.3.0`) across **`279` open-access RCTs** spanning neurology and multi-specialty `Phase 3` clinical trials, paired with an offline `.docx`/`.xlsx` desktop QC tool for authors and a weekly post-publication watchdog.

---

## 2. Methods

### 2.1 Multi-Cohort Construction (`2015–2026`)
We queried Europe PMC (`https://europepmc.org/`) for commercially reusable open-access (`OPEN_ACCESS:y`, `CC-BY` / `CC0`) randomized clinical trials, excluding study protocols, reviews, editorials, and errata by title and XML section/category checks (`is_completed_rct_results`), requiring at least one structured JATS XML table and at least one non-reference `NCT` identifier:

1. **Cohort 1 — Alzheimer's & Dementia (`2015–2026`):** Exhausted `229/229` candidates (`0` remaining) → **`122` validated RCTs (`415` tables, `114` unique NCTs; `121` `CC-BY`/`CC-BY 4.0`, `1` `CC0 1.0`)**.
2. **Cohort 2 — Parkinson's Disease (`2015–2026`):** Screened `550` raw Europe PMC hits → `306/306` filtered candidates exhausted (`0` remaining) → **`84` validated RCTs (`266` tables, `80` unique NCTs)**.
3. **Cohort 3 — Cross-Medicine `Phase 3` Trials (`2024–2026`):** Screened newest `250/638` hits → `215` filtered candidates (bounded harvest, `--target 80`) → **`73` validated `Phase 3` RCTs (`229` tables, `72` unique NCTs)** spanning oncology, hematology, infectious diseases, cardiology, gynecology, immunology, and ophthalmology.

### 2.2 Deterministic Verification Engine (`21` Rules, Zero AI)
The verification pipeline (`engine/`) parses JATS XML (`rowspan`/`colspan`-expanded grids, stripped `<xref>` and `<italic><sup>` footnote markers), Word (`.docx`), and Excel (`.xlsx`) tables using deterministic rules only:
- **Counts & Totals:** `n_gt_N`, impossible low `%` vs. plausible missing-data upper `%` split into `SOFT_CHECK`, split `| n | % |`, `Total == sum(arms)` (skipping per-row valid-`N` columns), and `Male + Female > N`.
- **Statistical & Distribution Consistency:** inverted 95% CIs, point estimate outside CI, inline `statcheck` (`t`, `F`, `χ²`), pooled `Total` mean bounds, Law of Total Variance `total_sd_impossible`, Altman–Bland `ci_implied_pvalue_mismatch`, two-group `t`-test recalculation (`Student/Welch`, `±0.5 ULP`), and standalone 2×2 *p*-value recalculation (`Pearson/Yates/Fisher`) with strict ANCOVA/dyad/`rowspan` guards.
- **Clinical & Formatting Bounds:** Systolic < Diastolic BP swaps, inverted min–max & IQR bounds, physiological/scale bounds (`MMSE/MoCA [0, 30]`, standard `BMI [10, 80]` excluding ATTR `mBMI`, `Age [0, 120]`, `p in [0, 1]`), and OCR decimal/corruption warnings.
- **Data Duplication & Baseline Integrity (`engine/checks/integrity.py`):** `duplicate_data_row_block` and `duplicate_data_arm_block` across continuous decimal/`±` summaries, Carlisle–Stouffer baseline *p*-value synthesis (`baseline_carlisle_stouffer_extreme` `SOFT_CHECK`), and GRIMMER 2-decimal integer-scale SD bounds (`grimmer_impossible_sd` `SOFT_CHECK`).
- **ClinicalTrials.gov Alignment:** `>12` months past completion without posted results, `UNKNOWN` status despite publication, and `>25%` enrollment deltas.

### 2.3 Visual Verification & AI-Assisted Development Disclosure
Every Alzheimer's `HARD_ERROR` paper (`15/15`) and all `9/9` targeted serious Parkinson's and `Phase 3` papers were visually verified verbatim by human inspection of CPU-rendered published PDFs (`pypdfium2`) or live open-access PubMed Central HTML pages (`24/24` confirmed verbatim). Software engineering of the Python codebase was AI-assisted; however, **zero AI or LLM inference executes inside the verification engine**, and **zero table findings rely on probabilistic output**.

---

## 3. Results

### 3.1 Multi-Cohort Comparison (`279` RCTs, `910` Tables)

| Cohort | Validated RCTs (`Tables`) | `HARD_ERROR` Papers (`Flags`) | `SOFT_CHECK`s | `REGISTRY_FLAG` Papers (`Flags`) | Carlisle–Stouffer Baseline Flags |
| :--- | :---: | :---: | ---: | :---: | :--- |
| **Alzheimer's & Dementia (`2015–2026`)** | `122` (`415`) | **`15 / 122` (`12.3%`, `38`)** | `271` | `92 / 122` (`75.4%`, `116`) | `1` trial (`p_comb = 1.0`, `16` vars) |
| **Parkinson's Disease (`2015–2026`)** | `84` (`266`) | **`13 / 84` (`15.5%`, `29`)** | `97` | `73 / 84` (`86.9%`, `84`) | `1` trial (`p_comb = 0.999961`, `5` vars) |
| **Cross-Medicine `Phase 3` (`2024–2026`)** | `73` (`229`) | **`7 / 73` (`9.6%`, `57`)** | `126` | `45 / 73` (`61.6%`, `56`) | `1` trial (`p_comb = 0.999999`, `9` vars) |
| **Combined Total (`3` Cohorts)** | **`279` (`910`)** | **`35 / 279` (`12.5%`, `124`)** | **`494`** | **`210 / 279` (`75.3%`, `256`)** | **`3` trials (aggregate only†)** |

† *Carlisle–Stouffer baseline flags are reported as aggregate counts only: extreme baseline similarity can arise legitimately from stratified/minimized randomization or correlated baseline variables and does not imply misconduct.*

### 3.2 Visually Confirmed Representative `HARD_ERROR` Patterns (`24 / 24` Verified)
Across the `15/15` Alzheimer's, `4/4` targeted Parkinson's, and `5/5` targeted cross-medicine `Phase 3` papers confirmed verbatim on published pages:
- **Cohort 1 (Alzheimer's & Dementia, `15/15` verified):** `PMC7489025` swapped SBP (`76–78`) vs DBP (`124–126`); `PMC8527762` transposed Patient vs Caregiver `Total` Education columns; `PMC13006054` shifted `Total` counts into `Intervention` Marital Status; `PMC12556587` numerator `405 > 391` overflow; `PMC9486160` irreconcilable 2×2 *p*-values (e.g., Fisher `p = 0.023` printed as `0.47`); `PMC11674981` five `χ²(2)` labels paired with ANOVA `F(2, 157)` *p*-values; `PMC8442311` mixed Total SD (`3.3`) vs subgroup SEs (`0.4`, `0.2`); `PMC9972756` carried-over header `tM6.0 (n=182)` vs `186`; `PMC10598907` inverted `4 ± 5 (12–0)`; `PMC4431827` dropped digit `16 (9.5)` for `19.5%`.
- **Cohort 2 (Parkinson's Disease, `4/4` top verified):** `PMC11415969` (*eClinicalMedicine*) Table 3 printed mean `0.05` outside its 95% CI `(0.08–0.18)`; `PMC10511565` (*J Neurol*) Table 1 `MDS-UPDRS 2` printed inverted `9 (4–2)` and `11 (3–3)`; `PMC7774928` (*PLOS ONE*) Table 2 Age `70.5 (62.0–70.3)` (`median > Q3`) + Table 4 `7(27.3)` (`7/22 = 31.8%`); `PMC13612825` (*npj Parkinson's Disease*) Table 1 `Sham (n = 23)` mixed denominators `25` vs `23` (`14 (56.0%)` vs `10 (43.5%)`).
- **Cohort 3 (Cross-Medicine `Phase 3`, `5/5` top verified):** `PMC13540314` (*Am J Hematol*) Table 1 median follow-up `23 (23.9–24.1)` outside 95% CI; `PMC12875868` (*Leukemia*) Table 2 `ponatinib` arm sum `1 + 1 = 2` vs printed Total `1 (1)` (and swapped Table 1/Table 2 captions on PMC); `PMC13634175` (*MedComm*) Table 2 header `Subgroup 3 (N = 71)` vs `Women 35 + Men 39 = 74`; `PMC13016965` (*Clin Infect Dis*) Table 1 `Total (N = 586)` disagrees with sum of arms (`250 + 243 = 493` vs `496`); `PMC13369339` (*Ophthalmic Physiol Opt*) Table 4 dropped digit `8 (5.3)` for `8/52 = 15.38%`.

### 3.3 ClinicalTrials.gov Alignment (`210/279` Papers; `75.3%`)
Across all `279` audited RCTs (`266` cohort-unique NCT links), **`210/279` (`75.3%`)** exhibited `256` total registry flags: **`131` trials** marked `COMPLETED` (>12 months past primary completion) without posted registry results, **`92` papers** with `>25%` discrepancy between ClinicalTrials.gov `EnrollmentCount` and Table 1 `N`, and **`33` trials** still listed as `UNKNOWN` status despite published peer-reviewed results.

---

## 4. Discussion & Open Pre-Submission Tooling

Most confirmed discrepancies across neurology and non-neurology `Phase 3` RCTs reflect typesetting, column-shift, denominator-carryover, or spreadsheet errors rather than misconduct, yet they corrupt automated evidence extraction if unflagged. By pairing a **zero-AI offline `.docx`/`.xlsx` desktop verifier** (`Launch_RCT_Verifier.bat` / `engine/desktop_app.py`) and **verified Excel table export** (`engine/export_tables.py`) for authors prior to journal submission with an automated **weekly post-publication watchdog** (`engine/watchdog.py`), both new manuscripts and published literature can be screened deterministically at near-zero cost.

### Limitations
1. Cohorts were restricted to commercially reusable `CC-BY`/`CC0` articles in Europe PMC with retrievable JATS XML; non-open-access journals and supplementary PDF-only tables were excluded, and Cohort 3 sampled the newest `250` of `638` hits (`--target 80`).
2. Cross-specialty infectious-disease microbiology tables that divide multi-isolate counts by isolate totals (`> patient N`, e.g., `PMC13715975`) or report row-wise percentages (`PMC13206187`) represent structural table-convention differences flagged in Cohort 3 without counting toward the `24/24` visually confirmed hard-error showcase.
3. Enrollment discrepancies (`92` trials) can reflect substudies, multiple publications from one parent trial, or un-updated registry entries rather than reporting errors.

---

## 5. Data & Code Availability and Source Attributions

- Source code, offline desktop QC app, weekly watchdog, and audit CSVs/reports: https://github.com/Patentas6/rct-table-verifier (`v0.3.0`)
- Verified visual findings & screenshots:
  - Alzheimer's (`15/15`): [corpus/verified_findings.md](https://github.com/Patentas6/rct-table-verifier/blob/main/corpus/verified_findings.md)
  - Parkinson's (`4/4` top): [corpus_parkinsons/verified_findings.md](https://github.com/Patentas6/rct-table-verifier/blob/main/corpus_parkinsons/verified_findings.md)
  - Cross-Medicine `Phase 3` (`5/5` top): [corpus_phase3/verified_findings.md](https://github.com/Patentas6/rct-table-verifier/blob/main/corpus_phase3/verified_findings.md)
- License compliance & per-article attributions: [DATA_LICENSES_AND_TERMS.md](https://github.com/Patentas6/rct-table-verifier/blob/main/corpus/DATA_LICENSES_AND_TERMS.md), [ATTRIBUTION.md](https://github.com/Patentas6/rct-table-verifier/blob/main/ATTRIBUTION.md)

**Third-Party Data Source Attributions:** Full-text XML articles (`CC-BY`/`CC0`) and metadata were retrieved from Europe PMC (`https://europepmc.org/`). Open-access bibliographic metadata (`CC0 1.0`) and fallback PDFs were retrieved via OpenAlex (`https://help.openalex.org/`). Trial registry status and enrollment records were queried from ClinicalTrials.gov API v2 (`https://clinicaltrials.gov/`, used as-is per `https://clinicaltrials.gov/about-site/terms-conditions` without implying NIH/NLM endorsement).
