"""Unit tests for v0.3.0 calibration regressions and high-impact integrity checks."""
from __future__ import annotations

import unittest

from engine.checks import (
    check_clinical_table,
    check_counts_table,
    check_integrity_table,
)
from engine.models import TableData


class TestCalibrationAndIntegrity(unittest.TestCase):
    def test_parkinsons_calibration_regressions(self) -> None:
        tbl_counts = TableData(
            table_idx=0,
            label="Table 1",
            caption="Baseline demographics and clinical characteristics",
            headers=["Parameter", "Col_1", "NLX-112 (n = 18)", "Placebo (n = 9)", "pa", "pª"],
            rows=[
                ["LEDD (mg)", "Mean (SD)", "1134 (439)", "1759 (1095)", "0.52", "0.41"],
                ["Bradykinesia", "", "4.5 (4.6)", "4 (4.5)", "0.98", "0.99"],
                ["Body mass index, kg/m2", "", "26.8 (4.5)", "25.1 (4.1)", "0.12", "0.121"],
            ],
        )
        self.assertEqual([], [f for f in check_counts_table(tbl_counts) if f.severity == "HARD_ERROR"])
        self.assertEqual([], [f for f in check_clinical_table(tbl_counts) if f.severity == "HARD_ERROR"])

        tbl_stats_and_iqr = TableData(
            table_idx=2,
            label="Table 3",
            caption="Characteristics at baseline (median and IQR) and ANOVA",
            headers=[
                "Outcome",
                "Control (n = 17)",
                "Control (n = 17)",
                "Statistical test",
                "U / X 2",
                "χ22 (P value)",
                "Time | F",
                "Time | p",
                "Time | η2p",
            ],
            rows=[
                ["BMI", "25.00", "5.50", "0.08", "102.50", "14.8 (.001)", "91.17", "< 0.001*", "0.72"],
                ["MMSE", "27.93 (1.10)", "26.56 (3.46)", "-0.23", "102.50", "2.4 (.30)", "55.39", "0.055", "0.45"],
            ],
        )
        self.assertEqual([], [f for f in check_clinical_table(tbl_stats_and_iqr) if f.severity == "HARD_ERROR"])

    def test_duplicate_data_row_block(self) -> None:
        tbl_dup = TableData(
            table_idx=1,
            label="Table 2",
            caption="Secondary outcomes",
            headers=["Variable", "Arm A (n=30)", "Arm B (n=30)", "Arm C (n=30)", "p-value"],
            rows=[
                ["MMSE total", "24.13 ± 3.21", "23.87 ± 3.45", "24.02 ± 3.10", "0.84"],
                ["MoCA total", "24.13 ± 3.21", "23.87 ± 3.45", "24.02 ± 3.10", "0.84"],
                ["GDS score", "4.10 ± 1.20", "4.20 ± 1.30", "4.05 ± 1.15", "0.91"],
            ],
        )
        ids = {f.check_id for f in check_integrity_table(tbl_dup)}
        self.assertIn("duplicate_data_row_block", ids)

        tbl_generic = TableData(
            table_idx=0,
            label="Table 1",
            caption="Categorical comorbidities",
            headers=["Condition", "Arm A (n=30)", "Arm B (n=30)", "Arm C (n=30)"],
            rows=[
                ["Yes", "10 (33.3%)", "12 (40.0%)", "11 (36.7%)"],
                ["No", "20 (66.7%)", "18 (60.0%)", "19 (63.3%)"],
                ["Mild", "0 (0.0%)", "0 (0.0%)", "0 (0.0%)"],
                ["Moderate", "0 (0.0%)", "0 (0.0%)", "0 (0.0%)"],
            ],
        )
        ids_clean = {f.check_id for f in check_integrity_table(tbl_generic)}
        self.assertNotIn("duplicate_data_row_block", ids_clean)

    def test_duplicate_data_arm_block(self) -> None:
        tbl_dup_arm = TableData(
            table_idx=0,
            label="Table 1",
            caption="Baseline",
            headers=["Variable", "Drug (n=40)", "Placebo (n=40)", "p"],
            rows=[
                ["Age (years)", "71.42 ± 5.13", "71.42 ± 5.13", "0.99"],
                ["MMSE", "22.15 ± 2.84", "22.15 ± 2.84", "0.99"],
                ["Weight (kg)", "68.30 ± 9.41", "68.30 ± 9.41", "0.99"],
                ["Education (years)", "12.40 ± 3.05", "12.40 ± 3.05", "0.99"],
            ],
        )
        ids = {f.check_id for f in check_integrity_table(tbl_dup_arm)}
        self.assertIn("duplicate_data_arm_block", ids)

    def test_carlisle_stouffer_baseline(self) -> None:
        tbl_identical = TableData(
            table_idx=0,
            label="Table 1",
            caption="Baseline demographic and clinical characteristics",
            headers=["Characteristic", "Intervention (n = 50)", "Control (n = 50)"],
            rows=[
                ["Age (years)", "70.00 ± 5.00", "70.00 ± 5.00"],
                ["BMI (kg/m2)", "25.00 ± 3.00", "25.00 ± 3.00"],
                ["Education (years)", "12.00 ± 2.50", "12.00 ± 2.50"],
                ["Sleep duration (hours)", "7.10 ± 1.20", "7.10 ± 1.20"],
                ["Grip strength (kg)", "28.40 ± 6.10", "28.40 ± 6.10"],
            ],
        )
        ids_sim = {f.check_id for f in check_integrity_table(tbl_identical)}
        self.assertIn("baseline_carlisle_stouffer_extreme", ids_sim)

        tbl_imbalanced = TableData(
            table_idx=0,
            label="Table 1",
            caption="Baseline demographic and clinical characteristics",
            headers=["Characteristic", "Intervention (n = 50)", "Control (n = 50)"],
            rows=[
                ["Age (years)", "68.00 ± 4.00", "72.00 ± 4.00"],
                ["BMI (kg/m2)", "23.00 ± 2.50", "27.00 ± 2.50"],
                ["Education (years)", "10.00 ± 2.00", "14.00 ± 2.00"],
                ["Sleep duration (hours)", "6.00 ± 1.00", "7.50 ± 1.00"],
                ["Grip strength (kg)", "24.00 ± 4.00", "30.00 ± 4.00"],
            ],
        )
        ids_imb = {f.check_id for f in check_integrity_table(tbl_imbalanced)}
        self.assertIn("baseline_carlisle_stouffer_extreme", ids_imb)

        tbl_ok = TableData(
            table_idx=0,
            label="Table 1",
            caption="Baseline demographic and clinical characteristics",
            headers=["Characteristic", "Intervention (n = 50)", "Control (n = 50)"],
            rows=[
                ["Age (years)", "70.20 ± 5.10", "71.10 ± 5.30"],
                ["BMI (kg/m2)", "25.40 ± 3.20", "24.70 ± 3.10"],
                ["Education (years)", "12.30 ± 2.60", "11.90 ± 2.50"],
                ["Sleep duration (hours)", "7.10 ± 1.20", "7.20 ± 1.15"],
                ["Grip strength (kg)", "28.10 ± 6.10", "28.90 ± 6.20"],
            ],
        )
        ids_ok = {f.check_id for f in check_integrity_table(tbl_ok)}
        self.assertNotIn("baseline_carlisle_stouffer_extreme", ids_ok)

    def test_grimmer_impossible_sd(self) -> None:
        tbl = TableData(
            table_idx=0,
            label="Table 1",
            caption="Cognitive scores",
            headers=["Score", "Group A (n = 5)", "Group B (n = 5)"],
            rows=[
                ["MMSE", "13.00 ± 2.00", "13.00 ± 1.65"],
            ],
        )
        grimmer_findings = [f for f in check_integrity_table(tbl) if f.check_id == "grimmer_impossible_sd"]
        self.assertEqual(1, len(grimmer_findings))
        self.assertEqual(2, grimmer_findings[0].col_idx)

    def test_xml_italic_sup_footnote_stripping(self) -> None:
        from lxml import etree
        from engine.xml_parser import _clean_text

        th = etree.fromstring("<th>Overall n = 39<italic><sup>1</sup></italic></th>")
        self.assertEqual("Overall n = 39", _clean_text(th, strip_table_fn_xref=True))

        tbl_cat_coinc = TableData(
            table_idx=0,
            label="Table 1",
            caption="Baseline",
            headers=["Var", "Total (n=195)", "Arm A (n=98)", "Arm B (n=97)"],
            rows=[
                ["Marital status", "111 (56.92%)", "56 (57.14%)", "55 (56.70%)"],
                ["Visual impairment", "111 (56.92%)", "56 (57.14%)", "55 (56.70%)"],
            ],
        )
        self.assertNotIn("duplicate_data_row_block", {f.check_id for f in check_integrity_table(tbl_cat_coinc)})

    def test_phase3_cross_medicine_regressions(self) -> None:
        tbl_p3 = TableData(
            table_idx=1,
            label="Table 2",
            caption="Cross-medicine clinical bounds & stripped scientific notation p-values",
            headers=["Var", "Group A (n = 50)", "Variation (delta)", "P"],
            rows=[
                ["Modified BMI (kg/m2), mean ± SD", "1,111.7 ± 178.3", "0.24", "< 10–3"],
                ["Body mass index (kg/m²)", "30.93 ± 6.57", "-0.19", "< 10–5"],
            ],
        )
        self.assertEqual([], [f for f in check_clinical_table(tbl_p3) if f.severity == "HARD_ERROR"])


if __name__ == "__main__":
    unittest.main()
