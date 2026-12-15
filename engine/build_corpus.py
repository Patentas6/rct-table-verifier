"""Build commercial-safe (CC-BY/CC0) 60-80 paper completed Alzheimer's/dementia RCT corpus (JATS XML + ClinicalTrials.gov)."""
from __future__ import annotations

import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from engine.xml_parser import is_completed_rct_results, parse_xml_file  # noqa: E402

CORPUS_DIR = ROOT / "corpus"
XML_DIR = CORPUS_DIR / "xml"
TRIALS_DIR = CORPUS_DIR / "trials"
MANIFEST_PATH = CORPUS_DIR / "corpus_manifest.json"

SANITY_DATA = ROOT / "sanity_test" / "data"
EPMC_SEARCH_P1 = SANITY_DATA / "europepmc_search.json"
EPMC_SEARCH_P2 = CORPUS_DIR / "europepmc_search_p2.json"

EPMC_CLI = r"C:\Users\Nikolas\.gemini\config\plugins\scientific-literature\skills\literature_search_europepmc\scripts\europepmc_api.py"
CT_CLI = r"C:\Users\Nikolas\.gemini\config\plugins\scientific-literature\skills\clinical_trials_database\scripts\clinical_trials_api.py"

CT_FIELDS = (
    "NCTId,BriefTitle,OfficialTitle,OverallStatus,Phase,StartDate,"
    "PrimaryCompletionDate,CompletionDate,LastUpdatePostDate,"
    "LeadSponsorName,EnrollmentCount,ArmGroup,PrimaryOutcome,SecondaryOutcome"
)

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
    "methods for",
    "overview",
    "pipeline",
    "representation in",
    "review",
)

TARGET_COUNT = 60
FRIENDLY_XML_PREFIXES = ("10.1186/", "10.3389/", "10.1371/", "10.1038/", "10.1001/", "10.3390/", "10.1002/", "10.1093/", "10.2196/")
NCT_RE_STR = r"\bNCT\d{8}\b"


