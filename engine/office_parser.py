"""Deterministic parsers for unpublished Microsoft Word (.docx) and Excel (.xlsx) manuscripts."""
from __future__ import annotations

import re
from pathlib import Path
from typing import Any

import docx
import openpyxl

from engine.models import TableData
from engine.xml_parser import NCT_RE

_WS_RE = re.compile(r"\s+")
_HEADER_CUE_RE = re.compile(
    r"^(?:n|n\s*\(%\)|%|percent|pct|case|cases|count|counts|event|events|mean|sd|se|"
    r"median|iqr|p|p[- ]?value|p[- ]?values|95%\s*ci|total|overall|all)$|\bn\s*=",
    re.IGNORECASE,
)
_DATA_VALUE_RE = re.compile(r"\d\s*(?:±|\(\s*\d+(?:\.\d+)?%?\s*\))")
_NOTE_START_RE = re.compile(
    r"^(?:notes?|abbreviations?|values|data are|p[- ]?values?|\*|†|‡|§|[a-c]\s+[A-Z])",
    re.IGNORECASE,
)


def _norm(text: str) -> str:
    return _WS_RE.sub(" ", text).strip()


def _dedup_header_pair(top: str, sub: str) -> str:
    if top and sub and top.lower() != sub.lower():
        return f"{top} | {sub}"
    return top or sub


def _build_headers_and_body(raw_grid: list[list[str]]) -> tuple[list[str], list[list[str]]]:
    if not raw_grid:
        return [], []
    max_cols = max(len(r) for r in raw_grid)
    padded = [r + [""] * (max_cols - len(r)) for r in raw_grid]

    has_two_headers = False
    if len(padded) >= 3:
        r0, r1 = padded[0], padded[1]
        r0_nonempty = [c for c in r0 if c]
        r0_has_span = len(r0_nonempty) != len(set(r0_nonempty))
        r1_has_cue = any(_HEADER_CUE_RE.search(c) for c in r1[1:] if c)
        r1_has_data = any(_DATA_VALUE_RE.search(c) for c in r1[1:] if c)
        if (r0_has_span or r1_has_cue) and not r1_has_data:
            has_two_headers = True

    if has_two_headers:
        headers = [
            _dedup_header_pair(padded[0][c], padded[1][c]) or f"Col_{c}"
            for c in range(max_cols)
        ]
        body = padded[2:]
    else:
        headers = [padded[0][c] or f"Col_{c}" for c in range(max_cols)]
        body = padded[1:]
    return headers, body


def _dedup_keep_order(items: list[str]) -> list[str]:
    seen: set[str] = set()
    out: list[str] = []
    for item in items:
        up = item.upper()
        if up not in seen:
            seen.add(up)
            out.append(up)
    return out


def parse_docx_file(docx_path: Path) -> tuple[str, list[TableData], list[str], str]:
    """Parse a Word (.docx) manuscript into (title, tables, ncts, full_text)."""
    doc = docx.Document(str(docx_path))
    tbl_by_el = {tbl._tbl: tbl for tbl in doc.tables}

    blocks: list[tuple[str, Any]] = []
    for child in doc.element.body:
        tag = child.tag.rsplit("}", 1)[-1]
        if tag == "p":
            txt = _norm("".join(child.itertext()))
            if txt:
                blocks.append(("p", txt))
        elif tag == "tbl" and child in tbl_by_el:
            blocks.append(("tbl", tbl_by_el[child]))

    title = next((val for kind, val in blocks if kind == "p"), docx_path.stem)
    full_text_parts = [val for kind, val in blocks if kind == "p"]
    tables: list[TableData] = []

    for bi, (kind, obj) in enumerate(blocks):
        if kind != "tbl":
            continue

        caption = ""
        if bi > 0 and blocks[bi - 1][0] == "p":
            prev_txt = blocks[bi - 1][1]
            if prev_txt.lower().startswith("table") or len(prev_txt) <= 240:
                caption = prev_txt

        footnotes_list: list[str] = []
        fi = bi + 1
        while fi < len(blocks) and blocks[fi][0] == "p" and len(footnotes_list) < 3:
            nxt = blocks[fi][1]
            if _NOTE_START_RE.match(nxt) or len(nxt) <= 180 and not footnotes_list and "table" not in nxt.lower():
                if _NOTE_START_RE.match(nxt):
                    footnotes_list.append(nxt)
                    fi += 1
                    continue
            break

        raw_rows: list[list[str]] = []
        for row in obj.rows:
            unique_tcs = {c._tc for c in row.cells}
            vals = [_norm(c.text) for c in row.cells]
            non_empty = [v for v in vals if v]
            # Full-width merged caption banner inside table row 0
            if not raw_rows and len(unique_tcs) == 1 and len(non_empty) == 1:
                if not caption:
                    caption = non_empty[0]
                continue
            if any(vals):
                raw_rows.append(vals)

        if len(raw_rows) < 2:
            continue

        headers, body = _build_headers_and_body(raw_rows)
        if not body:
            continue

        t_idx = len(tables)
        label_m = re.match(r"^(Table\s+\d+[A-Za-z]?)", caption, re.IGNORECASE)
        label = label_m.group(1) if label_m else f"Table {t_idx + 1}"
        tables.append(
            TableData(
                table_idx=t_idx,
                label=label,
                caption=caption,
                headers=headers,
                rows=body,
                footnotes=" ".join(footnotes_list),
                source="docx",
            )
        )
        for row in body:
            full_text_parts.extend(c for c in row if c)

    full_text = " ".join(full_text_parts)
    ncts = _dedup_keep_order(NCT_RE.findall(full_text))
    return title, tables, ncts, full_text


