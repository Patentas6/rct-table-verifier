"""Offline 1-click desktop GUI for deterministic clinical-trial table QC & Excel export."""
from __future__ import annotations

from collections import Counter
import json
import multiprocessing
from pathlib import Path
import sys
import tempfile
import webbrowser

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from engine.cli import audit_file  # noqa: E402
from engine.export_tables import export_verified_workbook  # noqa: E402
from engine.models import PaperAudit  # noqa: E402
from engine.report_html import render_html_report  # noqa: E402


def run_audit_for_ui(input_path: Path) -> PaperAudit:
    """Run offline verification for .docx, .xlsx/.xlsm, or .xml without launching a GUI loop."""
    return audit_file(input_path)


def launch_desktop_app(initial_file: Path | None = None) -> int:
    import tkinter as tk
    from tkinter import filedialog, messagebox, ttk

    root = tk.Tk()
    root.title("RCT Table Verifier — 100% Offline Pre-Submission QC")
    root.geometry("980x640")
    root.minsize(780, 500)

    state: dict[str, object] = {"path": None, "audit": None}

    header = ttk.Frame(root, padding=(14, 12, 14, 6))
    header.pack(fill="x")
    ttk.Label(
        header,
        text="RCT Table Verifier",
        font=("Segoe UI", 16, "bold"),
    ).pack(side="left")
    ttk.Label(
        header,
        text="100% Offline · Uses No AI · Zero Data Leaves Your PC",
        foreground="#047857",
        font=("Segoe UI", 10, "bold"),
    ).pack(side="right")

    controls = ttk.Frame(root, padding=(14, 6))
    controls.pack(fill="x")

    path_var = tk.StringVar(value="No file selected yet (.docx, .xlsx, or .xml)")
    status_var = tk.StringVar(value="Choose a Word, Excel, or JATS XML file to check.")
    counts_var = tk.StringVar(value="Tables: —   |   Hard Errors: —   |   Soft Checks: —   |   OCR Warnings: —")

    btn_html: ttk.Button
    btn_xlsx: ttk.Button

    def _populate_results(fpath: Path, audit: PaperAudit) -> None:
        state["path"] = fpath
        state["audit"] = audit
        path_var.set(str(fpath))
        c = Counter(f.severity for f in audit.findings)
        counts_var.set(
            f"Tables: {audit.table_count}   |   "
            f"Hard Errors: {c.get('HARD_ERROR', 0)}   |   "
            f"Soft Checks: {c.get('SOFT_CHECK', 0)}   |   "
            f"OCR Warnings: {c.get('OCR_WARNING', 0)}"
        )
        for item in tree.get_children():
            tree.delete(item)

        rank = {"HARD_ERROR": 4, "OCR_WARNING": 3, "SOFT_CHECK": 2, "REGISTRY_FLAG": 1}
        ordered = sorted(audit.findings, key=lambda f: (-rank.get(f.severity, 0), f.table_idx, f.row_idx))
        if not ordered:
            tree.insert("", "end", values=("CLEAN", "—", "All tables", "—", "—", "No deterministic issues detected."))
            status_var.set(f"Done: {fpath.name} checked cleanly — zero discrepancies flagged.")
        else:
            for f in ordered:
                loc = f"Table {f.table_idx + 1}" if f.table_idx >= 0 else "Full Text"
                tag = f.severity if f.severity in ("HARD_ERROR", "OCR_WARNING", "SOFT_CHECK") else ""
                tree.insert(
                    "",
                    "end",
                    values=(f.severity, f.check_id, loc, f.row_label, f.cell_value, f.detail),
                    tags=(tag,) if tag else (),
                )
            status_var.set(
                f"Done: {fpath.name} — {c.get('HARD_ERROR', 0)} Hard Errors, "
                f"{c.get('SOFT_CHECK', 0)} Soft Checks."
            )
        btn_html.configure(state="normal")
        btn_xlsx.configure(state="normal")

    def _load_and_audit(fpath: Path) -> None:
        try:
            status_var.set(f"Checking {fpath.name} locally (0% AI)...")
            root.update_idletasks()
            audit = run_audit_for_ui(fpath)
            _populate_results(fpath, audit)
        except Exception as exc:  # pragma: no cover - GUI feedback path
            messagebox.showerror("Verification Error", f"Could not check {fpath.name}:\n{exc}")
            status_var.set(f"Error checking {fpath.name}")

    def _choose_file() -> None:
        chosen = filedialog.askopenfilename(
            title="Select Word Manuscript, Excel Workbook, or JATS XML",
            filetypes=[
                ("Clinical Trial Files", "*.docx *.xlsx *.xlsm *.xml"),
                ("Word Documents", "*.docx"),
                ("Excel Workbooks", "*.xlsx *.xlsm"),
                ("JATS XML", "*.xml"),
            ],
        )
        if chosen:
            _load_and_audit(Path(chosen))

    def _open_html_report() -> None:
        audit = state["audit"]
        fpath = state["path"]
        if not isinstance(audit, PaperAudit) or not isinstance(fpath, Path):
            return
        html_str = render_html_report(audit, source_name=fpath.name)
        candidate = fpath.with_name(f"{fpath.stem}_qc_report.html")
        try:
            candidate.write_text(html_str, encoding="utf-8")
            target = candidate
        except OSError:
            target = Path(tempfile.gettempdir()) / f"{fpath.stem}_qc_report.html"
            target.write_text(html_str, encoding="utf-8")
        webbrowser.open(target.resolve().as_uri())
        status_var.set(f"Opened HTML QC Report: {target.name}")

    def _export_excel() -> None:
        audit = state["audit"]
        fpath = state["path"]
        if not isinstance(audit, PaperAudit) or not isinstance(fpath, Path):
            return
        out_str = filedialog.asksaveasfilename(
            title="Save Verified Tables & QC Summary (.xlsx)",
            initialdir=str(fpath.parent),
            initialfile=f"{fpath.stem}_verified_tables.xlsx",
            defaultextension=".xlsx",
            filetypes=[("Excel Workbook", "*.xlsx")],
        )
        if not out_str:
            return
        out_path = export_verified_workbook(audit, Path(out_str))
        status_var.set(f"Saved Excel workbook: {out_path.name}")
        messagebox.showinfo("Export Complete", f"Saved QC Summary + verified tables to:\n{out_path}")

    ttk.Button(controls, text="Choose Word / Excel / XML File...", command=_choose_file).pack(side="left")
    ttk.Label(controls, textvariable=path_var, padding=(10, 0)).pack(side="left", fill="x", expand=True)

    summary_bar = ttk.Frame(root, padding=(14, 6))
    summary_bar.pack(fill="x")
    ttk.Label(summary_bar, textvariable=counts_var, font=("Segoe UI", 10, "bold")).pack(side="left")

    actions = ttk.Frame(root, padding=(14, 4, 14, 8))
    actions.pack(fill="x")
    btn_html = ttk.Button(actions, text="Open Visual HTML QC Report", command=_open_html_report, state="disabled")
    btn_html.pack(side="left", padx=(0, 8))
    btn_xlsx = ttk.Button(actions, text="Export Verified Tables to Excel (.xlsx)", command=_export_excel, state="disabled")
    btn_xlsx.pack(side="left")

    table_frame = ttk.Frame(root, padding=(14, 4, 14, 8))
    table_frame.pack(fill="both", expand=True)

    cols = ("Severity", "Rule", "Location", "Row Label", "Cell Value", "Detail")
    tree = ttk.Treeview(table_frame, columns=cols, show="headings")
    widths = {"Severity": 105, "Rule": 170, "Location": 85, "Row Label": 150, "Cell Value": 120, "Detail": 310}
    for col in cols:
        tree.heading(col, text=col)
        tree.column(col, width=widths[col], anchor="w")

    tree.tag_configure("HARD_ERROR", background="#FDE2E1")
    tree.tag_configure("OCR_WARNING", background="#FEF3C7")
    tree.tag_configure("SOFT_CHECK", background="#FFFBEB")

    ysb = ttk.Scrollbar(table_frame, orient="vertical", command=tree.yview)
    xsb = ttk.Scrollbar(table_frame, orient="horizontal", command=tree.xview)
    tree.configure(yscrollcommand=ysb.set, xscrollcommand=xsb.set)
    tree.grid(row=0, column=0, sticky="nsew")
    ysb.grid(row=0, column=1, sticky="ns")
    xsb.grid(row=1, column=0, sticky="ew")
    table_frame.columnconfigure(0, weight=1)
    table_frame.rowconfigure(0, weight=1)

    footer = ttk.Frame(root, padding=(14, 4, 14, 10))
    footer.pack(fill="x")
    ttk.Label(footer, textvariable=status_var, foreground="#475569").pack(side="left")

    if initial_file is not None and initial_file.exists():
        root.after(120, lambda: _load_and_audit(initial_file))

    root.mainloop()
    return 0


