"""Standalone weekly watchdog scanning newly published CC-BY RCTs on Europe PMC (0% GPU, zero LLM)."""
from __future__ import annotations

import argparse
from collections import Counter
from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
import sys
from typing import Any
import urllib.error
import urllib.parse
import urllib.request

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from engine.report_html import render_html_report  # noqa: E402
from engine.runner import audit_paper  # noqa: E402
from engine.xml_parser import is_completed_rct_results, parse_xml_file  # noqa: E402

EPMC_SEARCH_URL = "https://www.ebi.ac.uk/europepmc/webservices/rest/search"
EPMC_XML_URL = "https://www.ebi.ac.uk/europepmc/webservices/rest/{pmcid}/fullTextXML"
CT_STUDY_URL = "https://clinicaltrials.gov/api/v2/studies/{nct}"
HEADERS = {"User-Agent": "rct-table-verifier-watchdog/0.3.0 (https://github.com/Patentas6/rct-table-verifier)"}
EXCLUDE_META_TERMS = (
    "protocol",
    "systematic review",
    "meta-analysis",
    "meta analysis",
    "rationale and design",
    "study design",
    "commentary",
    "editorial",
    "corrigendum",
    "erratum",
    "correction",
    "scoping review",
    "narrative review",
    "review",
)


def _fetch_bytes(url: str, timeout: int = 20) -> bytes | None:
    req = urllib.request.Request(url, headers=HEADERS)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.read()
    except (urllib.error.URLError, TimeoutError, OSError):
        return None


def _build_query(start_date: str, end_date: str, diseases: str) -> str:
    base = (
        '(TITLE:(randomized) OR TITLE:(randomised) OR TITLE:("clinical trial") OR TITLE:("phase 3") OR TITLE:("phase III")) '
        'AND OPEN_ACCESS:y AND LICENSE:"cc by" '
        f"AND FIRST_PDATE:[{start_date} TO {end_date}]"
    )
    raw = diseases.strip().lower()
    if raw and raw not in ("*", "all"):
        terms = [t.strip() for t in diseases.split(",") if t.strip()]
        if terms:
            dis_clause = " OR ".join(f'TITLE:("{t}*")' if " " in t else f"TITLE:({t}*)" for t in terms)
            return f"({dis_clause}) AND {base}"
    return base


def _is_commercial_cc(lic: str | None) -> bool:
    if not lic:
        return False
    low = lic.lower()
    return ("nc" not in low) and (("cc by" in low) or ("cc-by" in low) or ("cc0" in low))


