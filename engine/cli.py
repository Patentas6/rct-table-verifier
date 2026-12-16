"""Command-line entrypoint for deterministic RCT table auditing (.xml, .docx, .xlsx)."""
from __future__ import annotations

import argparse
from collections import Counter
from dataclasses import asdict
import json
from pathlib import Path
import sys
from typing import Sequence

from engine.models import PaperAudit
from engine.office_parser import parse_docx_file, parse_xlsx_file
from engine.report_html import render_html_report
from engine.runner import audit_paper
from engine.xml_parser import parse_xml_file


def audit_xml_file(xml_path: Path, trial_json_path: Path | None = None) -> PaperAudit:
    """Parse a JATS XML article (and optional ClinicalTrials.gov v2 JSON) and run all deterministic checks."""
    root, body_txt, tables, abs_ncts, all_ncts = parse_xml_file(xml_path)
    title = " ".join(root.xpath("//article-meta//article-title//text()")).strip() or xml_path.stem
    journal = " ".join(root.xpath("//journal-title//text()")).strip() or "Unknown Journal"
    pub_year = "".join(root.xpath("(//article-meta/pub-date/year/text())[1]")).strip()
    pmcid = "".join(root.xpath("//article-id[@pub-id-type='pmc']/text()")).strip() or xml_path.stem
    if pmcid and pmcid.isdigit():
        pmcid = f"PMC{pmcid}"
    doi = "".join(root.xpath("//article-id[@pub-id-type='doi']/text()")).strip()
    primary_nct = (abs_ncts or all_ncts or [""])[0]

    trial_json = json.loads(trial_json_path.read_text(encoding="utf-8")) if trial_json_path else None
    meta = {
        "pmcid": pmcid,
        "title": title,
        "journal": journal,
        "pub_year": pub_year,
        "doi": doi,
        "primary_nct": primary_nct,
        "all_ncts": all_ncts,
    }
    return audit_paper(tables=tables, full_text=body_txt, trial_json=trial_json, paper_meta=meta)


def audit_file(input_path: Path, trial_json_path: Path | None = None) -> PaperAudit:
    """Auto-dispatch JATS .xml, Word .docx, or Excel .xlsx files for deterministic auditing."""
    ext = input_path.suffix.lower()
    if ext == ".xml":
        return audit_xml_file(input_path, trial_json_path)

    trial_json = json.loads(trial_json_path.read_text(encoding="utf-8")) if trial_json_path else None
    if ext == ".docx":
        title, tables, ncts, full_text = parse_docx_file(input_path)
        source_kind = "Manuscript (.docx)"
    elif ext in (".xlsx", ".xlsm"):
        title, tables, ncts, full_text = parse_xlsx_file(input_path)
        source_kind = "Workbook (.xlsx)"
    else:
        raise ValueError(f"Unsupported file format '{ext}'. Expected .xml, .docx, or .xlsx.")

    meta = {
        "pmcid": input_path.stem,
        "title": title,
        "journal": source_kind,
        "pub_year": "",
        "doi": "",
        "primary_nct": ncts[0] if ncts else "",
        "all_ncts": ncts,
    }
    return audit_paper(tables=tables, full_text=full_text, trial_json=trial_json, paper_meta=meta)


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="rct-verify",
        description="Deterministic, zero-LLM consistency audit for clinical trial .xml, .docx, and .xlsx files.",
    )
    parser.add_argument("input_path", type=Path, help="Path to a JATS .xml, Word .docx, or Excel .xlsx file.")
    parser.add_argument("--trial-json", type=Path, default=None, help="Optional ClinicalTrials.gov API v2 study JSON.")
    parser.add_argument("--report-html", type=Path, default=None, help="Optional path to write a standalone offline HTML QC report.")
    parser.add_argument("--json", action="store_true", help="Print full structured JSON output.")
    args = parser.parse_args(argv)

    if not args.input_path.exists():
        print(f"Error: File not found: {args.input_path}", file=sys.stderr)
        return 2

    try:
        audit = audit_file(args.input_path, args.trial_json)
    except ValueError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2

    if args.report_html is not None:
        args.report_html.parent.mkdir(parents=True, exist_ok=True)
        args.report_html.write_text(render_html_report(audit, source_name=args.input_path.name), encoding="utf-8")

    if args.json:
        print(json.dumps(asdict(audit), indent=2, ensure_ascii=False))
        return 0

    counts = Counter(f.severity for f in audit.findings)
    print(f"Paper: {audit.pmcid} ({audit.pub_year or 'draft'}) | {audit.journal}")
    print(f"Title: {audit.title}")
    print(f"Tables: {audit.table_count} | Primary NCT: {audit.primary_nct or 'None'}")
    print(f"Summary: {dict(counts)}")
    for sev in ("HARD_ERROR", "OCR_WARNING", "REGISTRY_FLAG", "SOFT_CHECK"):
        for f in audit.findings:
            if f.severity == sev:
                loc = f"Table {f.table_idx + 1}" if f.table_idx >= 0 else "Full Text"
                print(f"  [{f.severity}] ({f.check_id}) {loc} | {f.row_label} | {f.cell_value} -> {f.detail}")
    if args.report_html is not None:
        print(f"HTML QC Report saved -> {args.report_html}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
