"""Unit tests for offline .docx, .xlsx parsers and self-contained HTML pre-submission QC reports."""
from __future__ import annotations

import contextlib
import io
import sys
import tempfile
import unittest
from pathlib import Path

import docx
import openpyxl

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from engine.cli import audit_file, main as cli_main  # noqa: E402


class TestOfficeAndHtmlQc(unittest.TestCase):
    def test_docx_catches_merged_headers_footnote_guard_and_html_report(self) -> None:
        doc = docx.Document()
        doc.add_paragraph("Efficacy of TrialAgent in Early Alzheimer's Disease")
        doc.add_paragraph("Trial registration: NCT05551234. Baseline education differed, χ2(2, N = 160) = 2.87, p = 0.06.")
        doc.add_paragraph("Table 1. Baseline Characteristics of Randomized Participants")

        # Table 1 with merged 2-row headers and planted errors
        tbl = doc.add_table(rows=6, cols=4)
        # Merged top spanner over columns 1..2
        tbl.cell(0, 1).merge(tbl.cell(0, 2))
        headers_r0 = ["Characteristic", "Study Arms", "Study Arms", "Comparison"]
        headers_r1 = ["Characteristic", "Drug (N = 50)", "Placebo (N = 50)", "p value"]
        for ci, txt in enumerate(headers_r0):
            tbl.cell(0, ci).text = txt
        for ci, txt in enumerate(headers_r1):
            tbl.cell(1, ci).text = txt

        rows_t1 = [
            ["High school, n (%)", "55 (55.0%)", "20 (40.0%)", "0.14"],       # 55 > N=50 -> n_gt_N
            ["Systolic BP (mmHg)", "76.0 ± 12.0", "78.0 ± 11.0", "0.55"],     # SBP < DBP -> sbp_dbp_inverted
            ["Diastolic BP (mmHg)", "126.0 ± 14.0", "124.0 ± 13.0", "0.60"],
            ["Hypertension, n (%)", "25 (50.0%)", "25 (50.0%)", "0.002"],     # identical 50% vs 50% -> pvalue_from_2x2_mismatch
        ]
        for ri, rvals in enumerate(rows_t1, start=2):
            for ci, txt in enumerate(rvals):
                tbl.cell(ri, ci).text = txt

        # Table 2 with ANCOVA footnote must suppress 2x2 check
        doc.add_paragraph("Table 2. Adjusted Responder Sensitivity Analysis")
        tbl2 = doc.add_table(rows=2, cols=4)
        for ci, txt in enumerate(["Endpoint", "Drug (N = 50)", "Placebo (N = 50)", "p value"]):
            tbl2.cell(0, ci).text = txt
        for ci, txt in enumerate(["Responders, n (%)", "20 (40.0%)", "20 (40.0%)", "0.02"]):
            tbl2.cell(1, ci).text = txt
        doc.add_paragraph("Notes: P-values calculated using ANCOVA adjusted for baseline severity.")

        with tempfile.TemporaryDirectory() as tmp:
            docx_path = Path(tmp) / "manuscript.docx"
            html_path = Path(tmp) / "qc_report.html"
            doc.save(str(docx_path))

            audit = audit_file(docx_path)
            self.assertEqual(audit.primary_nct, "NCT05551234")
            self.assertEqual(audit.table_count, 2)

            hard_t1 = {f.check_id for f in audit.findings if f.severity == "HARD_ERROR" and f.table_idx == 0}
            hard_t2 = {f.check_id for f in audit.findings if f.severity == "HARD_ERROR" and f.table_idx == 1}
            hard_inline = {f.check_id for f in audit.findings if f.severity == "HARD_ERROR" and f.table_idx == -1}
            self.assertEqual(hard_t1, {"n_gt_N", "sbp_dbp_inverted", "pvalue_from_2x2_mismatch"})
            self.assertEqual(hard_t2, set())
            self.assertEqual(hard_inline, {"statcheck_p_mismatch"})

            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                rc = cli_main([str(docx_path), "--report-html", str(html_path)])
            self.assertEqual(rc, 0)
            self.assertTrue(html_path.exists())
            html_txt = html_path.read_text(encoding="utf-8")
            self.assertIn("100% Local Deterministic Check", html_txt)
            self.assertIn("sbp_dbp_inverted", html_txt)
            self.assertIn("cell-hard_error", html_txt)

    def test_docx_clean_manuscript_has_zero_hard_errors(self) -> None:
        doc = docx.Document()
        doc.add_paragraph("Table 1. Baseline Demographics")
        tbl = doc.add_table(rows=4, cols=4)
        for ci, h in enumerate(["Characteristic", "Active (N = 40)", "Control (N = 40)", "p-value"]):
            tbl.cell(0, ci).text = h
        for ri, vals in enumerate([
            ["Age, years", "72.4 ± 5.1", "72.1 ± 5.3", "0.79"],
            ["Female, n (%)", "22 (55.0%)", "20 (50.0%)", "0.65"],
            ["Systolic BP (mmHg)", "128.0 ± 14.0", "130.0 ± 13.0", "0.51"],
        ], start=1):
            for ci, v in enumerate(vals):
                tbl.cell(ri, ci).text = v

        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "clean.docx"
            doc.save(str(p))
            audit = audit_file(p)
            self.assertEqual([f for f in audit.findings if f.severity == "HARD_ERROR"], [])

    def test_xlsx_merged_split_columns_percent_format_and_catches(self) -> None:
        wb = openpyxl.Workbook()
        ws1 = wb.active
        ws1.title = "Clean_Baseline"
        ws1.append(["Table 1. Clean Baseline with Excel % Formatting (NCT09998888)"])
        ws1.merge_cells("A1:D1")
        ws1.append(["Characteristic", "Drug (N = 50)", "Drug (N = 50)", "Placebo (N = 50)"])
        ws1.merge_cells("B2:C2")
        ws1.append(["Characteristic", "n", "%", "n (%)"])
        ws1.append(["Female", 20, 0.40, "25 (50.0%)"])
        ws1["C4"].number_format = "0.0%"

        ws2 = wb.create_sheet("Flawed_Summary")
        ws2.append(["Event", "Total (N = 100)", "Arm A (n = 50)", "Arm B (n = 50)"])
        ws2.append(["Headache", "15 (15.0%)", "10 (20.0%)", "6 (12.0%)"])     # 10 + 6 != 15
        ws2.append(["Dizziness", "10 (10.0%)", "10 (12.0%)", "0 (0.0%)"])     # 10/50 = 20% != 12%

        with tempfile.TemporaryDirectory() as tmp:
            xp = Path(tmp) / "tables.xlsx"
            wb.save(str(xp))
            wb.close()
            audit = audit_file(xp)
            self.assertEqual(audit.primary_nct, "NCT09998888")
            self.assertEqual([f for f in audit.findings if f.severity == "HARD_ERROR" and f.table_idx == 0], [])
            hard_t2 = {f.check_id for f in audit.findings if f.severity == "HARD_ERROR" and f.table_idx == 1}
            self.assertEqual(hard_t2, {"total_arm_sum_mismatch", "n_pct_mismatch"})


if __name__ == "__main__":
    unittest.main()
