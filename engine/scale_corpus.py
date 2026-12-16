"""Bounded, resumable CC-BY/CC0 Alzheimer's RCT corpus expander (2015-2026) with persistent failed-XML cache."""
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import json
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from engine.xml_parser import is_completed_rct_results, parse_xml_file  # noqa: E402

CORPUS_DIR = ROOT / "corpus"
XML_DIR = CORPUS_DIR / "xml"
TRIALS_DIR = CORPUS_DIR / "trials"
MANIFEST_PATH = CORPUS_DIR / "corpus_manifest.json"
FAILED_PATH = CORPUS_DIR / "failed_xmls.json"
SANITY_DATA = ROOT / "sanity_test" / "data"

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
OPEN_XML_PREFIXES = ("10.1186/", "10.1002/", "10.2196/", "10.1038/", "10.1001/", "10.3389/", "10.1093/", "10.1371/", "10.3390/")
NCT_RE = re.compile(r"\bNCT\d{8}\b", re.IGNORECASE)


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


def load_all_search_candidates(
    corpus_dir: Path = CORPUS_DIR,
    title_keywords: tuple[str, ...] = ("alzheimer", "dementia"),
) -> list[dict]:
    if corpus_dir.resolve() == CORPUS_DIR.resolve():
        search_files = [
            SANITY_DATA / "europepmc_search.json",
            CORPUS_DIR / "europepmc_search_p2.json",
            CORPUS_DIR / "europepmc_search_2015_2019.json",
            CORPUS_DIR / "europepmc_search_2015_2019_p2.json",
        ]
    else:
        search_files = sorted(corpus_dir.glob("europepmc_search*.json"))
    seen: set[str] = set()
    candidates: list[dict] = []
    for sf in search_files:
        if not sf.exists():
            continue
        for item in json.loads(sf.read_text(encoding="utf-8")).get("results", []):
            pmcid = item.get("pmcid")
            if not pmcid or pmcid in seen:
                continue
            seen.add(pmcid)
            if str(item.get("isOpenAccess", "")).upper() != "Y":
                continue
            if not is_commercial_safe(item.get("license")):
                continue
            tl = (item.get("title") or "").lower()
            if any(t in tl for t in EXCLUDE_META_TERMS):
                continue
            if title_keywords and not any(k in tl for k in title_keywords):
                continue
            candidates.append(item)
    return candidates


