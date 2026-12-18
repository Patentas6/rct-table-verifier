"""Unit tests for headless desktop audit hook and offline Excel table exporter."""
from __future__ import annotations

import json
from pathlib import Path
import sys
import tempfile
import unittest

import docx
import openpyxl

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from engine.desktop_app import main as desktop_main, run_audit_for_ui  # noqa: E402
from engine.export_tables import export_verified_workbook  # noqa: E402


class TestDesktopAndExcelExport(unittest.TestCase):
    def test_docx_run_audit_for_ui_and_excel_export(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            td_path = Path(td)
            doc_path = td_path / "draft_trial.docx"
            xlsx_out = td_path / "draft_trial_verified.xlsx"

            doc = docx.Document()
            doc.add_paragraph("Phase 3 Trial of AgentX (NCT09998888)")
            doc.add_paragraph("Table 1. Baseline characteristics")
            tbl = doc.add_table(rows=4, cols=3)
            rows_txt = [
                ["Characteristic", "Drug (n = 50)", "Placebo (n = 50)"],
                ["Systolic BP (mmHg)", "76.0 ± 10.0", "78.0 ± 9.5"],
                ["Diastolic BP (mmHg)", "126.0 ± 12.0", "124.0 ± 11.0"],
                ["Female, n (%)", "25 (40.0%)", "25 (50.0%)"],
            ]
            for r_i, r_vals in enumerate(rows_txt):
                for c_i, val in enumerate(r_vals):
                    tbl.cell(r_i, c_i).text = val
            doc.save(doc_path)

            audit = run_audit_for_ui(doc_path)
            hard_ids = {f.check_id for f in audit.findings if f.severity == "HARD_ERROR"}
            self.assertIn("sbp_dbp_inverted", hard_ids)
            self.assertIn("n_pct_mismatch", hard_ids)

            out_saved = export_verified_workbook(audit, xlsx_out)
            self.assertTrue(out_saved.exists())

            wb = openpyxl.load_workbook(out_saved)
            self.assertIn("QC_Summary", wb.sheetnames)
            self.assertIn("Table_1", wb.sheetnames)
            ws_sum = wb["QC_Summary"]
            sum_text = "\n".join(str(c.value or "") for row in ws_sum.iter_rows() for c in row)
            self.assertIn("sbp_dbp_inverted", sum_text)
            self.assertIn("n_pct_mismatch", sum_text)

            ws_t1 = wb["Table_1"]
            # Check that flagged cells received non-empty fill highlight
            colored_cells = [
                c.coordinate
                for row in ws_t1.iter_rows(min_row=2)
                for c in row
                if c.fill and c.fill.fill_type == "solid" and c.fill.start_color.rgb.endswith("FDE2E1")
            ]
            self.assertGreaterEqual(len(colored_cells), 3)

    def test_xlsx_run_audit_for_ui_clean(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            xlsx_in = Path(td) / "clean_tables.xlsx"
            wb = openpyxl.Workbook()
            ws = wb.active
            ws.title = "Table 1"
            ws.append(["Variable", "Drug (n = 40)", "Placebo (n = 40)"])
            ws.append(["Male, n (%)", "20 (50.0%)", "18 (45.0%)"])
            ws.append(["Female, n (%)", "20 (50.0%)", "22 (55.0%)"])
            wb.save(xlsx_in)

            audit = run_audit_for_ui(xlsx_in)
            self.assertEqual(1, audit.table_count)
            self.assertEqual([], [f for f in audit.findings if f.severity == "HARD_ERROR"])

    def test_desktop_main_self_test_mode(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            td_path = Path(td)
            doc_path = td_path / "self_test.docx"
            out_json = td_path / "self_test_out.json"

            doc = docx.Document()
            tbl = doc.add_table(rows=3, cols=2)
            tbl.cell(0, 0).text = "Variable"
            tbl.cell(0, 1).text = "Arm A (n = 50)"
            tbl.cell(1, 0).text = "Systolic BP (mmHg)"
            tbl.cell(1, 1).text = "75 ± 8"
            tbl.cell(2, 0).text = "Diastolic BP (mmHg)"
            tbl.cell(2, 1).text = "125 ± 10"
            doc.save(doc_path)

            rc = desktop_main(["--self-test", str(doc_path), "--self-test-out", str(out_json)])
            self.assertEqual(0, rc)
            data = json.loads(out_json.read_text(encoding="utf-8"))
            self.assertEqual(1, data["tables"])
            self.assertGreaterEqual(data["hard_errors"], 1)
            self.assertGreater(data["xlsx_bytes"], 1000)


if __name__ == "__main__":
    unittest.main()
