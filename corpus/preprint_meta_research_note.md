# Automated Deterministic Verification of Published Alzheimer's and Dementia Randomized Controlled Trial Tables and ClinicalTrials.gov Alignment (`2015–2026`)

**Author:** Nikolas Panagiotou  
**Date:** December 2026  
**Code & Data Status:** Complete `2015–2026` Europe PMC `CC-BY`/`CC0` open-access RCT pool (`122` validated papers, `415` tables, `114` unique ClinicalTrials.gov trials); `100%` human visually verified `HARD_ERROR` subset (`15/15` papers).

---

## Abstract

**Background:** Baseline and outcome tables in clinical trials frequently feed downstream systematic reviews, meta-analyses, and clinical guidelines, yet numerical inconsistencies and clinical trial registry gaps often pass peer review undetected. Because generative large language models (LLMs) can hallucinate numbers when auditing quantitative tables, purely deterministic verification is essential to avoid introducing false critiques into the biomedical record.

**Methods:** We screened the entire `2015–2026` Europe PMC open-access subset under commercially permissive licenses (`CC-BY` / `CC0`) for completed Alzheimer's disease and dementia randomized controlled trials (RCTs) containing structured JATS XML tables and linked `NCT` identifiers. We applied an 18-rule deterministic Python/SciPy verification engine (`±0.5` unit-in-last-place rounding bounds; Student/Welch, Pearson/Yates/Fisher, and Normal/t_10 test envelopes; Law of Total Variance; Altman–Bland CI-implied *p*-values; physiological bounds; `statcheck`; and ClinicalTrials.gov API v2 cross-checks). Every flagged `HARD_ERROR` was visually inspected verbatim against its published PDF or live PubMed Central HTML rendering.

**Results:** Of `229` screened `2015–2026` `CC-BY`/`CC0` candidates, `122` validated completed RCT results papers (`415` JATS XML tables; `114` unique ClinicalTrials.gov records) met full inclusion criteria (`121` `CC-BY`/`CC-BY 4.0`, `1` `CC0 1.0`). Across `122` papers, deterministic auditing identified **`38` `HARD_ERROR` findings in `15` papers (`12.3%`)**, all **`15/15` (`100%`) confirmed verbatim in published PDFs or PubMed Central renderings** (swapped blood-pressure rows, transposed patient/caregiver `Total` blocks, shifted `Intervention` vs. `Total` columns, numerator `n > N` overflows, inverted `min–max` bounds, mixed Total SD vs. subgroup SEs, missing digits in percentages, mismatched 2×2 *p*-values, and ANOVA/`χ²` test-label swaps). Additionally, **`92/122` papers (`75.4%`)** exhibited ClinicalTrials.gov alignment flags, including **`63` trials** marked `COMPLETED` (>12 months past completion) without posted registry results, **`15` trials** still listed as `UNKNOWN` status, and **`38` papers** with `>25%` enrollment-count discrepancies.

**Conclusions:** Fully deterministic table auditing paired with visual verification detects concrete, correctable reporting errors in `12.3%` of open-access Alzheimer's & dementia RCT publications and surfaces widespread ClinicalTrials.gov reporting gaps (`75.4%`) with zero LLM inference in the checking pipeline.

---

## 1. Introduction

Meta-analyses and AI-driven evidence synthesis depend on the accuracy of summary tables in published randomized controlled trials. Prior meta-research (such as `statcheck` in psychology and `GRIM` / baseline-table checks across medicine) demonstrated that copy-paste, typesetting, and arithmetic errors occur routinely in peer-reviewed literature. However, automated screening tools only improve the scientific record if they avoid false positives ("hallucinated errors") that waste authors' and editors' time.

This study evaluates an open, strictly deterministic verification engine designed for zero false-positive tolerance on `HARD_ERROR` flags across a complete 12-year (`2015–2026`) cohort of `CC-BY`/`CC0` Alzheimer's disease and dementia RCTs.

---

## 2. Methods

### 2.1 Corpus Construction & Funnel (`2015–2026`)
We queried Europe PMC (`https://europepmc.org/`) for open-access `CC-BY` articles (`2015–2026`) whose titles referenced Alzheimer's disease or dementia and clinical trials, excluding protocols, systematic reviews, editorials, and errata by title filter. All `229` candidate articles were processed cleanly until `0` candidates remained:

1. **Initial Europe PMC `2015–2026` `CC-BY` Candidate Pool:** `229` articles
2. **Excluded / Unavailable (`107` articles):**
   - Full-text JATS XML unavailable/timed out on Europe PMC REST (`rc = -1` / `1`): `87` (`73 + 14`)
   - Missing results section (`missing_results_section`): `6`
   - No linked ClinicalTrials.gov `NCT` identifier (`no_nct_id`): `5`
   - Missing structured tables (`no_tables`): `3`
   - Study protocols (`excluded_category:study protocol` = `3`, `protocol_phrase_in_abstract` = `1`): `4`
   - Review article (`excluded_category:review`): `1`
   - Multi-trial summary listing 6 NCTs (`too_many_ncts:6`): `1`