def _fetch_xml(pmcid: str, xml_path: Path, timeout_sec: int = 25) -> int:
    rc = run_with_tree_kill(
        ["uv", "run", EPMC_CLI, "get_fulltext", pmcid, "--format", "xml", "--output", str(xml_path)],
        timeout_sec=timeout_sec,
    )
    if rc != 0 or not xml_path.exists() or xml_path.stat().st_size < 2000:
        if xml_path.exists():
            xml_path.unlink()
    return rc


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--target", type=int, default=200)
    parser.add_argument("--max-minutes", type=float, default=8.0)
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--corpus-dir", type=str, default="corpus")
    parser.add_argument("--title-keywords", type=str, default="alzheimer,dementia")
    args = parser.parse_args()

    corpus_arg = Path(args.corpus_dir)
    corpus_dir = corpus_arg if corpus_arg.is_absolute() else (ROOT / corpus_arg).resolve()
    xml_dir = corpus_dir / "xml"
    trials_dir = corpus_dir / "trials"
    manifest_path = corpus_dir / "corpus_manifest.json"
    failed_path = corpus_dir / "failed_xmls.json"
    if args.title_keywords.strip().lower() in ("", "*", "all"):
        title_keywords: tuple[str, ...] = ()
    else:
        title_keywords = tuple(k.strip().lower() for k in args.title_keywords.split(",") if k.strip())

    xml_dir.mkdir(parents=True, exist_ok=True)
    trials_dir.mkdir(parents=True, exist_ok=True)

    candidates = load_all_search_candidates(corpus_dir=corpus_dir, title_keywords=title_keywords)
    failed: dict[str, str] = json.loads(failed_path.read_text(encoding="utf-8")) if failed_path.exists() else {}

    def prio(item: dict) -> tuple[int, int, int]:
        pmcid = item["pmcid"]
        doi = item.get("doi") or ""
        cached = 0 if ((xml_dir / f"{pmcid}.xml").exists() or (SANITY_DATA / "xml" / f"{pmcid}.xml").exists()) else 1
        has_nct = 0 if NCT_RE.search((item.get("abstractText") or "") + " " + (item.get("title") or "")) else 1
        pub_rank = 0 if any(doi.startswith(p) for p in OPEN_XML_PREFIXES) else (2 if doi.startswith("10.1016/") else 1)
        return (cached, has_nct, pub_rank)

    candidates.sort(key=prio)
    unprocessed_cnt = sum(1 for c in candidates if c["pmcid"] not in failed and not (xml_dir / f"{c['pmcid']}.xml").exists())
    print(f"Total 2015-2026 CC-BY candidates: {len(candidates)} | previously failed/skipped: {len(failed)} | remaining to try: {unprocessed_cnt}", flush=True)

    selected: list[dict] = []
    t_start = time.monotonic()
    max_sec = args.max_minutes * 60.0
    stopped_by_timer = False
    to_download: list[dict] = []

    def _validate_and_add(item: dict, xml_path: Path) -> None:
        pmcid = item["pmcid"]
        try:
            root, _, tables, abs_ncts, all_ncts = parse_xml_file(xml_path)
        except Exception:
            failed[pmcid] = "xml_parse_error"
            return

        ok, reason = is_completed_rct_results(root)
        if not ok or not tables:
            failed[pmcid] = reason
            return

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
        if len(selected) % 10 == 0 or len(selected) > 89:
            print(f"  [{len(selected)}/{args.target}] {pmcid} ({pub_year}) | {primary_nct} | tables={len(tables)} | elapsed={time.monotonic()-t_start:.0f}s", flush=True)

    # Phase A: Validate already-cached XML files locally
    for item in candidates:
        if len(selected) >= args.target:
            break
        pmcid = item["pmcid"]
        if pmcid in failed:
            continue
        xml_path = xml_dir / f"{pmcid}.xml"
        cached_xml = SANITY_DATA / "xml" / f"{pmcid}.xml"
        if xml_path.exists() and xml_path.stat().st_size >= 2000:
            _validate_and_add(item, xml_path)
        elif cached_xml.exists() and cached_xml.stat().st_size >= 2000:
            shutil.copyfile(cached_xml, xml_path)
            _validate_and_add(item, xml_path)
        else:
            to_download.append(item)

    # Phase B: Polite concurrent download of uncached XMLs in bounded batches
    workers = max(1, int(args.workers))
    batch_size = max(workers, workers * 2)
    with ThreadPoolExecutor(max_workers=workers) as pool:
        for i in range(0, len(to_download), batch_size):
            if len(selected) >= args.target:
                break
            if (time.monotonic() - t_start) >= max_sec:
                stopped_by_timer = True
                print(f"Reached --max-minutes {args.max_minutes} cap; stopping XML downloads cleanly.", flush=True)
                break
            batch = to_download[i : i + batch_size]
            futs = {
                pool.submit(_fetch_xml, it["pmcid"], xml_dir / f"{it['pmcid']}.xml", 25): it
                for it in batch
            }
            for fut in as_completed(futs):
                it = futs[fut]
                pmcid = it["pmcid"]
                xml_path = xml_dir / f"{pmcid}.xml"
                try:
                    rc = fut.result()
                except Exception:
                    rc = -1
                if rc != 0 or not xml_path.exists() or xml_path.stat().st_size < 2000:
                    failed[pmcid] = f"xml_unavailable_rc_{rc}"
                elif len(selected) < args.target:
                    _validate_and_add(it, xml_path)

    failed_path.write_text(json.dumps(failed, indent=2), encoding="utf-8")

    # Fetch ClinicalTrials.gov records for any new NCT IDs
    unique_ncts = sorted({p["primary_nct"] for p in selected if p["primary_nct"]})
    new_ncts = [n for n in unique_ncts if not (trials_dir / f"{n}.json").exists()]
    print(f"Fetching {len(new_ncts)} new ClinicalTrials.gov records (total unique NCTs={len(unique_ncts)})...", flush=True)
    for ni, nct in enumerate(new_ncts, 1):
        out_path = trials_dir / f"{nct}.json"
        cached_trial = SANITY_DATA / "trials" / f"{nct}.json"
        if cached_trial.exists():
            shutil.copyfile(cached_trial, out_path)
        else:
            run_with_tree_kill(["uv", "run", CT_CLI, "get-study", nct, "--fields", CT_FIELDS, "--output", str(out_path)], timeout_sec=20)
            if out_path.exists():
                data = json.loads(out_path.read_text(encoding="utf-8"))
                if "hasResults" not in data:
                    cnt_path = trials_dir / f"{nct}_cnt.json"
                    run_with_tree_kill(
                        ["uv", "run", CT_CLI, "count", "--advanced", f"AREA[NCTId]{nct}", "--has-results", "--output", str(cnt_path)],
                        timeout_sec=15,
                    )
                    if cnt_path.exists():
                        data["hasResults"] = int(json.loads(cnt_path.read_text(encoding="utf-8")).get("totalCount", 0)) > 0
                        out_path.write_text(json.dumps(data, indent=2), encoding="utf-8")
                        cnt_path.unlink(missing_ok=True)
        if ni % 10 == 0 or ni == len(new_ncts):
            print(f"  ClinicalTrials.gov new fetches: {ni}/{len(new_ncts)}", flush=True)

    manifest_path.write_text(json.dumps(selected, indent=2), encoding="utf-8")
    remaining = sum(1 for c in candidates if c["pmcid"] not in failed and not (xml_dir / f"{c['pmcid']}.xml").exists())
    print(f"Wave complete: {len(selected)} validated papers saved -> {manifest_path} (stopped_by_timer={stopped_by_timer}, remaining_candidates={remaining})", flush=True)


if __name__ == "__main__":
    main()
