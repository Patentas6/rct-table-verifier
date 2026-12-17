"""Harvest, validate, and deterministically audit 1,000+ recent (2025–2026) CC-BY/CC0 open-access RCTs across all of medicine."""
from __future__ import annotations

import argparse
import csv
import json
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from typing import Any

from lxml import etree

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from engine.runner import audit_paper  # noqa: E402
from engine.xml_parser import (  # noqa: E402
    extract_abstract_text,
    extract_ncts_from_xml,
    is_completed_rct_results,
    parse_xml_file,
)

OUT_DIR = ROOT / "corpus_allmed"
XML_DIR = OUT_DIR / "xml"
TRIALS_DIR = OUT_DIR / "trials"
CANDIDATES_CACHE = XML_DIR / "_epmc_candidates.json"

REPORT_OUT = OUT_DIR / "allmed_1000_audit_report.md"
CSV_OUT = OUT_DIR / "allmed_1000_summary.csv"
LEDGER_JSON_OUT = ROOT / "docs" / "ledger_1000.json"

EXISTING_XML_DIRS = [ROOT / "corpus" / "xml", ROOT / "corpus_parkinsons" / "xml", ROOT / "corpus_phase3" / "xml"]
EXISTING_TRIAL_DIRS = [ROOT / "corpus" / "trials", ROOT / "corpus_parkinsons" / "trials", ROOT / "corpus_phase3" / "trials"]

EPMC_SEARCH_URL = "https://www.ebi.ac.uk/europepmc/webservices/rest/search"
NCBI_EFETCH_URL = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi"
EPMC_XML_URL = "https://www.ebi.ac.uk/europepmc/webservices/rest/{pmcid}/fullTextXML"
CT_STUDY_URL = "https://clinicaltrials.gov/api/v2/studies/{nct}"
HEADERS = {"User-Agent": "rct-table-verifier/0.4.0 (https://github.com/Patentas6/rct-table-verifier)"}

QUERY = (
    'OPEN_ACCESS:y AND LICENSE:cc* AND (TITLE:(randomized) OR TITLE:(randomised)) '
    'AND TITLE:(trial) AND NCT0* AND HAS_FT:y AND PUB_YEAR:[2025 TO 2026]'
)