3. **Final Validated Corpus:** **`122` completed RCT results papers** (`415` JATS XML tables; `114` unique ClinicalTrials.gov records; publication years `2015–2026`, led by `19` papers/year in `2024`, `2025`, and `2026`).

License verification directly across JATS XML `<license>`/`<permissions>` tags confirmed `122/122` (`100%`) commercially permissive works (`121` `CC-BY`/`CC-BY 4.0`, `1` `CC0 1.0` public domain; `0` `CC-BY-NC`/`ND`).

### 2.2 Deterministic Verification Engine (`18` Checks)
The verification pipeline (`engine/`) executes purely deterministic rules across parsed JATS XML (`rowspan`/`colspan`-expanded grids, stripped table-footnote superscripts) without any probabilistic or LLM scoring:
- **Counts & Totals:** `n (%)` arithmetic (`n_gt_N`, impossible low `%` vs. missing-data upper `%` split into `SOFT_CHECK`), split `| count | % |` consistency, `Total == sum(arms)` (excluding per-row valid-`N` columns), and `Male + Female > N`.
- **Statistical & Distribution Consistency:** 95% CI ordering & point-estimate containment, inline `statcheck` (`t`, `F`, `χ²`), pooled `Total` mean bounds (`total_mean_impossible`), pooled ANOVA Law of Total Variance SD bounds (`total_sd_impossible`), Altman–Bland CI-implied *p*-values across `{Normal, t_10}`, 2-group `t`-test recalculation across `{Student, Welch}` and `±0.5 ULP`, and standalone 2×2 *p*-value recalculation across `{Pearson χ², Yates χ², Fisher exact}` with strict guards for modeled/ANCOVA CI columns, paired dyads, RxC blocks, and `rowspan` headers.
- **Clinical & Physiological Bounds:** Systolic < Diastolic BP swaps, inverted `min–max` / `IQR` ranges, physiological/scale bounds (`MMSE/MoCA [0, 30]`, `BMI [10, 80]`, `Age [0, 120]`), and p-value `[0, 1]` bounds (excluding regression `B`/beta and composite `df, p` columns).
- **Registry Alignment:** ClinicalTrials.gov API v2 cross-checks (`>12` months past completion without posted results, `UNKNOWN` overall status despite published RCT results, and `>25%` enrollment-count mismatch).

### 2.3 Visual Verification & AI-Assisted Development Disclosure
Every `HARD_ERROR` paper was independently verified by human visual inspection of either its CPU-rendered published PDF (`pypdfium2`, `10` papers) or live open-access PubMed Central HTML rendering (`5` papers where OpenAlex hosted PDF retrieval required an API key). Software development of the deterministic Python codebase was AI-assisted; however, **zero LLMs or generative models execute inside the verification engine**, and **zero findings are reported without deterministic mathematical proof and verbatim visual confirmation**.

---

## 3. Results

### 3.1 Table & Statistical `HARD_ERROR` Prevalence (`15/122` Papers; `12.3%`)
After 6 iterative calibration passes against raw JATS XML, the engine flagged **`38` `HARD_ERROR` findings across `15/122` papers (`12.3%`)**, with **`15/15` papers (`100%` of audited `HARD_ERROR`s)** visually confirmed verbatim on the published pages:

| Check Rule (`HARD_ERROR`) | Flag Count | Distinct Patterns Observed |
| :--- | ---: | :--- |
| `n_pct_mismatch` | `14` | Numerator/% denominator swaps, column shifts (`Intervention` vs `Total`), omitted digit (`16 (9.5)` for `19.5%`), carried-over header `N` (`182` vs `186`), copied adjacent `%` (`9 (37.5%)` twice for `n=18`) |
| `total_arm_sum_mismatch` | `7` | Patient/Caregiver `Total` Education blocks swapped (`25+21=46` vs `115`); arm count typo (`1+1=2` vs `3`) |
| `statcheck_p_mismatch` | `5` | Five baseline categorical rows (`PMC11674981`) reporting `χ²(2, N=160)` labels paired with ANOVA `F(2, 157)` *p*-values |
| `pvalue_from_2x2_mismatch` | `4` | Published *p*-values (`0.46`, `0.47`, `0.54`, `0.61` in `PMC9486160`) irreconcilable with Pearson/Yates/Fisher exact tests on printed counts (including Fisher `p=0.023` printed as `0.47`) |
| `n_gt_N` | `3` | Group numerator (`405, 221, 184`) exceeding header denominator (`391, 213, 178`) across all 3 columns (`PMC12556587`) |
| `sbp_dbp_inverted` | `3` | Systolic BP (`76.0–78.0 mmHg`) and Diastolic BP (`124.0–126.0 mmHg`) rows swapped across all 3 arms (`PMC7489025`) |
| `min_max_inverted` | `1` | Inverted min–max range printed as `4 ± 5 (12–0)` (`PMC10598907`) |
| `total_sd_impossible` | `1` | Pooled Total SD (`10.3 ± 3.3`) mixed with subgroup SEs (`8.6 ± 0.4`, `11.0 ± 0.2`) violating the Law of Total Variance (`PMC8442311`) |
| **Total Verified `HARD_ERROR`s** | **`38`** | **Across `15/122` papers (`415` tables)** |

