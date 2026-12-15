"""OCR and numeric formatting quality checks."""
from __future__ import annotations

import re

from engine.models import Finding, TableData

GARBLED_OCR_RE = re.compile(r"\d+'\d+")
TRAILING_MINUS_RE = re.compile(r"(?:^|\s)[\d']+(?:\.\d+)?-(?:\s|$)")
COMMA_DEC_RE = re.compile(r"^\s*\d+,\d{1,4}\*?\s*$")


def check_ocr_table(table: TableData) -> list[Finding]:
    findings: list[Finding] = []
    if not table.headers or not table.rows:
        findings.append(
            Finding(
                severity="OCR_WARNING",
                check_id="empty_table_needs_ocr",
                table_idx=table.table_idx,
                row_idx=-1,
                col_idx=-1,
                row_label="(table)",
                col_label="",
                cell_value="",
                detail="Table had 0 extracted rows/columns (likely image-only or rotated text requiring OCR).",
            )
        )
        return findings

    for row_i, row_vals in enumerate(table.rows):
        row_label = row_vals[0].strip() if row_vals else ""
        for col_i, raw in enumerate(row_vals):
            if col_i >= len(table.headers):
                continue
            cell = raw.strip()
            if not cell or cell.lower() in ("nan", "none"):
                continue
            if GARBLED_OCR_RE.search(cell) or TRAILING_MINUS_RE.search(cell):
                findings.append(
                    Finding(
                        severity="OCR_WARNING",
                        check_id="garbled_or_rotated_number",
                        table_idx=table.table_idx,
                        row_idx=row_i,
                        col_idx=col_i,
                        row_label=row_label,
                        col_label=table.headers[col_i],
                        cell_value=cell,
                        detail=f"Suspicious OCR token '{cell}' (possible rotated/flipped table text).",
                    )
                )
            elif COMMA_DEC_RE.match(cell) and not re.match(r"^[1-9]\d*,\d{3}$", cell):
                findings.append(
                    Finding(
                        severity="OCR_WARNING",
                        check_id="comma_decimal_notation",
                        table_idx=table.table_idx,
                        row_idx=row_i,
                        col_idx=col_i,
                        row_label=row_label,
                        col_label=table.headers[col_i],
                        cell_value=cell,
                        detail=f"Comma decimal '{cell}' detected (non-standard in English tables).",
                        confidence="medium",
                    )
                )
    return findings
