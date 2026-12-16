"""Export audited clinical trial tables and deterministic QC findings to an offline Excel workbook."""
from __future__ import annotations

from collections import Counter
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill

from engine.models import PaperAudit

_SEV_RANK = {"HARD_ERROR": 4, "OCR_WARNING": 3, "SOFT_CHECK": 2, "REGISTRY_FLAG": 1}
_SEV_FILLS = {
    "HARD_ERROR": PatternFill(start_color="FDE2E1", end_color="FDE2E1", fill_type="solid"),
    "OCR_WARNING": PatternFill(start_color="FEF3C7", end_color="FEF3C7", fill_type="solid"),
    "SOFT_CHECK": PatternFill(start_color="FFFBEB", end_color="FFFBEB", fill_type="solid"),
    "REGISTRY_FLAG": PatternFill(start_color="E0F2FE", end_color="E0F2FE", fill_type="solid"),
}
_HEADER_FILL = PatternFill(start_color="E2E8F0", end_color="E2E8F0", fill_type="solid")
_BOLD = Font(bold=True)


def _auto_fit_columns(ws, max_width: int = 56) -> None:
    for col in ws.columns:
        best = 10
        col_letter = col[0].column_letter
        for cell in col:
            val = "" if cell.value is None else str(cell.value)
            longest_line = max((len(line) for line in val.splitlines()), default=0)
            best = max(best, min(max_width, longest_line + 3))
        ws.column_dimensions[col_letter].width = best


def export_verified_workbook(audit: PaperAudit, out_path: Path) -> Path:
    """Write a multi-sheet Excel workbook with QC_Summary and highlighted Table_N sheets."""
    wb = Workbook()
    ws_sum = wb.active
    ws_sum.title = "QC_Summary"

    counts = Counter(f.severity for f in audit.findings)
    meta_rows = [
        ("Verification Engine", "RCT Table Verifier — 100% Offline Deterministic Rules (Uses No AI)"),
        ("Title / Document", audit.title or audit.pmcid),
        ("Source Kind", audit.journal or ""),
        ("Primary NCT", audit.primary_nct or "None detected"),
        ("Tables Checked", audit.table_count),
        ("Hard Errors", counts.get("HARD_ERROR", 0)),
        ("OCR Warnings", counts.get("OCR_WARNING", 0)),
        ("Soft Checks", counts.get("SOFT_CHECK", 0)),
        ("Registry Flags", counts.get("REGISTRY_FLAG", 0)),
    ]
    for label, val in meta_rows:
        ws_sum.append([label, val])
        ws_sum.cell(row=ws_sum.max_row, column=1).font = _BOLD

    ws_sum.append([])
    headers = ["Severity", "Check ID", "Location", "Row Label", "Column", "Cell Value", "Detail"]
    ws_sum.append(headers)
    hdr_row = ws_sum.max_row
    for ci in range(1, len(headers) + 1):
        c = ws_sum.cell(row=hdr_row, column=ci)
        c.font = _BOLD
        c.fill = _HEADER_FILL

    ordered = sorted(
        audit.findings,
        key=lambda f: (-_SEV_RANK.get(f.severity, 0), f.table_idx, f.row_idx),
    )
    if not ordered:
        ws_sum.append(["CLEAN", "none", "All", "-", "-", "-", "Zero deterministic discrepancies detected."])
    else:
        for f in ordered:
            loc = f"Table {f.table_idx + 1}" if f.table_idx >= 0 else "Full Text / Registry"
            ws_sum.append(
                [f.severity, f.check_id, loc, f.row_label, f.col_label, f.cell_value, f.detail]
            )
            fill = _SEV_FILLS.get(f.severity)
            if fill is not None:
                for ci in range(1, len(headers) + 1):
                    ws_sum.cell(row=ws_sum.max_row, column=ci).fill = fill

    cell_sev: dict[tuple[int, int, int], str] = {}
    for f in audit.findings:
        rank = _SEV_RANK.get(f.severity, 0)
        if rank == 0 or f.table_idx < 0:
            continue
        coords = []
        if f.row_idx >= 0 and f.col_idx >= 0:
            coords.append((f.table_idx, f.row_idx, f.col_idx))
        if f.also_row_idx >= 0 and f.col_idx >= 0:
            coords.append((f.table_idx, f.also_row_idx, f.col_idx))
        if f.row_idx >= 0 and f.also_col_idx >= 0:
            coords.append((f.table_idx, f.row_idx, f.also_col_idx))
        for key in coords:
            if rank > _SEV_RANK.get(cell_sev.get(key, ""), 0):
                cell_sev[key] = f.severity

    _auto_fit_columns(ws_sum)

    for tbl in audit.tables:
        sheet_title = f"Table_{tbl.table_idx + 1}"[:31]
        ws = wb.create_sheet(title=sheet_title)
        if tbl.caption:
            ws.append([f"{tbl.label}: {tbl.caption}" if tbl.label else tbl.caption])
            ws.cell(row=1, column=1).font = _BOLD
        ws.append(tbl.headers)
        h_row = ws.max_row
        for ci in range(1, len(tbl.headers) + 1):
            c = ws.cell(row=h_row, column=ci)
            c.font = _BOLD
            c.fill = _HEADER_FILL
            c.alignment = Alignment(wrap_text=True)

        for r_i, row_vals in enumerate(tbl.rows):
            ws.append(row_vals)
            excel_r = ws.max_row
            for c_i in range(len(row_vals)):
                sev = cell_sev.get((tbl.table_idx, r_i, c_i))
                if sev and sev in _SEV_FILLS:
                    ws.cell(row=excel_r, column=c_i + 1).fill = _SEV_FILLS[sev]

        if tbl.footnotes:
            ws.append([])
            ws.append([f"Footnotes: {tbl.footnotes}"])
        _auto_fit_columns(ws)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    wb.save(out_path)
    return out_path
