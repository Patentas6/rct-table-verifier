"""Unit tests for all deterministic checks (true catches + false-positive guards)."""
from __future__ import annotations

import contextlib
import io
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from engine.cli import main as cli_main  # noqa: E402
from engine.checks.clinical import check_clinical_table  # noqa: E402
from engine.checks.counts import check_counts_table  # noqa: E402
from engine.checks.ocr_quality import check_ocr_table  # noqa: E402
from engine.checks.registry import check_registry  # noqa: E402
from engine.checks.stats import check_inline_stats, check_stats_table  # noqa: E402
from engine.models import TableData  # noqa: E402


class TestDeterministicChecks(unittest.TestCase):
    def test_n_pct_and_continuous_guard(self) -> None:
        tbl = TableData(
            table_idx=0,
            label="Table 1",
            caption="Baseline",
            headers=["Var", "Drug (N = 50)", "Placebo (N = 50)"],
            rows=[
                ["Female", "25 (50.0%)", "40 (50.0%)"],  # Placebo 40/50 = 80%, reported 50% -> HARD_ERROR
                ["Age (years)", "72.5 (6.2)", "73.1 (5.8)"],  # mean (SD) must NOT trigger n (%)
                ["Male", "26 (52.0%)", "20 (40.0%)"],  # Drug Male 26 + Female 25 = 51 > 50 -> subgroup_overflow
            ],
        )
        findings = check_counts_table(tbl)
        ids = [f.check_id for f in findings]
        self.assertIn("n_pct_mismatch", ids)
        self.assertIn("subgroup_overflow", ids)
        self.assertEqual(len([f for f in findings if f.row_label == "Age (years)"]), 0)

    def test_split_col_and_total_arm_sum(self) -> None:
        tbl = TableData(
            table_idx=0,
            label="Table 2",
            caption="Counts",
            headers=["Item", "Total (N = 100)", "Arm A (N = 50) | case", "Arm A (N = 50) | %", "Arm B (N = 50) | case", "Arm B (N = 50) | %"],
            rows=[
                ["Headache", "15", "10", "20.0", "6", "12.0"],  # 10+6=16 != 15 -> total_arm_sum_mismatch
                ["Nausea", "8", "4", "8.0", "4", "8.0"],  # exact
            ],
        )
        findings = check_counts_table(tbl)
        hard_ids = [f.check_id for f in findings if f.severity == "HARD_ERROR"]
        self.assertEqual(hard_ids, ["total_arm_sum_mismatch"])

    def test_ci_checks_and_no_mean_sd_false_positive(self) -> None:
        tbl = TableData(
            table_idx=0,
            label="Table 3",
            caption="Efficacy",
            headers=["Outcome", "Diff (95% CI)", "Mean (SD)", "P value"],
            rows=[
                ["ADAS-Cog change", "-1.2 (-0.5, -2.1)", "20.5 (4.2)", "0.04"],  # inverted CI (-0.5 > -2.1)
                ["CDR-SB change", "-0.8 (-0.4 to 0.2)", "3.5 (1.1)", "0.50"],  # est -0.8 outside [-0.4, 0.2]
                ["MMSE change", "-0.5 (-1.1 to -0.1)", "21.0 (3.0)", "0.14"],  # CI excludes 0 yet p=0.14 -> SOFT_CHECK
            ],
        )
        findings = check_stats_table(tbl)
        ids = [(f.severity, f.check_id) for f in findings]
        self.assertIn(("HARD_ERROR", "ci_order_inverted"), ids)
        self.assertIn(("HARD_ERROR", "estimate_outside_ci"), ids)
        self.assertIn(("SOFT_CHECK", "ci_pvalue_discordance"), ids)
        self.assertEqual(len([f for f in findings if f.col_label == "Mean (SD)"]), 0)

    def test_clinical_sbp_dbp_and_inverted_range_and_change_guard(self) -> None:
        tbl = TableData(
            table_idx=0,
            label="Table 1",
            caption="Clinical",
            headers=["Measure", "Arm A (n=15)", "Arm B (n=16)", "p"],
            rows=[
                ["Systolic Blood Pressure (mmHg)", "75.67 (6.99)", "76.12 (8.14)", "0.24"],
                ["Diastolic Blood Pressure (mmHg)", "125.83 (12.01)", "125.53 (11.24)", "0.65"],
                ["MMSE, mean ± SD", "7 ± 5 (0–19)", "4 ± 5 (12–0)", "0.15"],  # (12-0) min>max!
                ["MMSE change from baseline", "-1.8 (2.1)", "-0.4 (2.0)", "0.03"],  # negative change must NOT fail [0,30]!
            ],
        )
        findings = check_clinical_table(tbl)
        ids = [f.check_id for f in findings]
        self.assertEqual(ids.count("sbp_dbp_inverted"), 2)
        self.assertIn("min_max_inverted", ids)
        self.assertNotIn("clinical_scale_out_of_bounds", ids)

    def test_ocr_and_thousands_guard(self) -> None:
        tbl = TableData(
            table_idx=0,
            label="Table 1",
            caption="OCR",
            headers=["Metric", "Value", "Count"],
            rows=[
                ["ADAS", "161'0", "1,234"],  # 161'0 flagged; 1,234 NOT flagged as comma decimal
                ["p-val", "0,201", "500"],  # 0,201 flagged as comma decimal
            ],
        )
        findings = check_ocr_table(tbl)
        self.assertEqual(len(findings), 2)
        self.assertEqual([f.check_id for f in findings], ["garbled_or_rotated_number", "comma_decimal_notation"])

    def test_inline_statcheck_and_registry(self) -> None:
        txt = "Group comparison showed t(30) = 2.50, p = 0.250."
        st = check_inline_stats(txt)
        self.assertEqual(len(st), 1)
        self.assertEqual(st[0].severity, "HARD_ERROR")

        trial = {
            "protocolSection": {
                "statusModule": {"overallStatus": "COMPLETED", "primaryCompletionDateStruct": {"date": "2022-01"}},
                "designModule": {"phases": ["PHASE2"], "enrollmentInfo": {"count": 120}},
                "sponsorCollaboratorsModule": {"leadSponsor": {"name": "Test Univ"}},
                "outcomesModule": {"primaryOutcomes": []},
            },
            "hasResults": False,
        }
        _, rflags = check_registry(trial, "NCT00000001", paper_reported_n=31)
        r_ids = [f.check_id for f in rflags]
        self.assertIn("completed_without_posted_results", r_ids)
        self.assertIn("enrollment_mismatch", r_ids)

    def test_calibration_regressions(self) -> None:
        # 1. Multi-tier header N=92 874 | Control (n = 11 925) must use 11925, not 92
        # 2. Missing data pct > expected is SOFT_CHECK, while pct < expected is HARD_ERROR
        # 3. Unlabeled continuous ZBI Mean (SD) must not trigger n (%)
        tbl1 = TableData(
            table_idx=0,
            label="Table 1",
            caption="Regressions",
            headers=["Var", "Patients (N = 92 874) | Control (n = 11 925)", "Group (N = 100)", "p value [95% CI]", "r (p-value)"],
            rows=[
                ["Female", "8656 (72.6%)", "60 (75.0%)", "0.001 [0.63, 1.40]", "-0.33 (< .0001)"],
                ["Married", "1000 (8.4%)", "60 (45.0%)", "0.20 [-0.1, 0.5]", "-0.10 (0.05)"],
                ["Caregiver burden (ZBI)", "20 (10.5)", "37 (10.9)", "", ""],
            ],
        )
        c_findings = check_counts_table(tbl1)
        hard_c = [(f.row_label, f.check_id) for f in c_findings if f.severity == "HARD_ERROR"]
        soft_c = [(f.row_label, f.check_id) for f in c_findings if f.severity == "SOFT_CHECK"]
        self.assertEqual(hard_c, [("Married", "n_pct_mismatch")])  # 60/100=60% reported 45% -> HARD
        self.assertEqual(soft_c, [("Female", "possible_missing_data_or_pct_mismatch")])  # 60/80=75% -> SOFT
        self.assertEqual([f for f in c_findings if "ZBI" in f.row_label], [])

        # 4. Scientific notation p-value and r (p-value) / p value [95% CI] must not trigger out-of-bounds
        cl_findings = check_clinical_table(tbl1)
        self.assertEqual([f for f in cl_findings if f.check_id == "pvalue_out_of_bounds"], [])
        st_findings = check_stats_table(tbl1)
        self.assertEqual([f for f in st_findings if f.check_id == "estimate_outside_ci"], [])

        # 5. XML <xref ref-type="table-fn"><sup>1</sup></xref> must not turn N = 61 into N = 611
        from lxml import etree
        from engine.xml_parser import extract_jats_tables
        xml_str = b"""<article><body><table-wrap><label>T1</label><table><thead><tr>
        <th>Char</th><th>Overall, N = 61<xref ref-type="table-fn"><sup>1</sup></xref></th>
        </tr></thead><tbody><tr><td>Men</td><td>20 (33%)</td></tr></tbody></table></table-wrap></body></article>"""
        xtbls = extract_jats_tables(etree.fromstring(xml_str))
        self.assertEqual(xtbls[0].headers[1], "Overall, N = 61")
        self.assertEqual([f for f in check_counts_table(xtbls[0]) if f.severity == "HARD_ERROR"], [])

        # 6. Multi-choice table with Total (n=91) overriding col N=13, and "n, Mean (SD) | T1" / row0="P values" skipped for bounds
        tbl2 = TableData(
            table_idx=1,
            label="Table 2",
            caption="Regressions 2",
            headers=["Var", "Choices (n=13), n (%)", "n, Mean (SD) | T1", "Treatment"],
            rows=[
                ["R1", "13 (14)", "", "P values"],
                ["Total (n=91)", "91 (100)", "", ""],
                ["MoCA total", "", "45, 13.09 (5.88)", ""],
                ["Body Mass Index (mean (SD))", "", "", "0.56"],
            ],
        )
        self.assertEqual([f for f in check_counts_table(tbl2) if f.severity == "HARD_ERROR"], [])
        self.assertEqual(check_clinical_table(tbl2), [])

        # 7. Subgroup BMI threshold rows "(events, n)" and p-value columns like "P11" must not fail BMI bounds
        tbl3 = TableData(
            table_idx=2,
            label="Table 3",
            caption="Subgroups",
            headers=["Subgroup", "No. ofParticipants", "Placebo", "P11"],
            rows=[
                ["BMI < median 26.4 kg/m2 (events, n)", "1 245", "7", "0.20"],
                ["BMI, kg/m2", "200", "26.1 (3.8)", "0.02"],
            ],
        )
        self.assertEqual(check_clinical_table(tbl3), [])

    def test_deeper_biostatistics_checks(self) -> None:
        # 1. Check 14 (total_mean_impossible): true catch + consistent + median(IQR) guard
        t_mean = TableData(
            table_idx=0,
            label="Table 1",
            caption="Baseline",
            headers=["Characteristic", "Total (N=100)", "Drug (N=50)", "Placebo (N=50)"],
            rows=[
                ["Age, years (mean)", "68.2 ± 4.1", "72.4 ± 3.8", "73.1 ± 4.0"],  # impossible: 68.2 < 72.4
                ["MMSE score", "22.5 ± 2.1", "22.1 ± 2.0", "22.9 ± 2.2"],         # exact pooled mean
                ["CDR median (IQR)", "1.0 (0.5)", "1.5 (0.5)", "1.5 (1.0)"],       # median skipped
            ],
        )
        f_mean = check_stats_table(t_mean)
        hard_mean = [f for f in f_mean if f.check_id == "total_mean_impossible" and f.severity == "HARD_ERROR"]
        self.assertEqual(len(hard_mean), 1)
        self.assertEqual(hard_mean[0].row_label, "Age, years (mean)")

        # 2. Check 15 (pvalue_from_mean_sd_mismatch): true catch + Student/Welch rounding pass + SE & ANCOVA guards
        t_msd = TableData(
            table_idx=0,
            label="Table 1",
            caption="Demographics",
            headers=["Var", "Drug (N=50)", "Placebo (N=50)", "p-value"],
            rows=[
                ["Age, years", "72.1 ± 5.0", "72.2 ± 5.1", "0.002"],   # t-test p~0.92 vs 0.002 -> HARD_ERROR
                ["MMSE score", "22.0 ± 3.0", "23.2 ± 3.0", "0.048"],   # consistent t-test p=0.0483 -> PASS
                ["BMI adjusted, kg/m2", "25.0 ± 3.0", "25.1 ± 3.0", "0.004"],  # adjusted row skipped
            ],
        )
        f_msd = [f for f in check_stats_table(t_msd) if f.check_id == "pvalue_from_mean_sd_mismatch"]
        self.assertEqual(len(f_msd), 1)
        self.assertEqual(f_msd[0].row_label, "Age, years")

        # SE cue & non-parametric footnote must suppress Check 15
        t_se = TableData(
            table_idx=1,
            label="Table 2",
            caption="Scores (mean ± SE)",
            headers=["Var", "Drug (N=50)", "Placebo (N=50)", "p-value"],
            rows=[["ADAS-Cog", "18.0 ± 0.5", "19.5 ± 0.5", "0.25"]],
            footnotes="P-values from Mann-Whitney U test.",
        )
        self.assertEqual([f for f in check_stats_table(t_se) if "pvalue_from_mean_sd" in f.check_id], [])

        # 3. Check 16 (pvalue_from_2x2_mismatch): true catch + RxC multi-row guard + missing-data % guard
        t_2x2 = TableData(
            table_idx=0,
            label="Table 1",
            caption="Baseline",
            headers=["Var", "Drug (N=50)", "Placebo (N=50)", "p value"],
            rows=[
                ["Female, n (%)", "25 (50.0)", "25 (50.0)", "0.001"],   # identical 50% vs 50%, p=1.0 -> HARD_ERROR
                ["APOE e4+", "30 (60.0)", "15 (30.0)", "0.003"],        # 30/50 vs 15/50 Chi2 p=0.0026 -> PASS
                ["High school", "10 (20.0)", "20 (40.0)", "0.09"],      # RxC first row (next has counts & empty p) -> SKIP
                ["College", "25 (50.0)", "20 (40.0)", ""],              # RxC sibling -> SKIP
                ["Graduate", "15 (30.0)", "10 (20.0)", ""],             # RxC sibling -> SKIP
                ["Smoking", "10 (25.0)", "10 (25.0)", "0.01"],          # missing denominator (10/50=20% != 25%) -> SKIP
            ],
        )
        f_2x2 = [f for f in check_stats_table(t_2x2) if f.check_id == "pvalue_from_2x2_mismatch"]
        self.assertEqual(len(f_2x2), 1)
        self.assertEqual(f_2x2[0].row_label, "Female, n (%)")

        # 4. Regression guards: modeled Between-group-difference/OR CI table & paired dyad columns suppress 2x2 check
        t_or_ci = TableData(
            table_idx=1,
            label="Table 2",
            caption="Responder analyses",
            headers=["Arm", "Var", "PBO (N=176)", "M4.5 (N=182)", "Between group difference", "P value"],
            rows=[
                ["", "Responder analyses", "Response rate", "", "Odds Ratio (95% CI)", ""],
                ["", "CIBIC-plus", "36 (20.5%)", "47 (25.8%)", "1.71 [1.02, 2.85]", "0.040"],
            ],
        )
        self.assertEqual([f for f in check_stats_table(t_or_ci) if "pvalue_from_2x2" in f.check_id], [])

        t_dyad = TableData(
            table_idx=2,
            label="Table 3",
            caption="Dyad experience",
            headers=["Item", "PwD | n = 50", "Cg | n = 51", "p-value"],
            rows=[
                ["Not in use", "7 (14.0%)", "12 (23.5%)", "<0.001"],
            ],
        )
        self.assertEqual([f for f in check_stats_table(t_dyad) if "pvalue_from_2x2" in f.check_id], [])

        t_rowspan = TableData(
            table_idx=3,
            label="Table 4",
            caption="Demographics",
            headers=["Var", "Int (n = 18)", "Ctrl (n = 18)", "p"],
            rows=[
                ["Marital Status", "", "", ".216"],
                ["Married", "10 (55.6%)", "14 (77.8%)", ".216"],
                ["Widowed", "6 (33.3%)", "4 (22.2%)", ".216"],
                ["Separated", "2 (11.1%)", "0", ".216"],
            ],
        )
        self.assertEqual([f for f in check_stats_table(t_rowspan) if "pvalue_from_2x2" in f.check_id], [])

    def test_ci_implied_pvalue_and_total_sd_impossible(self) -> None:
        # Check 17: Altman-Bland CI-implied p-value catches impossible p, passes consistent OR, skips 97.5% CI & Bonferroni
        t_ab = TableData(
            table_idx=0,
            label="Table 2",
            caption="Primary and secondary outcomes",
            headers=["Outcome", "Effect (95% CI)", "p value"],
            rows=[
                ["Mean diff MMSE", "0.20 (-1.80 to 2.20)", "0.002"],   # symmetric around 0.2, width=4 => p~0.84 vs 0.002 -> HARD_ERROR
                ["Odds ratio response", "1.96 (1.11 to 3.46)", "0.020"], # log OR consistent (~0.020) -> PASS
                ["Hazard ratio wide", "1.40 (0.80 to 2.45)", "0.01"],   # includes 1 widely (p>0.2) vs p=0.01 -> HARD_ERROR
                ["Beta (97.5% CI)", "0.50 (-0.20 to 1.20)", "0.01"],    # 97.5% CI excluded -> SKIP
                ["Mean diff (Bonferroni)", "0.20 (-1.80 to 2.20)", "0.01"],  # Bonferroni excluded -> SKIP
                ["Intraclass Correlation Coefficient (95% CI)", "0.73 (0.62 to 0.80)", "0.673"],  # ICC excluded -> SKIP
            ],
        )
        ab_hits = [f for f in check_stats_table(t_ab) if f.check_id == "ci_implied_pvalue_mismatch"]
        self.assertEqual(len(ab_hits), 2)
        self.assertEqual([h.row_label for h in ab_hits], ["Mean diff MMSE", "Hazard ratio wide"])

        t_anova = TableData(
            table_idx=1,
            label="Table 7",
            caption="Responsiveness",
            headers=["Group", "Mean Change (95% CI)", "ANOVA/t-test (p-value)"],
            rows=[["Improvement", "0.40 (-0.24 to 1.05)", "<0.001"]],
        )
        self.assertEqual([f for f in check_stats_table(t_anova) if f.check_id == "ci_implied_pvalue_mismatch"], [])

        # Check 18: Law of Total Variance catches impossible Total SD=1.0 while consistent pooled SD & SE cue pass
        t_sd = TableData(
            table_idx=0,
            label="Table 1",
            caption="Baseline",
            headers=["Var", "Total (N=100)", "Drug (N=50)", "Placebo (N=50)"],
            rows=[
                ["MMSE", "22.0 ± 1.0", "21.0 ± 5.0", "23.0 ± 5.2"],  # exact pooled SD ~ 5.17, Total says 1.0 -> HARD_ERROR
                ["Age", "72.0 ± 5.1", "71.0 ± 5.0", "73.0 ± 5.0"],   # exact pooled SD = sqrt((49*25+49*25+50*1+50*1)/99)=5.075 -> PASS
                ["GDS (SE)", "5.0 ± 1.0", "5.0 ± 2.0", "5.0 ± 2.0"], # SE cue -> SKIP
            ],
        )
        sd_hits = [f for f in check_stats_table(t_sd) if f.check_id == "total_sd_impossible"]
        self.assertEqual(len(sd_hits), 1)
        self.assertEqual(sd_hits[0].row_label, "MMSE")

        # Wave 4 regression guards: regression B column, composite Composite (df, p-Value) col, & per-row valid-N Total col
        t_reg = TableData(
            table_idx=0,
            label="Table 3",
            caption="Linear regression",
            headers=["Var", "B", "df, p-Value"],
            rows=[["Age (years)", "-0.03", "2, 0.00"]],
        )
        self.assertEqual(check_clinical_table(t_reg), [])

        t_per_row_n = TableData(
            table_idx=1,
            label="Table 2",
            caption="Population characteristics",
            headers=["Characteristic", "Total (N = 112)", "Int (n = 59)", "Ctrl (n = 53)", "p"],
            rows=[
                ["Age (y)", "112", "70.51 (4.86)", "70.60 (4.64)", ".85"],
                ["Women, n (%)", "112", "24 (41)", "30 (57)", ".09"],
                ["Body mass index (kg/m2)", "109", "27.70 (3.76)", "26.88 (3.52)", ".24"],
            ],
        )
        self.assertEqual([f for f in check_counts_table(t_per_row_n) if f.severity == "HARD_ERROR"], [])
        self.assertEqual(check_clinical_table(t_per_row_n), [])

    def test_cli_audit_xml_smoke(self) -> None:
        xml_sample = """<article><front><journal-meta><journal-title-group><journal-title>Test J</journal-title></journal-title-group></journal-meta>
        <article-meta><article-id pub-id-type="pmc">PMC9999999</article-id><title-group><article-title>Smoke Trial</article-title></title-group>
        <pub-date><year>2025</year></pub-date></article-meta></front>
        <body><p>Registered as NCT01234567.</p>
        <table-wrap><label>Table 1</label><table><thead><tr><th>Var</th><th>Arm (n = 50)</th></tr></thead>
        <tbody><tr><td>Female, n (%)</td><td>55 (50.0%)</td></tr></tbody></table></table-wrap></body></article>"""
        with tempfile.TemporaryDirectory() as tmp:
            xp = Path(tmp) / "smoke.xml"
            xp.write_text(xml_sample, encoding="utf-8")
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                rc = cli_main([str(xp), "--json"])
            self.assertEqual(rc, 0)
            self.assertIn("n_gt_N", buf.getvalue())


if __name__ == "__main__":
    unittest.main()
