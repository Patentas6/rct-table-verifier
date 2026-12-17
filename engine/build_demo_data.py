"""Build docs/demo_data.json from verified JATS XML trials using the deterministic engine."""
from __future__ import annotations

import json
import pathlib
from typing import Any

from engine.audit_registry_cohorts import compute_registry_integrity_summary
from engine.checks import (
    check_clinical_table,
    check_counts_table,
    check_integrity_table,
    check_ocr_table,
    check_stats_table,
)
from engine.xml_parser import _clean_text, parse_xml_file

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT_PATH = ROOT / "docs" / "demo_data.json"

SHOWCASE_SPECS: list[dict[str, str]] = [
    {
        "pmcid": "PMC7489025",
        "xml_path": "corpus/xml/PMC7489025.xml",
        "cohort": "Alzheimer's & Dementia",
        "highlight": "Swapped Systolic vs. Diastolic Blood Pressure rows (SBP 76–78 < DBP 124–126 mmHg)",
    },
    {
        "pmcid": "PMC8527762",
        "xml_path": "corpus/xml/PMC8527762.xml",
        "cohort": "Alzheimer's & Dementia",
        "highlight": "Transposed Patient vs. Caregiver Education Total blocks in Table 1",
    },
    {
        "pmcid": "PMC11415969",
        "xml_path": "corpus_parkinsons/xml/PMC11415969.xml",
        "cohort": "Parkinson's Disease (eClinicalMedicine)",
        "highlight": "Point estimate 0.05 outside printed 95% CI (0.08–0.18) in Table 3",
    },
    {
        "pmcid": "PMC10511565",
        "xml_path": "corpus_parkinsons/xml/PMC10511565.xml",
        "cohort": "Parkinson's Disease (J Neurol)",
        "highlight": "Inverted MDS-UPDRS 2 min–max ranges 9 (4–2) & 11 (3–3) in Table 1",
    },
    {
        "pmcid": "PMC12875868",
        "xml_path": "corpus_phase3/xml/PMC12875868.xml",
        "cohort": "Phase 3 Hematology (Leukemia)",
        "highlight": "Arm sum 1 + 1 = 2 printed as Total 1 (1) on ponatinib + swapped Table 1/2 captions",
    },
    {
        "pmcid": "PMC13634175",
        "xml_path": "corpus_phase3/xml/PMC13634175.xml",
        "cohort": "Phase 3 Oncology (MedComm)",
        "highlight": "Subgroup 3 (N = 71) overflowed by Women 35 + Men 39 = 74 in Table 2",
    },
]

BENCHMARK_SUMMARY: dict[str, Any] = {
    "total_rcts": 279,
    "total_tables": 910,
    "unique_ncts": 266,
    "hard_error_papers": 35,
    "hard_error_rate_pct": 12.5,
    "hard_error_flags": 124,
    "visually_confirmed": "24 / 24 (100%)",
    "registry_flag_papers": 210,
    "registry_flag_rate_pct": 75.3,
    "cohorts": [
        {"name": "Alzheimer's & Dementia (2015–2026)", "rcts": 122, "tables": 415, "hard_papers": 15, "hard_rate_pct": 12.3, "registry_papers": 92},
        {"name": "Parkinson's Disease (2015–2026)", "rcts": 84, "tables": 266, "hard_papers": 13, "hard_rate_pct": 15.5, "registry_papers": 73},
        {"name": "Cross-Medicine Phase 3 (2024–2026)", "rcts": 73, "tables": 229, "hard_papers": 7, "hard_rate_pct": 9.6, "registry_papers": 45},
    ],
}


def build_showcase_entry(spec: dict[str, str]) -> dict[str, Any]:
    xml_file = ROOT / spec["xml_path"]
    root, _, tables, _, all_ncts = parse_xml_file(xml_file)

    title_el = root.xpath(".//article-meta//article-title")
    journal_el = root.xpath(".//journal-meta//journal-title")
    doi_el = root.xpath(".//article-meta//article-id[@pub-id-type='doi']")
    year_el = root.xpath(".//article-meta//pub-date/year")
    license_el = root.xpath(".//article-meta//permissions//license-p")

    title = _clean_text(title_el[0]) if title_el else spec["pmcid"]
    journal = _clean_text(journal_el[0]) if journal_el else ""
    doi = _clean_text(doi_el[0]) if doi_el else ""
    pub_year = _clean_text(year_el[0]) if year_el else ""
    license_txt = _clean_text(license_el[0])[:160] if license_el else "CC-BY"

    flagged_tables: list[dict[str, Any]] = []
    all_hard_findings: list[dict[str, Any]] = []

    for tbl in tables:
        tbl_findings = []
        tbl_findings.extend(check_ocr_table(tbl))
        tbl_findings.extend(check_counts_table(tbl))
        tbl_findings.extend(check_stats_table(tbl))
        tbl_findings.extend(check_clinical_table(tbl))
        tbl_findings.extend(check_integrity_table(tbl))

        hard_here = [f for f in tbl_findings if f.severity == "HARD_ERROR"]
        if not hard_here:
            continue

        flagged_tables.append(
            {
                "table_idx": tbl.table_idx,
                "label": tbl.label,
                "caption": tbl.caption,
                "headers": tbl.headers,
                "rows": tbl.rows,
                "footnotes": tbl.footnotes,
                "findings": [f.to_dict() for f in tbl_findings],
            }
        )
        all_hard_findings.extend(f.to_dict() for f in hard_here)

    if not flagged_tables:
        raise RuntimeError(f"Expected HARD_ERROR tables for {spec['pmcid']}, got 0.")

    return {
        "pmcid": spec["pmcid"],
        "cohort": spec["cohort"],
        "highlight": spec["highlight"],
        "title": title,
        "journal": journal,
        "pub_year": pub_year,
        "doi": doi,
        "pmc_url": f"https://pmc.ncbi.nlm.nih.gov/articles/{spec['pmcid']}/",
        "primary_nct": all_ncts[0] if all_ncts else "",
        "license_note": license_txt,
        "total_tables_in_paper": len(tables),
        "hard_error_count": len(all_hard_findings),
        "tables": flagged_tables,
    }


def main() -> None:
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    trials = [build_showcase_entry(spec) for spec in SHOWCASE_SPECS]
    registry_integrity = compute_registry_integrity_summary()
    payload = {
        "benchmark": BENCHMARK_SUMMARY,
        "showcase_trials": trials,
        "registry_integrity": registry_integrity,
    }
    OUT_PATH.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Wrote {OUT_PATH} ({OUT_PATH.stat().st_size} bytes, {len(trials)} showcase trials + 279-RCT registry integrity)")


if __name__ == "__main__":
    main()