EXCLUDE_META_TERMS = (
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


def _is_commercial_cc(lic: str | None) -> bool:
    if not lic:
        return False
    low = lic.lower()
    return ("nc" not in low) and ("nd" not in low) and (("cc by" in low) or ("cc-by" in low) or ("cc0" in low))


def _fetch_bytes(url: str, timeout: int = 20, retries: int = 3) -> bytes | None:
    for attempt in range(retries):
        try:
            req = urllib.request.Request(url, headers=HEADERS)
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return resp.read()
        except urllib.error.HTTPError as exc:
            if exc.code == 404:
                return None
            time.sleep(0.5 * (attempt + 1))
        except Exception:  # noqa: BLE001
            time.sleep(0.5 * (attempt + 1))
    return None


def collect_candidates(max_candidates: int = 2500) -> list[dict[str, Any]]:
    XML_DIR.mkdir(parents=True, exist_ok=True)
    if CANDIDATES_CACHE.exists():
        cached = json.loads(CANDIDATES_CACHE.read_text(encoding="utf-8"))
        if len(cached) >= min(max_candidates, 1800):
            print(f"Loaded {len(cached)} cached Europe PMC candidates.", flush=True)
            return cached[:max_candidates]

    candidates: list[dict[str, Any]] = []
    seen_pmc: set[str] = set()
    cursor = "*"
    page = 0

    while len(candidates) < max_candidates:
        page += 1
        params = urllib.parse.urlencode(
            {
                "query": QUERY,
                "format": "json",
                "resultType": "core",
                "pageSize": "500",
                "sort": "P_PDATE_D desc",
                "cursorMark": cursor,
            }
        )
        raw = _fetch_bytes(f"{EPMC_SEARCH_URL}?{params}", timeout=25)
        if not raw:
            break
        data = json.loads(raw.decode("utf-8"))
        results = data.get("resultList", {}).get("result", [])
        if not results:
            break

        for r in results:
            pmcid = (r.get("pmcid") or "").strip().upper()
            if not pmcid or pmcid in seen_pmc:
                continue
            lic = (r.get("license") or "").strip()
            if not _is_commercial_cc(lic):
                continue
            title = (r.get("title") or "").strip()
            tl = title.lower()
            if any(term in tl for term in EXCLUDE_META_TERMS):
                continue
            seen_pmc.add(pmcid)
            candidates.append(
                {
                    "pmcid": pmcid,
                    "title": title,
                    "journal": (r.get("journalTitle") or r.get("journalInfo", {}).get("journal", {}).get("title") or "").strip(),
                    "pub_year": str(r.get("pubYear") or ""),
                    "license": lic,
                    "doi": (r.get("doi") or "").strip(),
                }
            )
            if len(candidates) >= max_candidates:
                break

        next_cursor = data.get("nextCursorMark")
        print(f"  Europe PMC page {page}: collected {len(candidates)} filtered CC-BY/CC0 candidates", flush=True)
        if not next_cursor or next_cursor == cursor:
            break
        cursor = next_cursor

    CANDIDATES_CACHE.write_text(json.dumps(candidates, indent=2), encoding="utf-8")
    return candidates


def _find_existing_xml(pmcid: str) -> Path | None:
    local = XML_DIR / f"{pmcid}.xml"
    if local.exists():
        return local
    for d in EXISTING_XML_DIRS:
        cand = d / f"{pmcid}.xml"
        if cand.exists():
            return cand
    return None


def _validate_root(cand: dict[str, Any], root: etree._Element, skip_counts: Counter[str]) -> dict[str, Any] | None:
    try:
        ok, reason = is_completed_rct_results(root)
        if not ok:
            skip_counts[reason] += 1
            return None
        abs_ncts, all_ncts = extract_ncts_from_xml(root)
        primary_nct = abs_ncts[0] if abs_ncts else all_ncts[0]
        return {
            **cand,
            "primary_nct": primary_nct,
            "all_ncts": all_ncts,
            "url": f"https://pmc.ncbi.nlm.nih.gov/articles/{cand['pmcid']}/",
        }
    except Exception:  # noqa: BLE001
        skip_counts["xml_parse_err"] += 1
        return None


def _fetch_ncbi_batch(pmcid_nums: list[str]) -> dict[str, etree._Element]:
    url = f"{NCBI_EFETCH_URL}?db=pmc&id={','.join(pmcid_nums)}&retmode=xml"
    raw = _fetch_bytes(url, timeout=35, retries=3)
    if not raw:
        return {}
    try:
        parser = etree.XMLParser(recover=True)
        root = etree.fromstring(raw, parser)
    except Exception:  # noqa: BLE001
        return {}
    if root is None:
        return {}

    articles = root.xpath("./article") or ([root] if root.tag == "article" else [])
    found: dict[str, etree._Element] = {}
    for art in articles:
        ids = art.xpath("./front/article-meta/article-id[@pub-id-type='pmc' or @pub-id-type='pmcid']/text()")
        if not ids:
            ids = art.xpath(".//article-meta/article-id[@pub-id-type='pmc' or @pub-id-type='pmcid']/text()")
        if not ids:
            continue
        norm = ids[0].strip().upper()
        if not norm.startswith("PMC"):
            norm = f"PMC{norm}"
        found[norm] = art
    return found


def harvest_validated_rcts(candidates: list[dict[str, Any]], target: int) -> list[dict[str, Any]]:
    validated: list[dict[str, Any]] = []
    skip_counts: Counter[str] = Counter()
    batch_size = 30
    idx = 0
    parser = etree.XMLParser(recover=True)

    # First reuse any XMLs already on disk without network
    remaining: list[dict[str, Any]] = []
    for c in candidates:
        existing = _find_existing_xml(c["pmcid"])
        if existing is not None:
            dest = XML_DIR / f"{c['pmcid']}.xml"
            if existing != dest:
                dest.write_bytes(existing.read_bytes())
            try:
                root = etree.parse(str(dest), parser).getroot()
                if root is not None:
                    meta = _validate_root(c, root, skip_counts)
                    if meta:
                        validated.append(meta)
                        if len(validated) >= target:
                            return validated[:target]
            except Exception:  # noqa: BLE001
                skip_counts["xml_parse_err"] += 1
        else:
            remaining.append(c)

    print(f"  Reused disk XMLs -> {len(validated)} validated so far; batch-fetching remaining via NCBI PMC...", flush=True)

    while len(validated) < target and idx < len(remaining):
        batch = remaining[idx : idx + batch_size]
        idx += batch_size
        cand_map = {c["pmcid"]: c for c in batch}
        nums = [c["pmcid"].replace("PMC", "") for c in batch]

        articles_map = _fetch_ncbi_batch(nums)
        for pmcid, cand in cand_map.items():
            art = articles_map.get(pmcid)
            if art is None:
                skip_counts["ncbi_not_returned"] += 1
                continue
            if not art.xpath(".//body"):
                skip_counts["publisher_embargo_no_body"] += 1
                continue
            dest = XML_DIR / f"{pmcid}.xml"
            dest.write_bytes(etree.tostring(art, encoding="utf-8", xml_declaration=True))
            meta = _validate_root(cand, art, skip_counts)
            if meta:
                validated.append(meta)

        if idx % 150 == 0 or len(validated) >= target or idx >= len(remaining):
            print(
                f"  Harvested {len(validated)}/{target} validated RCTs "
                f"(batch-checked {min(idx, len(remaining))}/{len(remaining)}; top skips: {skip_counts.most_common(4)})",
                flush=True,
            )
        time.sleep(0.35)

    return validated[:target]


def _find_full_trial(nct: str) -> Path | None:
    for d in [TRIALS_DIR, *EXISTING_TRIAL_DIRS]:
        p = d / f"{nct}.json"
        if p.exists():
            try:
                j = json.loads(p.read_text(encoding="utf-8"))
                sm = j.get("protocolSection", {}).get("statusModule", {})
                if "studyFirstSubmitDate" in sm or "studyFirstPostDateStruct" in sm:
                    return p
            except Exception:  # noqa: BLE001
                pass
    return None


def fetch_missing_trials(unique_ncts: list[str]) -> None:
    TRIALS_DIR.mkdir(parents=True, exist_ok=True)
    to_fetch: list[str] = []
    reused = 0
    for nct in unique_ncts:
        dest = TRIALS_DIR / f"{nct}.json"
        src = _find_full_trial(nct)
        if src is not None:
            if src != dest:
                dest.write_bytes(src.read_bytes())
            reused += 1
        else:
            to_fetch.append(nct)

    print(f"ClinicalTrials.gov v2: {reused} reused from local caches, fetching {len(to_fetch)} new NCTs...", flush=True)
    if not to_fetch:
        return

    ok = 0
    fail = 0
    with ThreadPoolExecutor(max_workers=8) as pool:
        futs = {pool.submit(_fetch_bytes, CT_STUDY_URL.format(nct=n), 20, 3): n for n in to_fetch}
        for i, fut in enumerate(as_completed(futs), 1):
            nct = futs[fut]
            raw = fut.result()
            if raw:
                (TRIALS_DIR / f"{nct}.json").write_bytes(raw)
                ok += 1
            else:
                fail += 1
            if i % 100 == 0 or i == len(to_fetch):
                print(f"  ClinicalTrials.gov progress: {i}/{len(to_fetch)} (ok={ok}, fail={fail})", flush=True)


def run_allmed_audit(validated: list[dict[str, Any]]) -> None:
    rows_ledger: list[dict[str, Any]] = []
    csv_rows: list[list[Any]] = []
    hard_rule_counts: Counter[str] = Counter()
    reg_rule_counts: Counter[str] = Counter()
    journals: set[str] = set()
    ncts_seen: set[str] = set()

    total_tables = 0
    hard_papers = 0
    hard_flags_total = 0
    carlisle_papers = 0

    timing_counts: Counter[str] = Counter()
    results_counts: Counter[str] = Counter()
    po_missing_count = 0
    proto_res_mismatch_count = 0

    for idx, meta in enumerate(validated, 1):
        pmcid = meta["pmcid"]
        nct = meta["primary_nct"]
        xml_path = XML_DIR / f"{pmcid}.xml"
        trial_path = TRIALS_DIR / f"{nct}.json"

        root, full_text, tables, _, _ = parse_xml_file(xml_path)
        abs_text = extract_abstract_text(root)
        trial_json = json.loads(trial_path.read_text(encoding="utf-8")) if trial_path.exists() else None

        audit = audit_paper(tables, full_text, trial_json, meta, abstract_text=abs_text)
        total_tables += audit.table_count
        if meta.get("journal"):
            journals.add(meta["journal"])
        if nct:
            ncts_seen.add(nct)

        hard_flags = [f for f in audit.findings if f.severity == "HARD_ERROR"]
        reg_flags = [f for f in audit.findings if f.severity == "REGISTRY_FLAG"]
        if any(f.check_id == "baseline_carlisle_stouffer_extreme" for f in audit.findings):
            carlisle_papers += 1

        if hard_flags:
            hard_papers += 1
            hard_flags_total += len(hard_flags)
            for f in hard_flags:
                hard_rule_counts[f.check_id] += 1

        reg_ids = {f.check_id for f in reg_flags}
        for rid in reg_ids:
            reg_rule_counts[rid] += 1

        reg = audit.registry
        if "registered_after_completion" in reg_ids:
            reg_timing = "after_completion"
        elif "retrospective_registration" in reg_ids:
            reg_timing = "retrospective"
        elif reg and reg.study_first_submit and reg.start_date:
            reg_timing = "prospective"
        else:
            reg_timing = "unknown"
        timing_counts[reg_timing] += 1

        if reg and reg.has_results is True:
            res_status = "late" if "late_results_reporting" in reg_ids else "on_time"
        elif "completed_without_posted_results" in reg_ids:
            res_status = "overdue"
        elif reg and reg.overall_status == "UNKNOWN":
            res_status = "unknown_status"
        else:
            res_status = "within_12m_or_active"
        results_counts[res_status] += 1

        po_missing = "primary_outcome_missing_from_paper" in reg_ids
        if po_missing:
            po_missing_count += 1
        if "protocol_vs_results_outcome_mismatch" in reg_ids:
            proto_res_mismatch_count += 1

        hard_ids = sorted({f.check_id for f in hard_flags})
        rows_ledger.append(
            {
                "pmcid": pmcid,
                "nct": nct,
                "year": meta.get("pub_year", ""),
                "journal": meta.get("journal", ""),
                "title": (meta.get("title", "")[:140]),
                "tables": audit.table_count,
                "hard_n": len(hard_flags),
                "hard_ids": hard_ids,
                "reg_timing": reg_timing,
                "reg_delay": reg.registration_delay_days if reg else None,
                "res_status": res_status,
                "res_delay": reg.results_delay_days if reg else None,
                "po_missing": po_missing,
            }
        )
        csv_rows.append(
            [
                pmcid,
                nct,
                meta.get("pub_year", ""),
                meta.get("journal", ""),
                meta.get("license", ""),
                audit.table_count,
                len(hard_flags),
                "|".join(hard_ids),
                reg_timing,
                reg.registration_delay_days if reg else "",
                res_status,
                reg.results_delay_days if reg else "",
                "yes" if po_missing else "no",
                reg.overall_status if reg else "",
            ]
        )

        if idx % 200 == 0 or idx == len(validated):
            print(f"  Audited {idx}/{len(validated)} RCTs (hard_papers={hard_papers})", flush=True)

    n_rcts = len(validated)
    non_prosp = timing_counts["retrospective"] + timing_counts["after_completion"]
    summary = {
        "total_rcts": n_rcts,
        "total_tables": total_tables,
        "unique_journals": len(journals),
        "unique_ncts": len(ncts_seen),
        "hard_error_papers": hard_papers,
        "hard_error_rate_pct": round(100.0 * hard_papers / max(1, n_rcts), 1),
        "hard_error_flags": hard_flags_total,
        "hard_rule_breakdown": dict(hard_rule_counts.most_common()),
        "carlisle_stouffer_count": carlisle_papers,
        "prospective": timing_counts["prospective"],
        "retrospective": timing_counts["retrospective"],
        "after_completion": timing_counts["after_completion"],
        "non_prospective": non_prosp,
        "non_prospective_pct": round(100.0 * non_prosp / max(1, n_rcts), 1),
        "after_completion_pct": round(100.0 * timing_counts["after_completion"] / max(1, n_rcts), 1),
        "results_on_time": results_counts["on_time"],
        "results_late": results_counts["late"],
        "completed_missing_results": results_counts["overdue"],
        "status_unknown": results_counts["unknown_status"],
        "protocol_vs_results_mismatch": proto_res_mismatch_count,
        "primary_outcome_missing_from_paper": po_missing_count,
    }

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    with CSV_OUT.open("w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(
            [
                "pmcid", "nct", "pub_year", "journal", "license", "table_count",
                "hard_error_count", "hard_checks", "reg_timing", "reg_delay_days",
                "results_status", "results_delay_days", "primary_outcome_missing", "overall_status",
            ]
        )
        w.writerows(csv_rows)

    LEDGER_JSON_OUT.parent.mkdir(parents=True, exist_ok=True)
    LEDGER_JSON_OUT.write_text(
        json.dumps({"summary": summary, "rows": rows_ledger}, ensure_ascii=False),
        encoding="utf-8",
    )

    md_lines = [
        f"# All-of-Medicine Open-Access RCT Integrity Ledger (`{n_rcts}` RCTs, `2025–2026`)",
        "",
        f"Automated deterministic audit of **`{n_rcts}` recent `CC-BY`/`CC0` open-access RCTs** (`{total_tables}` JATS XML tables, `{len(journals)}` journals, `{len(ncts_seen)}` unique ClinicalTrials.gov records) spanning all medical specialties (**zero AI**).",
        "",
        "> [!NOTE]",
        "> Automated table `HARD_ERROR` flags screen published JATS XML tables deterministically and require visual PDF/HTML inspection before confirming publication typos. Registry timing and results metrics come directly from official ClinicalTrials.gov API v2 timestamps and do not imply misconduct.",
        "",
        "## Headline Results",
        "",
        f"- **Validated RCTs Audited:** **`{n_rcts}`** (`{total_tables}` XML tables across `{len(journals)}` journals and `{len(ncts_seen)}` unique NCTs)",
        f"- **Automated `HARD_ERROR` Table Flags:** **`{hard_papers} / {n_rcts}` (`{summary['hard_error_rate_pct']}%`)** papers flagged (`{hard_flags_total}` total hard-error flags)",
        f"- **Non-Prospective ClinicalTrials.gov Registration:** **`{non_prosp} / {n_rcts}` (`{summary['non_prospective_pct']}%`)** (`{timing_counts['retrospective']}` retrospective past study start + **`{timing_counts['after_completion']}` (`{summary['after_completion_pct']}%`) submitted after primary completion**)",
        f"- **FDAAA 12-Month Results Posting:** `{results_counts['on_time']}` on-time (`<=395d`), **`{results_counts['late']}` posted late (`>395d`)**, **`{results_counts['overdue']}` `COMPLETED >12m` without posted results**, `{results_counts['unknown_status']}` `UNKNOWN` status",
        f"- **Outcome Integrity:** `{proto_res_mismatch_count}` protocol-vs-posted-results primary outcome mismatches; `{po_missing_count}` non-secondary papers missing their registered primary outcome in abstract (`<25%` full text)",
        f"- **Carlisle–Stouffer Baseline Clusters:** `{carlisle_papers}` trials (aggregate count only — can arise legitimately from stratified/minimized randomization and does not imply misconduct)",
        "",
        "## Top Deterministic `HARD_ERROR` Rules Flagged",
        "",
        "| Rule ID | Total Flags Across 1,000+ RCTs |",
        "| :--- | :---: |",
    ]
    for cid, cnt in hard_rule_counts.most_common():
        md_lines.append(f"| `{cid}` | `{cnt}` |")
    md_lines.extend(["", f"Full per-paper CSV ledger saved at [allmed_1000_summary.csv](allmed_1000_summary.csv)."])
    REPORT_OUT.write_text("\n".join(md_lines), encoding="utf-8")

    print(
        f"Done! {REPORT_OUT} | {CSV_OUT} | {LEDGER_JSON_OUT} ({LEDGER_JSON_OUT.stat().st_size} bytes)",
        flush=True,
    )
    print(json.dumps(summary, indent=2), flush=True)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--target", type=int, default=1050)
    parser.add_argument("--max-candidates", type=int, default=2500)
    args = parser.parse_args()

    candidates = collect_candidates(max_candidates=args.max_candidates)
    validated = harvest_validated_rcts(candidates, target=args.target)
    if len(validated) < 1000:
        raise RuntimeError(f"Only harvested {len(validated)} validated RCTs (< 1000).")
    unique_ncts = sorted({m["primary_nct"] for m in validated if m.get("primary_nct")})
    fetch_missing_trials(unique_ncts)
    run_allmed_audit(validated)


if __name__ == "__main__":
    main()
