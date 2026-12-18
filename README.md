# RCT Table Verifier (`v0.4.0`)

**A 100% deterministic, zero-LLM pre-submission & literature verification engine for clinical trial tables (`.docx`, `.xlsx`, and JATS `.xml`) and ClinicalTrials.gov alignment.**

> **Try it in your browser (Zero Upload / Zero AI):** **[Live Interactive Web Demo & 1,050-RCT Ledger (`patentas6.github.io/rct-table-verifier`)](https://patentas6.github.io/rct-table-verifier/)** — or download the **[1-Click Windows App (`RCT_Table_Verifier.exe`, v0.4.0)](https://github.com/Patentas6/rct-table-verifier/releases/tag/v0.4.0)** (no Python setup required).

Every single `HARD_ERROR` flag is grounded purely in exact arithmetic, interval rounding bounds (`±0.5 ULP`), classical test-family envelopes (`Student/Welch`, `Pearson/Yates/Fisher`, `Normal/t`), Law of Total Variance, Altman–Bland CI checks, physiological bounds, and `statcheck` — with **no generative AI or LLM inference inside the verification pipeline**.

> [!NOTE]
> Software development of this Python codebase was AI-assisted; the runtime verification engine itself is **100% deterministic Python/SciPy**, and every showcased `HARD_ERROR` finding in the verified sets (`15/15` Alzheimer's papers + `9/9` targeted top Parkinson's & Phase 3 papers) was independently confirmed verbatim by human visual inspection of published PDFs or open-access PubMed Central pages.

---

## Multi-Cohort Benchmark Results (`279` Validated `CC-BY`/`CC0` RCTs)

Across three complete, non-overlapping Europe PMC `CC-BY`/`CC0` RCT cohorts (**`279` validated completed RCT results papers**, **`910` JATS XML tables**, **`266` unique ClinicalTrials.gov records**):

| Cohort | Validated RCTs (`XML` Tables) | `HARD_ERROR` Papers (`Visual Verified`) | `REGISTRY_FLAG` Papers | Details & Evidence |
| :--- | :---: | :---: | :---: | :--- |
| **Alzheimer's & Dementia (`2015–2026`)** | `122` (`415` tables) | **`15 / 122` (`12.3%`)** (`15/15` verified) | `92 / 122` (`75.4%`) | [verified_findings.md](corpus/verified_findings.md) · [Audit Report](corpus/alzheimers_rct_audit_report.md) |
| **Parkinson's Disease (`2015–2026`)** | `84` (`266` tables) | **`13 / 84` (`15.5%`)** (`4/4` top verified) | `73 / 84` (`86.9%`) | [verified_findings.md](corpus_parkinsons/verified_findings.md) · [Audit Report](corpus_parkinsons/parkinsons_rct_audit_report.md) |
| **Cross-Medicine `Phase 3` (`2024–2026`)** | `73` (`229` tables) | **`7 / 73` (`9.6%`)** (`5/5` top verified) | `45 / 73` (`61.6%`) | [verified_findings.md](corpus_phase3/verified_findings.md) · [Audit Report](corpus_phase3/phase3_rct_audit_report.md) |

- **All-of-Medicine Live Public Ledger (`1,050` RCTs, `2025–2026`):** Deterministic screening across **`1,050` open-access RCTs (`3,757` tables across `421` journals & `1,040` unique NCTs)** ([allmed_1000_audit_report.md](corpus_allmed/allmed_1000_audit_report.md) · [CSV Ledger](corpus_allmed/allmed_1000_summary.csv)) — flagging **`197/1,050` (`18.8%`)** automated table `HARD_ERROR` papers, **`294/1,050` (`28.0%`)** non-prospective ClinicalTrials.gov registrations (`125` submitted after primary completion), and **`539`** overdue unreported trials (`>12` months), searchable live in Tab 4 of the [Web Demo](https://patentas6.github.io/rct-table-verifier/).
- **Registration & Outcome Integrity (`279` RCTs):** Deterministic audit of registration timing (`74/279` = `26.5%` non-prospective, including `32` submitted after primary completion), FDAAA 12-month results timeliness (`34` late, `131` completed `>12m` without results), and registered-vs-posted primary outcomes ([corpus/registry_outcome_audit_report.md](corpus/registry_outcome_audit_report.md)) — also try the **Live NCT Integrity Checker** directly on the [Web Demo](https://patentas6.github.io/rct-table-verifier/).
- **Unit Tests:** **`27 / 27` passing** (including headless `--self-test` verification inside the standalone Windows `.exe`, registration timing, FDAAA timeliness, outcome alignment, offline desktop app & Excel workbook export, `.docx`/`.xlsx`/HTML pre-submission QC reports, Carlisle–Stouffer, GRIMMER, copy-paste duplication, and cross-specialty regressions).
- **Weekly Watchdog:** Automated weekly scanner ([engine/watchdog.py](engine/watchdog.py) + [.github/workflows/weekly_watchdog.yml](.github/workflows/weekly_watchdog.yml)) for newly published Europe PMC `CC-BY` RCTs.

See the upgraded **`279`-trial** write-up in [corpus/preprint_meta_research_note.md](corpus/preprint_meta_research_note.md) and visual PDF/PMC evidence across [corpus/pdf_verification/](corpus/pdf_verification/) and [corpus_parkinsons/pdf_verification/](corpus_parkinsons/pdf_verification/).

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

### 3. 1-Click Windows `.exe` & Offline Desktop App (No Terminal or Python Required)
Download **[`RCT_Table_Verifier.exe` (`v0.4.0` Release)](https://github.com/Patentas6/rct-table-verifier/releases/tag/v0.4.0)** directly and double-click to audit `.docx`, `.xlsx`, or `.xml` files 100% offline with zero Python setup *(note: unsigned open-source Windows executables may trigger a Microsoft Defender SmartScreen prompt on first run; verify the `SHA-256` hash in `SHA256SUMS.txt` on the release page before launching)*.

From source, you can also double-click **[Launch_RCT_Verifier.bat](Launch_RCT_Verifier.bat)** on Windows (or drag and drop a `.docx`, `.xlsx`, or `.xml` file onto it), or run from Python on any OS:
```bash
python -m engine.desktop_app
```
Inside the desktop window (**100% offline · uses no AI · zero data leaves your PC**), choose any Word or Excel trial table file to inspect flagged cells immediately, open a visual HTML QC report, or export a multi-sheet `.xlsx` workbook ([engine/export_tables.py](engine/export_tables.py)) containing `QC_Summary` plus color-highlighted `Table_N` worksheets (`export_verified_workbook`).

### 4. CLI Pre-Submission QC on Word (`.docx`), Excel (`.xlsx`), or JATS `.xml`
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

## Implemented Deterministic Checks (`21` Rules)

- **Counts & Totals (`engine/checks/counts.py`)**: `n_gt_N`, impossible low `%` (`n_pct_mismatch` with missing-data separation), split-column `| n | % |`, `Total == sum(arms)` (skipping per-row valid-`N` columns), `Male + Female > N` overflow.
- **Biostatistics & Distributions (`engine/checks/stats.py`)**: inverted CIs (`low > high`), point estimates outside CI, GRIM test on integer cognitive scales, CI-vs-*p* discordance, inline `statcheck` (`t`, `F`, `χ²`), `total_mean_impossible`, Law of Total Variance `total_sd_impossible`, Altman–Bland `ci_implied_pvalue_mismatch`, `pvalue_from_mean_sd_mismatch` (`±0.5 ULP` + Student/Welch), and `pvalue_from_2x2_mismatch` (`±0.5 ULP` + Pearson/Yates/Fisher + `rowspan` RxC/paired-dyad/ANCOVA guards).
- **Clinical & Formatting (`engine/checks/clinical.py`, `ocr_quality.py`)**: Systolic < Diastolic BP swaps, inverted min–max & IQR bounds, physiological/scale bounds (`MMSE/MoCA`, `BMI`, `Age`, `p in [0, 1]`), comma decimal & garbled OCR artifact detection.
- **Integrity & Duplication (`engine/checks/integrity.py`)**: `duplicate_data_row_block`, `duplicate_data_arm_block`, `baseline_carlisle_stouffer_extreme` (Carlisle–Stouffer baseline *p*-value synthesis), and `grimmer_impossible_sd` (GRIMMER SD possibility check).
- **Registry Alignment (`engine/checks/registry.py`)**: ClinicalTrials.gov >12-month results overdue, `UNKNOWN` status despite publication, and `>25%` enrollment deltas.

---

## Licensing & Attribution

- **Verification Engine (`engine/`)**: MIT License ([LICENSE](LICENSE)) — Copyright (c) 2026 Nikolas Panagiotou.
- **Derived Audit Corpus (`corpus/`)**: Built strictly from **`121` `CC-BY`/`CC-BY 4.0`** articles and **`1` `CC0 1.0`** article (`0` `CC-BY-NC` or `CC-BY-ND`). Full per-article citations, DOIs, and data source notices (Europe PMC, OpenAlex, ClinicalTrials.gov) are recorded in [ATTRIBUTION.md](ATTRIBUTION.md) and [corpus/DATA_LICENSES_AND_TERMS.md](corpus/DATA_LICENSES_AND_TERMS.md).
