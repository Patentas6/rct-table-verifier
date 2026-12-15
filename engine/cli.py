"""Command-line entrypoint for deterministic JATS XML RCT table and registry auditing."""
from __future__ import annotations

import argparse
from collections import Counter
from dataclasses import asdict
import json
from pathlib import Path
import sys
from typing import Sequence

from engine.models import PaperAudit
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


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="rct-verify",
        description="Deterministic, zero-LLM consistency audit for clinical trial JATS XML tables.",
    )
    parser.add_argument("xml_path", type=Path, help="Path to a PubMed Central / Europe PMC JATS XML file.")
    parser.add_argument("--trial-json", type=Path, default=None, help="Optional ClinicalTrials.gov API v2 study JSON.")
    parser.add_argument("--json", action="store_true", help="Print full structured JSON output.")
    args = parser.parse_args(argv)

    if not args.xml_path.exists():
        print(f"Error: XML file not found: {args.xml_path}", file=sys.stderr)
        return 2

    audit = audit_xml_file(args.xml_path, args.trial_json)
    if args.json:
        print(json.dumps(asdict(audit), indent=2, ensure_ascii=False))
        return 0

    counts = Counter(f.severity for f in audit.findings)
    print(f"Paper: {audit.pmcid} ({audit.pub_year}) | {audit.journal}")
    print(f"Title: {audit.title}")
    print(f"Tables: {audit.table_count} | Primary NCT: {audit.primary_nct or 'None'}")
    print(f"Summary: {dict(counts)}")
    for sev in ("HARD_ERROR", "OCR_WARNING", "REGISTRY_FLAG", "SOFT_CHECK"):
        for f in audit.findings:
            if f.severity == sev:
                loc = f"Table {f.table_idx + 1}" if f.table_idx >= 0 else "Full Text"
                print(f"  [{f.severity}] ({f.check_id}) {loc} | {f.row_label} | {f.cell_value} -> {f.detail}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
