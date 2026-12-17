"""High-fidelity JATS XML parser: completed-RCT filtering, colspan/rowspan grid expansion, & NCT extraction."""
from __future__ import annotations

import re
from pathlib import Path
from typing import Any

from lxml import etree

from engine.models import TableData

NCT_RE = re.compile(r"\bNCT\d{8}\b", re.IGNORECASE)

EXCLUDE_TITLE_TERMS = (
    "study protocol",
    "protocol for",
    ": a protocol",
    "rationale and design",
    "study design",
    "systematic review",
    "meta-analysis",
    "meta analysis",
    "scoping review",
    "narrative review",
    "erratum",
    "corrigendum",
    "correction to",
    "commentary",
    "editorial",
)

EXCLUDE_CATEGORY_TERMS = (
    "study protocol",
    "protocol",
    "review",
    "systematic review",
    "editorial",
    "commentary",
    "erratum",
    "corrigendum",
)


def _clean_text(el: Any, strip_table_fn_xref: bool = False) -> str:
    if strip_table_fn_xref:
        # Clone and remove <xref ref-type="table-fn"> and <italic><sup>fn</sup></italic> markers so "n = 39^1" stays "n = 39"
        el_copy = etree.fromstring(etree.tostring(el))
        fn_nodes = list(el_copy.xpath('.//xref[@ref-type="table-fn"]'))
        for sup in el_copy.xpath(".//italic/sup"):
            sup_txt = "".join(sup.itertext()).strip()
            if re.fullmatch(r"[0-9a-zA-Z*†‡§]{1,2}", sup_txt):
                fn_nodes.append(sup)
        for xr in fn_nodes:
            parent = xr.getparent()
            if parent is not None:
                if xr.tail:
                    prev = xr.getprevious()
                    if prev is not None:
                        prev.tail = (prev.tail or "") + xr.tail
                    else:
                        parent.text = (parent.text or "") + xr.tail
                parent.remove(xr)
        return " ".join("".join(el_copy.itertext()).split()).strip()
    return " ".join("".join(el.itertext()).split()).strip()


def _parse_span(val: str | None) -> int:
    if not val:
        return 1
    m = re.match(r"(\d+)", str(val).strip())
    return max(1, int(m.group(1))) if m else 1


def extract_ncts_from_xml(root: etree._Element) -> tuple[list[str], list[str]]:
    """Return (abstract_and_methods_ncts, all_body_ncts)."""
    abs_txt = " ".join(_clean_text(el) for el in root.xpath(".//abstract"))
    abs_ncts = sorted(set(m.upper() for m in NCT_RE.findall(abs_txt)))

    # Exclude reference list (<back>/<ref-list>) so cited trials don't pollute NCT detection
    body_parts = [_clean_text(el) for el in root.xpath(".//body")]
    body_txt = " ".join(body_parts)
    all_ncts = sorted(set(m.upper() for m in NCT_RE.findall(abs_txt + " " + body_txt)))
    return abs_ncts, all_ncts


def is_completed_rct_results(root: etree._Element) -> tuple[bool, str]:
    """Filter out protocols, reviews, editorials, and papers without Results sections or valid NCT count."""
    title_els = root.xpath(".//article-meta//article-title")
    title = _clean_text(title_els[0]) if title_els else ""
    title_l = title.lower()
    if any(term in title_l for term in EXCLUDE_TITLE_TERMS):
        return False, f"excluded_title:{title[:60]}"

    cats = " ".join(_clean_text(el).lower() for el in root.xpath(".//article-meta//article-categories//subj-group//subject"))
    if any(term in cats for term in EXCLUDE_CATEGORY_TERMS):
        return False, f"excluded_category:{cats[:60]}"

    abs_txt = " ".join(_clean_text(el) for el in root.xpath(".//abstract")).lower()
    if "this protocol describes" in abs_txt or "study protocol" in abs_txt[:300]:
        return False, "protocol_phrase_in_abstract"

    sec_titles = [_clean_text(el).lower() for el in root.xpath(".//body//sec/title")]
    has_results_sec = any("result" in t or "finding" in t for t in sec_titles)
    if not has_results_sec:
        return False, "missing_results_section"

    _, all_ncts = extract_ncts_from_xml(root)
    if not all_ncts:
        return False, "no_nct_id"
    if len(all_ncts) > 5:
        return False, f"too_many_ncts:{len(all_ncts)}"

    tables = root.xpath(".//table-wrap")
    if not tables:
        return False, "no_tables"

    return True, "ok"