def run_with_tree_kill(cmd: list[str], timeout_sec: int = 25) -> int:
    proc = subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        return proc.wait(timeout=timeout_sec)
    except subprocess.TimeoutExpired:
        subprocess.run(["taskkill", "/F", "/T", "/PID", str(proc.pid)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        try:
            proc.wait(timeout=3)
        except subprocess.TimeoutExpired:
            pass
        return -1


def is_commercial_safe(lic: str | None) -> bool:
    if not lic:
        return False
    norm = lic.strip().lower()
    if "nc" in norm:
        return False
    return ("cc by" in norm) or ("cc-by" in norm) or ("cc0" in norm)


def fetch_page2_if_needed() -> list[dict]:
    p1 = json.loads(EPMC_SEARCH_P1.read_text(encoding="utf-8"))
    results = list(p1.get("results", []))
    cursor = p1.get("nextCursorMark")
    if cursor and not EPMC_SEARCH_P2.exists():
        print(f"Fetching Europe PMC page 2 with cursor {cursor}...", flush=True)
        q = '(TITLE:"Alzheimer\'s" OR TITLE:"Alzheimer" OR TITLE:"dementia") AND (TITLE:"randomized" OR TITLE:"randomised" OR TITLE:"trial") AND ("NCT0" OR "ClinicalTrials.gov") AND HAS_FT:y AND (PUB_YEAR:[2020 TO 2026])'
        run_with_tree_kill(
            ["uv", "run", EPMC_CLI, "search", q, "--max_results", "250", "--result_type", "core", "--cursor", cursor, "--output", str(EPMC_SEARCH_P2)],
            timeout_sec=45,
        )
    if EPMC_SEARCH_P2.exists():
        p2 = json.loads(EPMC_SEARCH_P2.read_text(encoding="utf-8"))
        results.extend(p2.get("results", []))
    return results


def main() -> None:
    CORPUS_DIR.mkdir(parents=True, exist_ok=True)
    XML_DIR.mkdir(parents=True, exist_ok=True)
    TRIALS_DIR.mkdir(parents=True, exist_ok=True)

    raw_hits = fetch_page2_if_needed()
    print(f"Total Europe PMC hits loaded: {len(raw_hits)}", flush=True)

    seen_pmcids: set[str] = set()
    candidates: list[dict] = []
    for item in raw_hits:
        pmcid = item.get("pmcid")
        if not pmcid or pmcid in seen_pmcids:
            continue
        seen_pmcids.add(pmcid)
        if str(item.get("isOpenAccess", "")).upper() != "Y":
            continue
        if not is_commercial_safe(item.get("license")):
            continue
        title = item.get("title", "")
        tl = title.lower()
        if any(t in tl for t in EXCLUDE_META_TERMS):
            continue
        if "alzheimer" not in tl and "dementia" not in tl:
            continue
        candidates.append(item)

    print(f"Commercial-safe metadata candidates: {len(candidates)}", flush=True)

    import re
    nct_re = re.compile(NCT_RE_STR, re.IGNORECASE)

    def cand_priority(item: dict) -> tuple[int, int, int]:
        pmcid = item["pmcid"]
        doi = item.get("doi") or ""
        cached = 0 if ((XML_DIR / f"{pmcid}.xml").exists() or (SANITY_DATA / "xml" / f"{pmcid}.xml").exists()) else 1
        has_abs_nct = 0 if nct_re.search((item.get("abstractText") or "") + " " + (item.get("title") or "")) else 1
        if any(doi.startswith(p) for p in FRIENDLY_XML_PREFIXES):
            pub_rank = 0
        elif doi.startswith("10.1016/"):
            pub_rank = 2  # Elsevier often 403/404s on EPMC fullTextXML
        else:
            pub_rank = 1
        return (cached, has_abs_nct, pub_rank)

    candidates.sort(key=cand_priority)

    selected: list[dict] = []
    skip_reasons: dict[str, int] = {}

    for idx, item in enumerate(candidates, 1):
        if len(selected) >= TARGET_COUNT:
            break
        pmcid = item["pmcid"]
        xml_path = XML_DIR / f"{pmcid}.xml"
        cached_xml = SANITY_DATA / "xml" / f"{pmcid}.xml"

        if not xml_path.exists() or xml_path.stat().st_size < 2000:
            if cached_xml.exists() and cached_xml.stat().st_size >= 2000:
                shutil.copyfile(cached_xml, xml_path)
            else:
                rc = run_with_tree_kill(
                    ["uv", "run", EPMC_CLI, "get_fulltext", pmcid, "--format", "xml", "--output", str(xml_path)],
                    timeout_sec=25,
                )
                if rc != 0 or not xml_path.exists() or xml_path.stat().st_size < 2000:
                    if xml_path.exists():
                        xml_path.unlink()
                    skip_reasons["xml_unavailable"] = skip_reasons.get("xml_unavailable", 0) + 1
                    print(f"  [skip {idx}] {pmcid} -> xml_unavailable (rc={rc})", flush=True)
                    continue

        try:
            root, _, tables, abs_ncts, all_ncts = parse_xml_file(xml_path)
        except Exception:
            skip_reasons["xml_parse_error"] = skip_reasons.get("xml_parse_error", 0) + 1
            continue

        ok, reason = is_completed_rct_results(root)
        if not ok or not tables:
            key = reason.split(":")[0]
            skip_reasons[key] = skip_reasons.get(key, 0) + 1
            print(f"  [skip {idx}] {pmcid} -> {reason}", flush=True)
            continue

        primary_nct = (abs_ncts or all_ncts)[0]
        journal = item.get("journalInfo", {}).get("journal", {}).get("title", "Unknown Journal")
        pub_year = str(item.get("pubYear") or item.get("journalInfo", {}).get("yearOfPublication") or "")

        selected.append(
            {
                "pmcid": pmcid,
                "pmid": item.get("pmid"),
                "doi": item.get("doi"),
                "title": item.get("title", ""),
                "journal": journal,
                "pub_year": pub_year,
                "license": item.get("license"),
                "url": f"https://europepmc.org/article/PMC/{pmcid}",
                "primary_nct": primary_nct,
                "all_ncts": all_ncts,
                "xml_table_count": len(tables),
            }
        )
        print(f"  [{len(selected)}/{TARGET_COUNT}] {pmcid} ({pub_year}) | {primary_nct} | tables={len(tables)} | checked {idx}/{len(candidates)}", flush=True)

    print(f"Selected {len(selected)} completed CC-BY RCT results papers. Skipped: {skip_reasons}", flush=True)

    # Fetch ClinicalTrials.gov records for all unique primary NCTs
    unique_ncts = sorted({p["primary_nct"] for p in selected if p["primary_nct"]})
    print(f"Fetching ClinicalTrials.gov records for {len(unique_ncts)} unique NCT IDs...", flush=True)
    for ni, nct in enumerate(unique_ncts, 1):
        out_path = TRIALS_DIR / f"{nct}.json"
        cached_trial = SANITY_DATA / "trials" / f"{nct}.json"
        if not out_path.exists():
            if cached_trial.exists():
                shutil.copyfile(cached_trial, out_path)
            else:
                run_with_tree_kill(["uv", "run", CT_CLI, "get-study", nct, "--fields", CT_FIELDS, "--output", str(out_path)], timeout_sec=20)
                if out_path.exists():
                    data = json.loads(out_path.read_text(encoding="utf-8"))
                    if "hasResults" not in data:
                        cnt_path = TRIALS_DIR / f"{nct}_cnt.json"
                        run_with_tree_kill(
                            ["uv", "run", CT_CLI, "count", "--advanced", f"AREA[NCTId]{nct}", "--has-results", "--output", str(cnt_path)],
                            timeout_sec=20,
                        )
                        if cnt_path.exists():
                            data["hasResults"] = int(json.loads(cnt_path.read_text(encoding="utf-8")).get("totalCount", 0)) > 0
                            out_path.write_text(json.dumps(data, indent=2), encoding="utf-8")
                            cnt_path.unlink(missing_ok=True)
        if ni % 15 == 0:
            print(f"  ClinicalTrials.gov fetched {ni}/{len(unique_ncts)}", flush=True)

    MANIFEST_PATH.write_text(json.dumps(selected, indent=2), encoding="utf-8")
    print(f"Saved manifest -> {MANIFEST_PATH} ({len(selected)} papers, {len(unique_ncts)} unique trials)", flush=True)


if __name__ == "__main__":
    main()