def run_self_test(input_path: Path, out_json: Path | None = None) -> dict[str, int | str]:
    """Run headless verification + Excel export (usable inside a frozen --windowed .exe)."""
    audit = run_audit_for_ui(input_path)
    counts = Counter(f.severity for f in audit.findings)
    with tempfile.TemporaryDirectory() as td:
        xlsx_path = Path(td) / f"{input_path.stem}_verified_tables.xlsx"
        export_verified_workbook(audit, xlsx_path)
        xlsx_bytes = xlsx_path.stat().st_size
    summary: dict[str, int | str] = {
        "file": str(input_path),
        "tables": audit.table_count,
        "hard_errors": counts.get("HARD_ERROR", 0),
        "soft_checks": counts.get("SOFT_CHECK", 0),
        "ocr_warnings": counts.get("OCR_WARNING", 0),
        "xlsx_bytes": xlsx_bytes,
    }
    if out_json is not None:
        out_json.parent.mkdir(parents=True, exist_ok=True)
        out_json.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    if sys.stdout is not None:
        print(json.dumps(summary))
    return summary


def main(argv: list[str] | None = None) -> int:
    import argparse

    multiprocessing.freeze_support()
    parser = argparse.ArgumentParser(description="RCT Table Verifier — 100% Offline Desktop QC")
    parser.add_argument("input_path", nargs="?", default=None, help="Optional file to open in the GUI.")
    parser.add_argument("--self-test", type=Path, default=None, help="Run headless verification + Excel export on a file and exit.")
    parser.add_argument("--self-test-out", type=Path, default=None, help="Optional JSON output path for --self-test.")
    ns = parser.parse_args(sys.argv[1:] if argv is None else argv)

    if ns.self_test is not None:
        test_path = ns.self_test.expanduser().resolve()
        if not test_path.exists():
            raise FileNotFoundError(f"Self-test file not found: {test_path}")
        run_self_test(test_path, ns.self_test_out.expanduser().resolve() if ns.self_test_out else None)
        return 0

    init_path = Path(ns.input_path).expanduser().resolve() if ns.input_path else None
    return launch_desktop_app(init_path)


if __name__ == "__main__":
    raise SystemExit(main())