def _expand_tr_list(tr_list: list[etree._Element], replicate_colspan: bool = True) -> list[list[str]]:
    """Expand a sequence of <tr> elements into a rectangular matrix handling rowspan & colspan."""
    grid: list[list[str | None]] = []

    for r_idx, tr in enumerate(tr_list):
        while len(grid) <= r_idx:
            grid.append([])
        c_idx = 0
        for cell in tr.xpath("./th|./td"):
            while c_idx < len(grid[r_idx]) and grid[r_idx][c_idx] is not None:
                c_idx += 1
            text = _clean_text(cell, strip_table_fn_xref=True)
            rspan = _parse_span(cell.get("rowspan"))
            cspan = _parse_span(cell.get("colspan"))

            for dr in range(rspan):
                rr = r_idx + dr
                while len(grid) <= rr:
                    grid.append([])
                needed_len = c_idx + cspan
                if len(grid[rr]) < needed_len:
                    grid[rr].extend([None] * (needed_len - len(grid[rr])))
                for dc in range(cspan):
                    if grid[rr][c_idx + dc] is None:
                        if replicate_colspan or dc == 0:
                            grid[rr][c_idx + dc] = text
                        else:
                            grid[rr][c_idx + dc] = ""
            c_idx += cspan

    max_cols = max((len(r) for r in grid), default=0)
    out: list[list[str]] = []
    for r in grid:
        padded = [(v if v is not None else "") for v in r] + [""] * (max_cols - len(r))
        out.append(padded)
    return out


def extract_jats_tables(root: etree._Element) -> list[TableData]:
    """Extract all <table-wrap> tables from a JATS XML tree with clean multi-tier header & span expansion."""
    tables: list[TableData] = []
    for idx, tw in enumerate(root.xpath(".//table-wrap")):
        lbl_el = tw.xpath("./label")
        cap_el = tw.xpath("./caption")
        foot_el = tw.xpath("./table-wrap-foot")
        label = _clean_text(lbl_el[0]) if lbl_el else f"Table {idx + 1}"
        caption = _clean_text(cap_el[0]) if cap_el else ""
        footnotes = _clean_text(foot_el[0]) if foot_el else ""

        tbl_els = tw.xpath(".//table")
        if not tbl_els:
            continue
        tbl = tbl_els[0]

        thead_trs = tbl.xpath("./thead/tr")
        tbody_trs = tbl.xpath("./tbody/tr")
        if not tbody_trs:
            # Fallback for tables without explicit <tbody>
            all_trs = tbl.xpath("./tr")
            if not all_trs:
                continue
            if not thead_trs and len(all_trs) > 1:
                thead_trs = [all_trs[0]]
                tbody_trs = all_trs[1:]
            else:
                tbody_trs = all_trs

        # Fallback if <thead> is missing but first tbody row has <th>
        if not thead_trs and tbody_trs and tbody_trs[0].xpath("./th") and not tbody_trs[0].xpath("./td"):
            thead_trs = [tbody_trs[0]]
            tbody_trs = tbody_trs[1:]

        head_grid = _expand_tr_list(thead_trs, replicate_colspan=True) if thead_trs else []
        body_grid = _expand_tr_list(tbody_trs, replicate_colspan=False) if tbody_trs else []

        n_cols = max(
            max((len(r) for r in head_grid), default=0),
            max((len(r) for r in body_grid), default=0),
        )
        if n_cols == 0 or not body_grid:
            continue

        headers: list[str] = []
        for c in range(n_cols):
            parts: list[str] = []
            for r in head_grid:
                val = r[c].strip() if c < len(r) else ""
                if val and (not parts or parts[-1] != val):
                    parts.append(val)
            headers.append(" | ".join(parts) if parts else f"Col_{c}")

        norm_rows = [r + [""] * (n_cols - len(r)) for r in body_grid if any(cell.strip() for cell in r)]
        if not norm_rows:
            continue

        tables.append(
            TableData(
                table_idx=len(tables),
                label=label,
                caption=caption,
                headers=headers,
                rows=norm_rows,
                footnotes=footnotes,
                source="jats_xml",
            )
        )
    return tables


def extract_abstract_text(root: etree._Element) -> str:
    """Return flattened clean text from all <abstract> elements in a JATS XML tree."""
    return " ".join(_clean_text(el) for el in root.xpath(".//abstract")).strip()


def parse_xml_file(xml_path: Path) -> tuple[etree._Element, str, list[TableData], list[str], list[str]]:
    parser = etree.XMLParser(recover=True)
    root = etree.parse(str(xml_path), parser).getroot()
    tables = extract_jats_tables(root)
    abs_ncts, all_ncts = extract_ncts_from_xml(root)
    body_txt = " ".join(_clean_text(el) for el in root.xpath(".//abstract | .//body"))
    return root, body_txt, tables, abs_ncts, all_ncts
