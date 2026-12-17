# Multi-Cohort ClinicalTrials.gov Registration & Outcome-Integrity Audit (`279` Open-Access RCTs)

Automated deterministic cross-check comparing **`279` published open-access RCTs** (`266` cohort-unique NCT links; `265` globally unique NCTs) against official **ClinicalTrials.gov API v2** registration dates, 12-month results posting timestamps, posted protocol-vs-results primary outcomes, and published paper abstracts/full text (**zero AI**).

> [!NOTE]
> Every indicator below reflects objective registry timestamps or deterministic text/schema checks. Retrospective registration, late results posting, or abstract-level outcome differences can reflect administrative updates, secondary sub-studies, or multi-paper reporting workflows rather than misconduct.

## Combined Summary (`279` Validated RCTs)

- **Non-prospective registration (`>30`d exact / `>60`d month-only past start):** **`74 / 279` (`26.5%`)** (`42` retrospective + **`32` submitted after primary completion**)
- **Prospective registration:** `204 / 279` (`73.1%`)
- **12-Month Results Posting (`FDAAA` benchmark):** `51` posted within `<=395` days, **`34` posted late (`>395` days past primary completion)**, and **`131` marked `COMPLETED >12` months without posted results** (`33` `UNKNOWN` status)
- **Protocol vs. Results Primary Outcome Mismatch (among `85` papers with posted results):** **`0`**
- **Registered Primary Outcome Absent in Published Abstract (`<25%` full-text coverage, non-secondary titles):** **`1`**
- **Enrollment Discrepancies (`>25%` delta vs Table 1 `N`):** `92`

## Per-Cohort Breakdown

| Cohort | RCTs (`NCTs`) | Prospective | Retrospective | Registered After Completion | Results On-Time (`<=395d`) | Results Late (`>395d`) | `COMPLETED >12m` No Results | Protocol vs Results Mismatch | Primary Outcome Absent in Paper |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Alzheimer's & Dementia (2015–2026)** | `122` (`114`) | `84` | `25` | `13` | `20` | `13` | `63` | `0` | `0` |
| **Parkinson's Disease (2015–2026)** | `84` (`80`) | `51` | `14` | `19` | `5` | `11` | `50` | `0` | `1` |
| **Cross-Medicine Phase 3 (2024–2026)** | `73` (`72`) | `69` | `3` | `0` | `26` | `10` | `18` | `0` | `0` |
| **Combined Total** | **`279` (`266`)** | **`204`** | **`42`** | **`32`** | **`51`** | **`34`** | **`131`** | **`0`** | **`1`** |

## Representative Verified Examples (Timestamped ClinicalTrials.gov v2 Records)

### Registered After Primary Completion (`registered_after_completion`)
- **`PMC11888014` / `NCT06717971`** (*Journal of medical Internet research*, 2025): `FirstSubmit=2024-11-30 vs PrimaryCompletion=2024-06-18` — Trial record was first submitted 165 days after primary completion date (exceeds 30-day grace margin).
- **`PMC10898038` / `NCT06163716`** (*Alzheimer's research & therapy*, 2024): `FirstSubmit=2023-11-23 vs PrimaryCompletion=2020-03-01` — Trial record was first submitted 1362 days after primary completion date (exceeds 30-day grace margin).
- **`PMC11046341` / `NCT05172687`** (*JAMA network open*, 2024): `FirstSubmit=2021-12-13 vs PrimaryCompletion=2018-12-31` — Trial record was first submitted 1078 days after primary completion date (exceeds 30-day grace margin).
- **`PMC9531625` / `NCT05168098`** (*Frontiers in psychology*, 2022): `FirstSubmit=2021-12-08 vs PrimaryCompletion=2020-08-31` — Trial record was first submitted 464 days after primary completion date (exceeds 30-day grace margin).
- **`PMC10666448` / `NCT05787028`** (*BMC medicine*, 2023): `FirstSubmit=2023-03-01 vs PrimaryCompletion=2020-05-31` — Trial record was first submitted 1004 days after primary completion date (exceeds 30-day grace margin).

### Retrospective Registration After Study Start (`retrospective_registration`)
- **`PMC13546512` / `NCT06179667`** (*BMC geriatrics*, 2026): `FirstSubmit=2023-11-27 vs Start=2023-07-01` — Trial was registered retrospectively 149 days after study start date (exceeds 30-day grace margin).
- **`PMC13501581` / `NCT02236416`** (*Frontiers in aging*, 2026): `FirstSubmit=2014-09-03 vs Start=2011-05` — Trial was registered retrospectively 1221 days after study start date (exceeds 60-day grace margin).
- **`PMC13451873` / `NCT03325699`** (*Journal of medical Internet research*, 2026): `FirstSubmit=2017-10-26 vs Start=2016-12-03` — Trial was registered retrospectively 327 days after study start date (exceeds 30-day grace margin).
- **`PMC13071408` / `NCT05186090`** (*Age and ageing*, 2026): `FirstSubmit=2021-10-17 vs Start=2021-01-02` — Trial was registered retrospectively 288 days after study start date (exceeds 30-day grace margin).
- **`PMC12349711` / `NCT04628702`** (*PloS one*, 2025): `FirstSubmit=2020-10-28 vs Start=2020-02-18` — Trial was registered retrospectively 253 days after study start date (exceeds 30-day grace margin).

### Late Results Submission >12 Months Past Completion (`late_results_reporting`)
- **`PMC13123222` / `NCT04229446`** (*BMC geriatrics*, 2026): `ResultsSubmit=2022-02-04 (548d after 2020-08-05)` — Results were first submitted 548 days after primary completion date (>395 days / >12 months + 30-day grace).
- **`PMC7489025` / `NCT01453569`** (*Alzheimer's research & therapy*, 2020): `ResultsSubmit=2014-11-13 (469d after 2013-08)` — Results were first submitted 469 days after primary completion date (>395 days / >12 months + 30-day grace).
- **`PMC10287562` / `NCT03186989`** (*Nature medicine*, 2023): `ResultsSubmit=2023-10-31 (537d after 2022-05-12)` — Results were first submitted 537 days after primary completion date (>395 days / >12 months + 30-day grace).
- **`PMC12994566` / `NCT01998841`** (*The Lancet. Neurology*, 2026): `ResultsSubmit=2023-07-11 (476d after 2022-03-22)` — Results were first submitted 476 days after primary completion date (>395 days / >12 months + 30-day grace).
- **`PMC13012235` / `NCT06785857`** (*JMIR mHealth and uHealth*, 2026): `ResultsSubmit=2025-01-21 (873d after 2022-09-01)` — Results were first submitted 873 days after primary completion date (>395 days / >12 months + 30-day grace).

### Protocol vs. Posted Results Primary Outcome Difference (`protocol_vs_results_outcome_mismatch`)
- *No flagged cases in sample.*

### Registered Primary Outcome Missing From Abstract & <25% Full Text (`primary_outcome_missing_from_paper`)
- **`PMC8399749` / `NCT03741959`** (*Journal of personalized medicine*, 2021): `Abstract=0, FullText=1/6 tokens` — Distinctive terms for registered primary outcome 'Changes in the degrees of trunk deviation in the sagittal and coronal plane.' were not matched in the abstract and covered <25% in full text (1/6 tokens); screens for unreported/switched primary outcomes or unlabeled secondary publications and does not imply misconduct.
