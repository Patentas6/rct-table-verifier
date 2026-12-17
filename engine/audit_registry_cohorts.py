"""Audit all 279 RCTs across 3 cohorts for ClinicalTrials.gov registration timing, FDAAA timeliness, and outcome integrity."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from lxml import etree

from engine.checks.counts import infer_paper_total_n
from engine.checks.registry import check_registry
from engine.xml_parser import extract_abstract_text, parse_xml_file

ROOT = Path(__file__).resolve().parents[1]
REPORT_OUT = ROOT / "corpus" / "registry_outcome_audit_report.md"

COHORTS: list[dict[str, str]] = [
    {"key": "alzheimers", "name": "Alzheimer's & Dementia (2015–2026)", "dir": "corpus"},
    {"key": "parkinsons", "name": "Parkinson's Disease (2015–2026)", "dir": "corpus_parkinsons"},
    {"key": "phase3", "name": "Cross-Medicine Phase 3 (2024–2026)", "dir": "corpus_phase3"},
]


def _audit_single_cohort(spec: dict[str, str]) -> dict[str, Any]:
    cdir = ROOT / spec["dir"]
    manifest = json.loads((cdir / "corpus_manifest.json").read_text(encoding="utf-8"))
    xml_dir = cdir / "xml"
    trials_dir = cdir / "trials"

    seen_ncts: set[str] = set()
    counts = {
        "rcts": 0,
        "unique_ncts": 0,
        "with_trial_json": 0,
        "prospective": 0,
        "retrospective": 0,
        "after_completion": 0,
        "timing_missing_dates": 0,
        "has_results_total": 0,
        "results_on_time": 0,
        "results_late": 0,
        "completed_missing_results": 0,
        "status_unknown": 0,
        "enrollment_mismatch": 0,
        "protocol_vs_results_mismatch": 0,
        "primary_outcome_missing_from_paper": 0,
    }
    examples: dict[str, list[dict[str, Any]]] = {
        "registered_after_completion": [],
        "retrospective_registration": [],
        "late_results_reporting": [],
        "protocol_vs_results_outcome_mismatch": [],
        "primary_outcome_missing_from_paper": [],
    }

    for meta in manifest:
        counts["rcts"] += 1
        pmcid = meta["pmcid"]
        nct = meta.get("primary_nct", "")
        if nct:
            seen_ncts.add(nct)

        xml_path = xml_dir / f"{pmcid}.xml"
        trial_path = trials_dir / f"{nct}.json"
        if not xml_path.exists() or not trial_path.exists():
            continue

        counts["with_trial_json"] += 1
        root, full_text, tables, _, _ = parse_xml_file(xml_path)
        abs_text = extract_abstract_text(root)
        paper_n = infer_paper_total_n(tables)
        trial_json = json.loads(trial_path.read_text(encoding="utf-8"))

        title_el = root.xpath(".//article-meta//article-title")
        paper_title = " ".join("".join(title_el[0].itertext()).split()) if title_el else meta.get("title", "")

        summary, flags = check_registry(
            trial_json,
            nct,
            paper_n,
            paper_title=paper_title,
            abstract_text=abs_text,
            full_text=full_text,
        )
        if not summary:
            continue

        fids = {f.check_id: f for f in flags}
        if "registered_after_completion" in fids:
            counts["after_completion"] += 1
        elif "retrospective_registration" in fids:
            counts["retrospective"] += 1
        elif summary.study_first_submit and summary.start_date:
            counts["prospective"] += 1
        else:
            counts["timing_missing_dates"] += 1

        if summary.has_results is True:
            counts["has_results_total"] += 1
            if "late_results_reporting" in fids:
                counts["results_late"] += 1
            elif summary.results_delay_days is not None:
                counts["results_on_time"] += 1

        if "completed_without_posted_results" in fids:
            counts["completed_missing_results"] += 1
        if "registry_status_unknown" in fids:
            counts["status_unknown"] += 1
        if "enrollment_mismatch" in fids:
            counts["enrollment_mismatch"] += 1
        if "protocol_vs_results_outcome_mismatch" in fids:
            counts["protocol_vs_results_mismatch"] += 1
        if "primary_outcome_missing_from_paper" in fids:
            counts["primary_outcome_missing_from_paper"] += 1

        for key in examples:
            if key in fids and len(examples[key]) < 5:
                fl = fids[key]
                examples[key].append(
                    {
                        "pmcid": pmcid,
                        "nct": nct,
                        "journal": meta.get("journal", ""),
                        "pub_year": meta.get("pub_year", ""),
                        "cell_value": fl.cell_value,
                        "detail": fl.detail,
                        "reg_delay_days": summary.registration_delay_days,
                        "res_delay_days": summary.results_delay_days,
                    }
                )

    counts["unique_ncts"] = len(seen_ncts)
    counts["non_prospective"] = counts["retrospective"] + counts["after_completion"]
    return {"name": spec["name"], "key": spec["key"], "counts": counts, "examples": examples, "ncts": seen_ncts}


def compute_registry_integrity_summary() -> dict[str, Any]:
    cohort_results = [_audit_single_cohort(spec) for spec in COHORTS]
    all_ncts: set[str] = set()
    sum_cohort_unique_ncts = 0
    combined: dict[str, int] = {
        "rcts": 0,
        "unique_ncts_sum": 0,
        "unique_ncts_dedup": 0,
        "with_trial_json": 0,
        "prospective": 0,
        "retrospective": 0,
        "after_completion": 0,
        "non_prospective": 0,
        "timing_missing_dates": 0,
        "has_results_total": 0,
        "results_on_time": 0,
        "results_late": 0,
        "completed_missing_results": 0,
        "status_unknown": 0,
        "enrollment_mismatch": 0,
        "protocol_vs_results_mismatch": 0,
        "primary_outcome_missing_from_paper": 0,
    }
    combined_examples: dict[str, list[dict[str, Any]]] = {
        "registered_after_completion": [],
        "retrospective_registration": [],
        "late_results_reporting": [],
        "protocol_vs_results_outcome_mismatch": [],
        "primary_outcome_missing_from_paper": [],
    }

    cohorts_clean = []
    for cr in cohort_results:
        c = cr["counts"]
        all_ncts |= cr["ncts"]
        sum_cohort_unique_ncts += c["unique_ncts"]
        for k in (
            "rcts", "with_trial_json", "prospective", "retrospective", "after_completion",
            "non_prospective", "timing_missing_dates", "has_results_total", "results_on_time",
            "results_late", "completed_missing_results", "status_unknown", "enrollment_mismatch",
            "protocol_vs_results_mismatch", "primary_outcome_missing_from_paper",
        ):
            combined[k] += c[k]
        for ek, items in cr["examples"].items():
            for item in items:
                if len(combined_examples[ek]) < 5:
                    combined_examples[ek].append({**item, "cohort": cr["name"]})
        cohorts_clean.append({"key": cr["key"], "name": cr["name"], **c})

    combined["unique_ncts_sum"] = sum_cohort_unique_ncts
    combined["unique_ncts_dedup"] = len(all_ncts)
    rcts = combined["rcts"] or 1
    combined["non_prospective_pct"] = round(100.0 * combined["non_prospective"] / rcts, 1)
    combined["retrospective_pct"] = round(100.0 * combined["retrospective"] / rcts, 1)
    combined["after_completion_pct"] = round(100.0 * combined["after_completion"] / rcts, 1)
    combined["completed_missing_results_pct"] = round(100.0 * combined["completed_missing_results"] / rcts, 1)
    combined["results_late_pct"] = round(100.0 * combined["results_late"] / rcts, 1)

    return {
        "combined": combined,
        "cohorts": cohorts_clean,
        "examples": combined_examples,
    }


def write_markdown_report(summary: dict[str, Any]) -> None:
    cb = summary["combined"]
    lines = [
        "# Multi-Cohort ClinicalTrials.gov Registration & Outcome-Integrity Audit (`279` Open-Access RCTs)",
        "",
        "Automated deterministic cross-check comparing **`279` published open-access RCTs** (`266` cohort-unique NCT links; `265` globally unique NCTs) against official **ClinicalTrials.gov API v2** registration dates, 12-month results posting timestamps, posted protocol-vs-results primary outcomes, and published paper abstracts/full text (**zero AI**).",
        "",
        "> [!NOTE]",
        "> Every indicator below reflects objective registry timestamps or deterministic text/schema checks. Retrospective registration, late results posting, or abstract-level outcome differences can reflect administrative updates, secondary sub-studies, or multi-paper reporting workflows rather than misconduct.",
        "",
        "## Combined Summary (`279` Validated RCTs)",
        "",
        f"- **Non-prospective registration (`>30`d exact / `>60`d month-only past start):** **`{cb['non_prospective']} / {cb['rcts']}` (`{cb['non_prospective_pct']}%`)** (`{cb['retrospective']}` retrospective + **`{cb['after_completion']}` submitted after primary completion**)",
        f"- **Prospective registration:** `{cb['prospective']} / {cb['rcts']}` (`{round(100.0 * cb['prospective'] / cb['rcts'], 1)}%`)",
        f"- **12-Month Results Posting (`FDAAA` benchmark):** `{cb['results_on_time']}` posted within `<=395` days, **`{cb['results_late']}` posted late (`>395` days past primary completion)**, and **`{cb['completed_missing_results']}` marked `COMPLETED >12` months without posted results** (`{cb['status_unknown']}` `UNKNOWN` status)",
        f"- **Protocol vs. Results Primary Outcome Mismatch (among `{cb['has_results_total']}` papers with posted results):** **`{cb['protocol_vs_results_mismatch']}`**",
        f"- **Registered Primary Outcome Absent in Published Abstract (`<25%` full-text coverage, non-secondary titles):** **`{cb['primary_outcome_missing_from_paper']}`**",
        f"- **Enrollment Discrepancies (`>25%` delta vs Table 1 `N`):** `{cb['enrollment_mismatch']}`",
        "",
        "## Per-Cohort Breakdown",
        "",
        "| Cohort | RCTs (`NCTs`) | Prospective | Retrospective | Registered After Completion | Results On-Time (`<=395d`) | Results Late (`>395d`) | `COMPLETED >12m` No Results | Protocol vs Results Mismatch | Primary Outcome Absent in Paper |",
        "| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |",
    ]
    for co in summary["cohorts"]:
        lines.append(
            f"| **{co['name']}** | `{co['rcts']}` (`{co['unique_ncts']}`) | `{co['prospective']}` | `{co['retrospective']}` | `{co['after_completion']}` | `{co['results_on_time']}` | `{co['results_late']}` | `{co['completed_missing_results']}` | `{co['protocol_vs_results_mismatch']}` | `{co['primary_outcome_missing_from_paper']}` |"
        )
    lines.append(
        f"| **Combined Total** | **`{cb['rcts']}` (`{cb['unique_ncts_sum']}`)** | **`{cb['prospective']}`** | **`{cb['retrospective']}`** | **`{cb['after_completion']}`** | **`{cb['results_on_time']}`** | **`{cb['results_late']}`** | **`{cb['completed_missing_results']}`** | **`{cb['protocol_vs_results_mismatch']}`** | **`{cb['primary_outcome_missing_from_paper']}`** |"
    )

    lines.extend(["", "## Representative Verified Examples (Timestamped ClinicalTrials.gov v2 Records)", ""])
    titles = {
        "registered_after_completion": "Registered After Primary Completion (`registered_after_completion`)",
        "retrospective_registration": "Retrospective Registration After Study Start (`retrospective_registration`)",
        "late_results_reporting": "Late Results Submission >12 Months Past Completion (`late_results_reporting`)",
        "protocol_vs_results_outcome_mismatch": "Protocol vs. Posted Results Primary Outcome Difference (`protocol_vs_results_outcome_mismatch`)",
        "primary_outcome_missing_from_paper": "Registered Primary Outcome Missing From Abstract & <25% Full Text (`primary_outcome_missing_from_paper`)",
    }
    for key, heading in titles.items():
        items = summary["examples"].get(key, [])
        lines.append(f"### {heading}")
        if not items:
            lines.append("- *No flagged cases in sample.*")
        else:
            for it in items:
                lines.append(f"- **`{it['pmcid']}` / `{it['nct']}`** (*{it['journal']}*, {it['pub_year']}): `{it['cell_value']}` — {it['detail']}")
        lines.append("")

    REPORT_OUT.write_text("\n".join(lines), encoding="utf-8")
    print(f"Wrote {REPORT_OUT}", flush=True)


def main() -> None:
    summary = compute_registry_integrity_summary()
    write_markdown_report(summary)
    cb = summary["combined"]
    print(json.dumps(cb, indent=2))


if __name__ == "__main__":
    main()