def _format_excel_cell(cell: Any, override_val: Any = None) -> str:
    val = override_val if override_val is not None else cell.value
    if val is None:
        return ""
    if isinstance(val, bool):
        return str(val)
    if isinstance(val, (int, float)):
        fmt = str(getattr(cell, "number_format", "") or "")
        if "%" in fmt and -1.5 <= float(val) <= 1.5:
            pct_m = re.search(r"\.(0+)%", fmt)
            dec = len(pct_m.group(1)) if pct_m else 1
            return f"{float(val) * 100:.{dec}f}%"
        fval = float(val)
        if fval.is_integer():
            return str(int(fval))
        return f"{round(fval, 6):.6f}".rstrip("0").rstrip(".")
    return _norm(str(val))


def parse_xlsx_file(xlsx_path: Path) -> tuple[str, list[TableData], list[str], str]:
    """Parse an Excel (.xlsx) workbook into (title, tables, ncts, full_text)."""
    wb = openpyxl.load_workbook(str(xlsx_path), data_only=True)
    tables: list[TableData] = []
    text_parts: list[str] = []

    try:
        for sheet in wb.worksheets:
            max_r, max_c = sheet.max_row or 0, sheet.max_column or 0
            if max_r < 2 or max_c < 2:
                continue

            merged_val: dict[tuple[int, int], Any] = {}
            for mr in sheet.merged_cells.ranges:
                tl = sheet.cell(mr.min_row, mr.min_col).value
                for rr in range(mr.min_row, mr.max_row + 1):
                    for cc in range(mr.min_col, mr.max_col + 1):
                        merged_val[(rr, cc)] = tl

            grid: list[list[str]] = []
            for rr in range(1, max_r + 1):
                row_vals = [
                    _format_excel_cell(sheet.cell(rr, cc), merged_val.get((rr, cc)))
                    for cc in range(1, max_c + 1)
                ]
                if any(row_vals):
                    grid.append(row_vals)

            if len(grid) < 2:
                continue

            # Drop empty trailing columns
            last_col = 0
            for r in grid:
                for ci, val in enumerate(r):
                    if val:
                        last_col = max(last_col, ci)
            grid = [r[: last_col + 1] for r in grid]

            caption = ""
            footnotes: list[str] = []
            while len(grid) >= 3 and len(set(v for v in grid[0] if v)) == 1 and len(grid[0][0]) > 0:
                caption = f"{caption} {grid[0][0]}".strip()
                grid = grid[1:]

            while len(grid) >= 3 and len(set(v for v in grid[-1] if v)) == 1 and _NOTE_START_RE.match(grid[-1][0]):
                footnotes.insert(0, grid[-1][0])
                grid = grid[:-1]

            if len(grid) < 2:
                continue

            headers, body = _build_headers_and_body(grid)
            if not body:
                continue

            t_idx = len(tables)
            tables.append(
                TableData(
                    table_idx=t_idx,
                    label=sheet.title or f"Sheet {t_idx + 1}",
                    caption=caption or sheet.title,
                    headers=headers,
                    rows=body,
                    footnotes=" ".join(footnotes),
                    source="xlsx",
                )
            )
            if caption:
                text_parts.append(caption)
            for row in body:
                text_parts.extend(c for c in row if c)
            text_parts.extend(footnotes)
    finally:
        wb.close()

    full_text = " ".join(text_parts)
    ncts = _dedup_keep_order(NCT_RE.findall(full_text))
    return xlsx_path.stem, tables, ncts, full_text