Additionally, `270` `SOFT_CHECK` items (`152` minor `%` rounding variances `0.1–1.0 pp`, `95` plausible missing-data `%` shifts, `10` minor 2×2 and `7` minor *t*-test *p*-value variances, `3` `total_sd_mismatch_minor`, `2` `grim_integer_scale`, `1` `total_weighted_mean_mismatch`) and `2` `OCR_WARNING` items (`1` comma decimal, `1` garbled number) were cataloged without elevating them to hard errors.

### 3.2 ClinicalTrials.gov Compliance & Alignment (`92/122` Papers; `75.4%`)
Across `122` published RCTs linked to `114` unique `NCT` records, **`92/122` papers (`75.4%`)** had `116` total registry alignment flags:
- **`63` papers:** Trial status `COMPLETED` (>12 months past completion date) with `hasResults = False`.
- **`15` papers:** Trial status still `UNKNOWN` despite peer-reviewed publication.
- **`38` papers:** `>25%` discrepancy between ClinicalTrials.gov `EnrollmentCount` and Table 1 `N`.

---

## 4. Discussion

Most confirmed table discrepancies (`PMC7489025` BP row swap, `PMC8527762` Education total swap, `PMC13006054` Marital Status column shift, `PMC4431827` dropped digit, `PMC9972756` header `n=182` vs `186`) appear consistent with honest typesetting, spreadsheet, or copy-paste errors rather than misconduct. Nevertheless, downstream automated meta-analyses and LLM extractors ingesting unverified tables would silently invert clinical blood pressures (`SBP = 76 mmHg`), misclassify significant safety differences (`p = 0.023` vs `0.47`), or pool wrong denominators (`405/391`).

By separating **deterministic hard bounds** from **missing-data/adjustment soft checks** and enforcing **100% visual verification** before drafting polite, factual author inquiries, open verification pipelines can contribute constructively to literature accuracy with near-zero false-positive burden.

### Limitations
1. Analysis was restricted to `CC-BY`/`CC0` articles in Europe PMC with retrievable JATS XML (`122/229` candidates; `87` XMLs were unavailable within REST timeout limits). Non-open-access journals and supplementary PDF-only tables were not included.
2. Registry enrollment deltas (`38` papers) can reflect legitimate protocol differences between screened/randomized cohorts, substudies (e.g., multiple papers per parent trial such as `LIVE@Home.Path` `NCT04043364`), or stale sponsor updates rather than reporting errors.

---

## 5. Data & Code Availability and Source Attributions

- Source code & full dataset repository: https://github.com/Patentas6/rct-table-verifier
- Verified findings summary & screenshots: [verified_findings.md](https://github.com/Patentas6/rct-table-verifier/blob/main/corpus/verified_findings.md)
- Full audit report & CSV summary: [alzheimers_rct_audit_report.md](https://github.com/Patentas6/rct-table-verifier/blob/main/corpus/alzheimers_rct_audit_report.md), [alzheimers_rct_summary.csv](https://github.com/Patentas6/rct-table-verifier/blob/main/corpus/alzheimers_rct_summary.csv)
- License compliance & per-article attributions: [DATA_LICENSES_AND_TERMS.md](https://github.com/Patentas6/rct-table-verifier/blob/main/corpus/DATA_LICENSES_AND_TERMS.md), [ATTRIBUTION.md](https://github.com/Patentas6/rct-table-verifier/blob/main/ATTRIBUTION.md)
- Polite author verification correspondence across the `15` confirmed papers is maintained privately to respect researchers' inboxes.

**Third-Party Data Source Attributions:** Full-text XML articles (`121` `CC-BY`/`CC-BY 4.0`, `1` `CC0 1.0`) and metadata were retrieved from Europe PMC (`https://europepmc.org/`). Open-access bibliographic metadata (`CC0 1.0`) and fallback PDFs were retrieved via OpenAlex (`https://help.openalex.org/`). Trial registry status and enrollment records were queried from ClinicalTrials.gov API v2 (`https://clinicaltrials.gov/`, used as-is per `https://clinicaltrials.gov/about-site/terms-conditions` without implying NIH/NLM endorsement).
