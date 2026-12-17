"""Main audit entrypoint combining table checks, inline statchecks, and ClinicalTrials.gov checks."""
from __future__ import annotations

from typing import Any

from engine.checks import (
    check_clinical_table,
    check_counts_table,
    check_inline_stats,
    check_integrity_table,
    check_ocr_table,
    check_registry,
    check_stats_table,
    infer_paper_total_n,
)
from engine.models import Finding, PaperAudit, TableData


def audit_paper(
    tables: list[TableData],
    full_text: str,
    trial_json: dict[str, Any] | None,
    paper_meta: dict[str, Any],
    abstract_text: str = "",
) -> PaperAudit:
    findings: list[Finding] = []
    for tbl in tables:
        findings.extend(check_ocr_table(tbl))
        findings.extend(check_counts_table(tbl))
        findings.extend(check_stats_table(tbl))
        findings.extend(check_clinical_table(tbl))
        findings.extend(check_integrity_table(tbl))

    if full_text:
        findings.extend(check_inline_stats(full_text))

    paper_n = infer_paper_total_n(tables)
    abs_txt = abstract_text if abstract_text else (full_text[:2500] if full_text else "")
    reg_summary, reg_flags = check_registry(
        trial_json,
        paper_meta.get("primary_nct", ""),
        paper_n,
        paper_title=paper_meta.get("title", ""),
        abstract_text=abs_txt,
        full_text=full_text,
    )
    findings.extend(reg_flags)

    return PaperAudit(
        pmcid=paper_meta["pmcid"],
        title=paper_meta["title"],
        journal=paper_meta["journal"],
        pub_year=str(paper_meta.get("pub_year", "")),
        license=paper_meta.get("license", ""),
        url=paper_meta.get("url", ""),
        doi=paper_meta.get("doi", ""),
        primary_nct=paper_meta.get("primary_nct", ""),
        all_ncts=paper_meta.get("all_ncts", []),
        table_count=len(tables),
        tables=tables,
        findings=findings,
        registry=reg_summary,
    )
