# All-of-Medicine Open-Access RCT Integrity Ledger (`1050` RCTs, `2025–2026`)

Automated deterministic audit of **`1050` recent `CC-BY`/`CC0` open-access RCTs** (`3757` JATS XML tables, `421` journals, `1040` unique ClinicalTrials.gov records) spanning all medical specialties (**zero AI**).

> [!NOTE]
> Automated table `HARD_ERROR` flags screen published JATS XML tables deterministically and require visual PDF/HTML inspection before confirming publication typos. Registry timing and results metrics come directly from official ClinicalTrials.gov API v2 timestamps and do not imply misconduct.

## Headline Results

- **Validated RCTs Audited:** **`1050`** (`3757` XML tables across `421` journals and `1040` unique NCTs)
- **Automated `HARD_ERROR` Table Flags:** **`197 / 1050` (`18.8%`)** papers flagged (`782` total hard-error flags)
- **Non-Prospective ClinicalTrials.gov Registration:** **`294 / 1050` (`28.0%`)** (`169` retrospective past study start + **`125` (`11.9%`) submitted after primary completion**)
- **FDAAA 12-Month Results Posting:** `81` on-time (`<=395d`), **`40` posted late (`>395d`)**, **`539` `COMPLETED >12m` without posted results**, `122` `UNKNOWN` status
- **Outcome Integrity:** `0` protocol-vs-posted-results primary outcome mismatches; `11` non-secondary papers missing their registered primary outcome in abstract (`<25%` full text)
- **Carlisle–Stouffer Baseline Clusters:** `18` trials (aggregate count only — can arise legitimately from stratified/minimized randomization and does not imply misconduct)

## Top Deterministic `HARD_ERROR` Rules Flagged

| Rule ID | Total Flags Across 1,000+ RCTs |
| :--- | :---: |
| `n_pct_mismatch` | `252` |
| `n_gt_N` | `155` |
| `clinical_scale_out_of_bounds` | `142` |
| `total_arm_sum_mismatch` | `46` |
| `pvalue_from_mean_sd_mismatch` | `41` |
| `estimate_outside_ci` | `31` |
| `pvalue_from_2x2_mismatch` | `23` |
| `pvalue_out_of_bounds` | `18` |
| `sbp_dbp_inverted` | `17` |
| `statcheck_p_mismatch` | `13` |
| `split_col_pct_mismatch` | `8` |
| `ci_implied_pvalue_mismatch` | `8` |
| `total_mean_impossible` | `6` |
| `iqr_order_inverted` | `5` |
| `duplicate_data_arm_block` | `5` |
| `ci_order_inverted` | `5` |
| `total_sd_impossible` | `3` |
| `subgroup_overflow` | `2` |
| `statcheck_inequality_violation` | `2` |

Full per-paper CSV ledger saved at [allmed_1000_summary.csv](allmed_1000_summary.csv).