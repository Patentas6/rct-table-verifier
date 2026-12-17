"""Data models for the deterministic clinical-trial verification engine."""
from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any


@dataclass
class TableData:
    table_idx: int
    label: str
    caption: str
    headers: list[str]
    rows: list[list[str]]
    footnotes: str = ""
    source: str = "jats_xml"


@dataclass
class Finding:
    severity: str  # HARD_ERROR | SOFT_CHECK | OCR_WARNING | REGISTRY_FLAG | INFO_NOTE
    check_id: str
    table_idx: int
    row_idx: int
    col_idx: int
    row_label: str
    col_label: str
    cell_value: str
    detail: str
    confidence: str = "high"  # high | medium | low
    also_row_idx: int = -1
    also_col_idx: int = -1

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class RegistrySummary:
    nct_id: str
    overall_status: str
    phases: list[str]
    sponsor: str
    registry_enrollment: int | None
    paper_reported_n: int | None
    primary_completion: str
    has_results: bool | None
    primary_outcomes: list[dict[str, Any]]
    flags: list[Finding] = field(default_factory=list)
    study_first_submit: str = ""
    start_date: str = ""
    results_first_submit: str = ""
    registration_delay_days: int | None = None
    results_delay_days: int | None = None


@dataclass
class PaperAudit:
    pmcid: str
    title: str
    journal: str
    pub_year: str
    license: str
    url: str
    doi: str
    primary_nct: str
    all_ncts: list[str]
    table_count: int
    tables: list[TableData]
    findings: list[Finding]
    registry: RegistrySummary | None

    def to_dict(self) -> dict[str, Any]:
        return {
            "pmcid": self.pmcid,
            "title": self.title,
            "journal": self.journal,
            "pub_year": self.pub_year,
            "license": self.license,
            "url": self.url,
            "doi": self.doi,
            "primary_nct": self.primary_nct,
            "all_ncts": self.all_ncts,
            "table_count": self.table_count,
            "tables": [asdict(t) for t in self.tables],
            "findings": [f.to_dict() for f in self.findings],
            "registry": asdict(self.registry) if self.registry else None,
        }
