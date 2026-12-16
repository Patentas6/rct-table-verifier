# RCT Table Verifier (`v0.2.0`)

**A 100% deterministic, zero-LLM pre-submission & literature verification engine for clinical trial tables (`.docx`, `.xlsx`, and JATS `.xml`) and ClinicalTrials.gov alignment.**

Every single `HARD_ERROR` flag is grounded purely in exact arithmetic, interval rounding bounds (`±0.5 ULP`), classical test-family envelopes (`Student/Welch`, `Pearson/Yates/Fisher`, `Normal/t`), Law of Total Variance, Altman–Bland CI checks, physiological bounds, and `statcheck` — with **no generative AI or LLM inference inside the verification pipeline**.

> [!NOTE]
> Software development of this Python codebase was AI-assisted; the runtime verification engine itself is **100% deterministic Python/SciPy**, and **every `HARD_ERROR` finding in the benchmark corpus (`15/15` flagged papers)** was independently confirmed verbatim by human visual inspection of published PDFs or open-access PubMed Central pages.

---

## Verified Benchmark Results (`2015–2026` Alzheimer's & Dementia `CC-BY`/`CC0` RCTs)

Across the complete `2015–2026` Europe PMC `CC-BY`/`CC0` candidate pool (`229` screened articles → **`122` validated completed RCT results papers**, **`415` JATS XML tables**, **`114` unique ClinicalTrials.gov trials**, `0` remaining candidates):

| Metric | Verified Result | Notes |
| :--- | :---: | :--- |
| **Papers with `>= 1` `HARD_ERROR`** | **`15 / 122` (`12.3%`)** | **`38` verified hard errors (`15/15` visually confirmed verbatim by eye)** |
| **Papers with `>= 1` `REGISTRY_FLAG`** | **`92 / 122` (`75.4%`)** | `63` completed >12mo with no results posted, `15` `UNKNOWN` status, `38` enrollment mismatches (`>25%`) |
| **`SOFT_CHECK`s / `OCR_WARNING`s** | `270` / `2` | Separated cleanly from hard bounds (minor rounding `0.1–1.0 pp`, possible missing-data `%` shifts) |
| **Unit Tests** | **`13 / 13` passing** | Tested regression guards + `.docx`, `.xlsx`, and offline HTML pre-submission QC reports |

See the full write-up in [corpus/preprint_meta_research_note.md](corpus/preprint_meta_research_note.md) and paper-by-paper visual evidence in [corpus/verified_findings.md](corpus/verified_findings.md) + [corpus/pdf_verification/](corpus/pdf_verification/).

---

## Quickstart

### 1. Install
```bash
git clone https://github.com/Patentas6/rct-table-verifier.git
cd rct-table-verifier
python -m venv .venv
# Activate .venv, then:
pip install -e .
```

### 2. Run Deterministic Unit Tests
```bash
python -m unittest discover -s engine/tests -v
```

### 3. Pre-Submission QC on Word (`.docx`), Excel (`.xlsx`), or JATS `.xml`
All checks run **100% locally and offline** (never uploading confidential unpublished manuscripts):
```bash
# Check an unpublished Word manuscript and generate an offline HTML QC report
python -m engine.cli manuscript_draft.docx --report-html qc_report.html

# Check an Excel statistical table workbook
python -m engine.cli trial_tables.xlsx --report-html tables_qc.html

# Check a JATS XML paper with optional ClinicalTrials.gov API v2 JSON or JSON output
python -m engine.cli path/to/paper.xml --trial-json path/to/NCT12345678.json --json
```

---

## Implemented Deterministic Checks (`18` Rules)

- **Counts & Totals (`engine/checks/counts.py`)**: `n_gt_N`, impossible low `%` (`n_pct_mismatch` with missing-data separation), split-column `| n | % |`, `Total == sum(arms)` (skipping per-row valid-`N` columns), `Male + Female > N` overflow.
- **Biostatistics & Distributions (`engine/checks/stats.py`)**: inverted CIs (`low > high`), point estimates outside CI, GRIM test on integer cognitive scales, CI-vs-*p* discordance, inline `statcheck` (`t`, `F`, `χ²`), `total_mean_impossible`, Law of Total Variance `total_sd_impossible`, Altman–Bland `ci_implied_pvalue_mismatch`, `pvalue_from_mean_sd_mismatch` (`±0.5 ULP` + Student/Welch), and `pvalue_from_2x2_mismatch` (`±0.5 ULP` + Pearson/Yates/Fisher + `rowspan` RxC/paired-dyad/ANCOVA guards).
- **Clinical & Formatting (`engine/checks/clinical.py`, `ocr_quality.py`)**: Systolic < Diastolic BP swaps, inverted min–max & IQR bounds, physiological/scale bounds (`MMSE/MoCA`, `BMI`, `Age`, `p in [0, 1]`), comma decimal & garbled OCR artifact detection.
- **Registry Alignment (`engine/checks/registry.py`)**: ClinicalTrials.gov >12-month results overdue, `UNKNOWN` status despite publication, and `>25%` enrollment deltas.

---

## Licensing & Attribution

- **Verification Engine (`engine/`)**: MIT License ([LICENSE](LICENSE)) — Copyright (c) 2026 Nikolas Panagiotou.
- **Derived Audit Corpus (`corpus/`)**: Built strictly from **`121` `CC-BY`/`CC-BY 4.0`** articles and **`1` `CC0 1.0`** article (`0` `CC-BY-NC` or `CC-BY-ND`). Full per-article citations, DOIs, and data source notices (Europe PMC, OpenAlex, ClinicalTrials.gov) are recorded in [ATTRIBUTION.md](ATTRIBUTION.md) and [corpus/DATA_LICENSES_AND_TERMS.md](corpus/DATA_LICENSES_AND_TERMS.md).
