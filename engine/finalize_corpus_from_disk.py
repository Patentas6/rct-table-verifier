"""Finalize corpus_manifest.json from already-downloaded XMLs and fetch ClinicalTrials.gov records."""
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

CT_CLI = r"C:\Users\Nikolas\.gemini\config\plugins\scientific-literature\skills\clinical_trials_database\scripts\clinical_trials_api.py"
CT_FIELDS = (
    "NCTId,BriefTitle,OfficialTitle,OverallStatus,Phase,StartDate,"
    "PrimaryCompletionDate,CompletionDate,LastUpdatePostDate,"
    "LeadSponsorName,EnrollmentCount,ArmGroup,PrimaryOutcome,SecondaryOutcome"
)


def run_with_tree_kill(cmd: list[str], timeout_sec: int = 15) -> int:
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


def main() -> None:
    meta_by_pmcid: dict[str, dict] = {}
    for p in (SANITY_DATA / "europepmc_search.json", CORPUS_DIR / "europepmc_search_p2.json"):
        if p.exists():
            for item in json.loads(p.read_text(encoding="utf-8")).get("results", []):
                if item.get("pmcid"):
                    meta_by_pmcid[item["pmcid"]] = item

    selected: list[dict] = []
    for xml_path in sorted(XML_DIR.glob("*.xml")):
        pmcid = xml_path.stem
        item = meta_by_pmcid.get(pmcid)
        if not item or str(item.get("isOpenAccess", "")).upper() != "Y" or not is_commercial_safe(item.get("license")):
            continue
        try:
            root, _, tables, abs_ncts, all_ncts = parse_xml_file(xml_path)
        except Exception:
            continue
        ok, _ = is_completed_rct_results(root)
        if not ok or not tables:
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

    print(f"Validated {len(selected)} completed CC-BY RCT results papers from disk.", flush=True)

    TRIALS_DIR.mkdir(parents=True, exist_ok=True)
    unique_ncts = sorted({p["primary_nct"] for p in selected if p["primary_nct"]})
    print(f"Fetching ClinicalTrials.gov records for {len(unique_ncts)} unique NCTs...", flush=True)
    ok_ct = 0
    for idx, nct in enumerate(unique_ncts, 1):
        out_path = TRIALS_DIR / f"{nct}.json"
        cached_trial = SANITY_DATA / "trials" / f"{nct}.json"
        if not out_path.exists():
            if cached_trial.exists():
                shutil.copyfile(cached_trial, out_path)
            else:
                run_with_tree_kill(["uv", "run", CT_CLI, "get-study", nct, "--fields", CT_FIELDS, "--output", str(out_path)], timeout_sec=15)
                if out_path.exists():
                    data = json.loads(out_path.read_text(encoding="utf-8"))
                    if "hasResults" not in data:
                        cnt_path = TRIALS_DIR / f"{nct}_cnt.json"
                        run_with_tree_kill(
                            ["uv", "run", CT_CLI, "count", "--advanced", f"AREA[NCTId]{nct}", "--has-results", "--output", str(cnt_path)],
                            timeout_sec=15,
                        )
                        if cnt_path.exists():
                            data["hasResults"] = int(json.loads(cnt_path.read_text(encoding="utf-8")).get("totalCount", 0)) > 0
                            out_path.write_text(json.dumps(data, indent=2), encoding="utf-8")
                            cnt_path.unlink(missing_ok=True)
        if out_path.exists():
            ok_ct += 1
        if idx % 10 == 0 or idx == len(unique_ncts):
            print(f"  ClinicalTrials.gov progress: {idx}/{len(unique_ncts)} (ok={ok_ct})", flush=True)

    MANIFEST_PATH.write_text(json.dumps(selected, indent=2), encoding="utf-8")
    print(f"Saved manifest -> {MANIFEST_PATH} ({len(selected)} papers, {ok_ct}/{len(unique_ncts)} trials)", flush=True)


if __name__ == "__main__":
    main()
