"""Run the hardened deterministic audit engine across the CC-BY Alzheimer's RCT corpus (CPU-instant)."""
from __future__ import annotations

import argparse
import csv
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from engine.runner import audit_paper  # noqa: E402
from engine.xml_parser import parse_xml_file  # noqa: E402

CORPUS_DIR = ROOT / "corpus"
MANIFEST_PATH = CORPUS_DIR / "corpus_manifest.json"
XML_DIR = CORPUS_DIR / "xml"
TRIALS_DIR = CORPUS_DIR / "trials"

DATASET_OUT = CORPUS_DIR / "alzheimers_rct_dataset.json"
CSV_OUT = CORPUS_DIR / "alzheimers_rct_summary.csv"
REPORT_OUT = CORPUS_DIR / "alzheimers_rct_audit_report.md"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--corpus-dir", type=str, default="corpus")
    parser.add_argument("--prefix", type=str, default="alzheimers")
    parser.add_argument("--title", type=str, default="Alzheimer's & Dementia CC-BY RCT Audit Report")
    args = parser.parse_args()

    corpus_arg = Path(args.corpus_dir)
    corpus_dir = corpus_arg if corpus_arg.is_absolute() else (ROOT / corpus_arg).resolve()
    manifest_path = corpus_dir / "corpus_manifest.json"
    xml_dir = corpus_dir / "xml"
    trials_dir = corpus_dir / "trials"
    dataset_out = corpus_dir / f"{args.prefix}_rct_dataset.json"
    csv_out = corpus_dir / f"{args.prefix}_rct_summary.csv"
    report_out = corpus_dir / f"{args.prefix}_rct_audit_report.md"

    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    audits = []
    sev_totals: Counter[str] = Counter()
    check_totals: Counter[str] = Counter()
    hard_by_check: dict[str, list[tuple[dict[str, Any], dict[str, Any]]]] = defaultdict(list)
    soft_by_check: dict[str, list[tuple[dict[str, Any], dict[str, Any]]]] = defaultdict(list)
    reg_by_check: dict[str, list[tuple[dict[str, Any], dict[str, Any]]]] = defaultdict(list)

    csv_rows: list[list[Any]] = []

    for meta in manifest:
        pmcid = meta["pmcid"]
        xml_path = xml_dir / f"{pmcid}.xml"
        trial_path = trials_dir / f"{meta['primary_nct']}.json"
        _, full_text, tables, _, _ = parse_xml_file(xml_path)
        trial_json = json.loads(trial_path.read_text(encoding="utf-8")) if trial_path.exists() else None

        audit = audit_paper(tables, full_text, trial_json, meta)
        audit_dict = audit.to_dict()
        audits.append(audit_dict)

        p_sevs = Counter(f.severity for f in audit.findings)
        for f in audit.findings:
            sev_totals[f.severity] += 1
            check_totals[(f.severity, f.check_id)] += 1
            fd = f.to_dict()
            if f.severity == "HARD_ERROR":
                hard_by_check[f.check_id].append((meta, fd))
            elif f.severity == "SOFT_CHECK":
                soft_by_check[f.check_id].append((meta, fd))
            elif f.severity == "REGISTRY_FLAG":
                reg_by_check[f.check_id].append((meta, fd))

        reg = audit.registry
        csv_rows.append(
            [
                pmcid,
                meta["primary_nct"],
                meta["pub_year"],
                meta["journal"],
                meta["license"],
                audit.table_count,
                reg.overall_status if reg else "",
                reg.registry_enrollment if reg else "",
                reg.paper_reported_n if reg else "",
                reg.has_results if reg else "",
                p_sevs["HARD_ERROR"],
                p_sevs["SOFT_CHECK"],
                p_sevs["OCR_WARNING"],
                p_sevs["REGISTRY_FLAG"],
                meta["url"],
            ]
        )

    dataset_out.write_text(json.dumps(audits, indent=2), encoding="utf-8")

    with csv_out.open("w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(
            [
                "PMCID",
                "Primary_NCT",
                "Year",
                "Journal",
                "License",
                "Tables",
                "Registry_Status",
                "Registry_Enrollment",
                "Paper_Table1_N",
                "Has_Results_Posted",
                "Hard_Errors",
                "Soft_Checks",
                "OCR_Warnings",
                "Registry_Flags",
                "EuropePMC_URL",
            ]
        )
        w.writerows(csv_rows)

    papers_with_hard = sum(1 for r in csv_rows if r[10] > 0)
    papers_with_reg = sum(1 for r in csv_rows if r[13] > 0)

    lines = [
        f"# {args.title}",
        "",
        f"- **Corpus Size:** {len(audits)} completed `CC-BY`/`CC0` RCT results papers ({sum(a['table_count'] for a in audits)} extracted JATS XML tables)",
        f"- **Papers with `>= 1` HARD_ERROR:** {papers_with_hard}/{len(audits)}",
        f"- **Papers with `>= 1` REGISTRY_FLAG:** {papers_with_reg}/{len(audits)}",
        f"- **Severity Totals:** {dict(sev_totals)}",
        "",
        "## Breakdown by Check Rule",
        "",
        "| Severity | Check ID | Count |",
        "| :--- | :--- | ---: |",
    ]
    for (sev, cid), cnt in sorted(check_totals.items(), key=lambda x: (x[0][0], -x[1])):
        lines.append(f"| {sev} | `{cid}` | {cnt} |")

    lines.extend(["", "## All `HARD_ERROR` Findings (For Calibration & Verification)", ""])
    if not hard_by_check:
        lines.append("- None.")
    for cid, items in sorted(hard_by_check.items()):
        lines.append(f"### `{cid}` ({len(items)} flags)")
        for meta, fd in items:
            tbl_num = f"Table {fd['table_idx'] + 1}" if fd["table_idx"] >= 0 else "Full Text"
            lines.append(
                f"- **{meta['pmcid']}** ([EuropePMC]({meta['url']}) | `{meta['primary_nct']}`) — "
                f"**{tbl_num}** | row=`{fd['row_label']}` | col=`{fd['col_label']}` | cell=`{fd['cell_value']}` -> {fd['detail']}"
            )
        lines.append("")

    lines.extend(["## `SOFT_CHECK` Summary (Sample up to 25)", ""])
    for cid, items in sorted(soft_by_check.items()):
        lines.append(f"### `{cid}` ({len(items)} flags)")
        for meta, fd in items[:15]:
            tbl_num = f"Table {fd['table_idx'] + 1}" if fd["table_idx"] >= 0 else "Full Text"
            lines.append(f"- **{meta['pmcid']}** ({tbl_num}, `{fd['row_label']}`): {fd['detail']}")
        if len(items) > 15:
            lines.append(f"- *...and {len(items) - 15} more.*")
        lines.append("")

    lines.extend(["## `REGISTRY_FLAG` Summary", ""])
    for cid, items in sorted(reg_by_check.items()):
        lines.append(f"### `{cid}` ({len(items)} flags)")
        for meta, fd in items[:25]:
            lines.append(
                f"- **{meta['pmcid']}** (`{meta['primary_nct']}` | {meta['journal']} {meta['pub_year']}): {fd['detail']}"
            )
        if len(items) > 25:
            lines.append(f"- *...and {len(items) - 25} more.*")
        lines.append("")

    report_out.write_text("\n".join(lines), encoding="utf-8")
    print(f"Batch audit complete: {len(audits)} papers -> {report_out}")
    print(f"Totals: {dict(sev_totals)}")


if __name__ == "__main__":
    main()