def run_watchdog(days: int, diseases: str, max_papers: int, output_dir: Path) -> dict[str, Any]:
    now_utc = datetime.now(timezone.utc).date()
    start_date = (now_utc - timedelta(days=days)).isoformat()
    end_date = now_utc.isoformat()

    query = _build_query(start_date, end_date, diseases)
    params = urllib.parse.urlencode(
        {"query": query, "format": "json", "resultType": "core", "pageSize": "100", "sort": "P_PDATE_D desc"}
    )
    raw_json = _fetch_bytes(f"{EPMC_SEARCH_URL}?{params}", timeout=25)
    search_data = json.loads(raw_json.decode("utf-8")) if raw_json else {}
    raw_results = search_data.get("resultList", {}).get("result", [])

    output_dir.mkdir(parents=True, exist_ok=True)
    xml_dir = output_dir / "xml"
    reports_dir = output_dir / "reports"
    xml_dir.mkdir(parents=True, exist_ok=True)
    reports_dir.mkdir(parents=True, exist_ok=True)

    candidates = []
    seen_pmcid: set[str] = set()
    for item in raw_results:
        pmcid = item.get("pmcid")
        if not pmcid or pmcid in seen_pmcid:
            continue
        seen_pmcid.add(pmcid)
        if str(item.get("isOpenAccess", "")).upper() != "Y" or not _is_commercial_cc(item.get("license")):
            continue
        tl = (item.get("title") or "").lower()
        if any(term in tl for term in EXCLUDE_META_TERMS):
            continue
        candidates.append(item)

    audited: list[dict[str, Any]] = []
    skipped: dict[str, str] = {}
    sev_totals: Counter[str] = Counter()

    for item in candidates:
        if len(audited) >= max_papers:
            break
        pmcid = item["pmcid"]
        xml_bytes = _fetch_bytes(EPMC_XML_URL.format(pmcid=pmcid), timeout=20)
        if not xml_bytes or len(xml_bytes) < 2000:
            skipped[pmcid] = "xml_unavailable"
            continue
        xml_path = xml_dir / f"{pmcid}.xml"
        xml_path.write_bytes(xml_bytes)
        try:
            root, full_text, tables, abs_ncts, all_ncts = parse_xml_file(xml_path)
        except Exception:
            skipped[pmcid] = "xml_parse_error"
            continue
        ok, reason = is_completed_rct_results(root)
        if not ok or not tables:
            skipped[pmcid] = reason
            continue

        primary_nct = (abs_ncts or all_ncts)[0]
        ct_bytes = _fetch_bytes(CT_STUDY_URL.format(nct=primary_nct), timeout=15)
        trial_json = json.loads(ct_bytes.decode("utf-8")) if ct_bytes else None
        meta = {
            "pmcid": pmcid,
            "pmid": item.get("pmid"),
            "doi": item.get("doi"),
            "title": item.get("title", ""),
            "journal": item.get("journalInfo", {}).get("journal", {}).get("title", "Unknown Journal"),
            "pub_year": str(item.get("pubYear") or ""),
            "license": item.get("license", ""),
            "url": f"https://europepmc.org/article/PMC/{pmcid}",
            "primary_nct": primary_nct,
            "all_ncts": all_ncts,
        }
        audit = audit_paper(tables, full_text, trial_json, meta)
        audited.append(audit.to_dict())

        for f in audit.findings:
            sev_totals[f.severity] += 1

        needs_html = any(
            f.severity == "HARD_ERROR" or f.check_id == "baseline_carlisle_stouffer_extreme"
            for f in audit.findings
        )
        if needs_html:
            html_out = reports_dir / f"{pmcid}.html"
            html_out.write_text(render_html_report(audit, source_name=pmcid), encoding="utf-8")

    summary = {
        "window": {"start_date": start_date, "end_date": end_date, "days": days},
        "diseases": diseases,
        "europepmc_hit_count": search_data.get("hitCount", 0),
        "filtered_candidates": len(candidates),
        "validated_rcts": len(audited),
        "skipped": skipped,
        "severity_totals": dict(sev_totals),
        "audits": audited,
    }
    (output_dir / "watchdog_results.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")

    lines = [
        f"# Weekly RCT Watchdog Report ({start_date} to {end_date})",
        "",
        f"- **Query Diseases:** `{diseases}`",
        f"- **Europe PMC Hits (`CC-BY`, Open Access):** `{search_data.get('hitCount', 0)}` (`{len(candidates)}` filtered non-protocol candidates)",
        f"- **Validated Completed RCTs Audited:** `{len(audited)}`",
        f"- **Finding Totals:** `{dict(sev_totals)}`",
        "",
        "## Flagged Papers (`HARD_ERROR` or Carlisle-Stouffer Extreme)",
        "",
    ]
    flagged_any = False
    for a in audited:
        hi = [
            f
            for f in a["findings"]
            if f["severity"] == "HARD_ERROR" or f["check_id"] == "baseline_carlisle_stouffer_extreme"
        ]
        if not hi:
            continue
        flagged_any = True
        lines.append(f"### {a['pmcid']} (`{a['primary_nct']}` | {a['journal']} {a['pub_year']})")
        lines.append(f"- **Title:** {a['title']}")
        lines.append(f"- **URL:** {a['url']} · **HTML Report:** `reports/{a['pmcid']}.html`")
        for f in hi:
            loc = f"Table {f['table_idx'] + 1}" if f["table_idx"] >= 0 else "Full Text"
            lines.append(f"  - [{f['severity']}] `{f['check_id']}` ({loc}, `{f['row_label']}`): {f['detail']}")
        lines.append("")
    if not flagged_any:
        lines.append("- No `HARD_ERROR` or extreme Carlisle-Stouffer flags detected in this window.")

    (output_dir / "watchdog_report.md").write_text("\n".join(lines), encoding="utf-8")
    print(
        f"Watchdog complete ({start_date}..{end_date}): {len(candidates)} candidates -> "
        f"{len(audited)} audited RCTs | totals={dict(sev_totals)}"
    )
    return summary


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Scan newly published open-access RCTs on Europe PMC.")
    parser.add_argument("--days", type=int, default=14)
    parser.add_argument("--diseases", type=str, default="alzheimer,dementia,parkinson")
    parser.add_argument("--max-papers", type=int, default=30)
    parser.add_argument("--output-dir", type=Path, default=Path("watchdog_out"))
    args = parser.parse_args(argv)
    run_watchdog(args.days, args.diseases, args.max_papers, args.output_dir)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
