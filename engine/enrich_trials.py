"""Refresh cached ClinicalTrials.gov API v2 study JSONs with full registration dates and results outcomes."""
from __future__ import annotations

import json
import time
import urllib.error
import urllib.request
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
TRIAL_DIRS = [
    ROOT / "corpus" / "trials",
    ROOT / "corpus_parkinsons" / "trials",
    ROOT / "corpus_phase3" / "trials",
]
API_URL = "https://clinicaltrials.gov/api/v2/studies/{nct}"
HEADERS = {
    "User-Agent": "rct-table-verifier/0.4.0 (https://github.com/Patentas6/rct-table-verifier)",
    "Accept": "application/json",
}


def _needs_refresh(path: Path) -> bool:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return True
    sm = data.get("protocolSection", {}).get("statusModule", {})
    return "studyFirstSubmitDate" not in sm and "studyFirstPostDateStruct" not in sm


def _fetch_study(nct: str) -> tuple[str, dict[str, Any] | None, str]:
    url = API_URL.format(nct=nct)
    last_err = ""
    for attempt in range(3):
        try:
            req = urllib.request.Request(url, headers=HEADERS)
            with urllib.request.urlopen(req, timeout=20) as resp:
                raw = resp.read().decode("utf-8")
                return nct, json.loads(raw), "ok"
        except urllib.error.HTTPError as exc:
            last_err = f"HTTP {exc.code}"
            if exc.code == 404:
                return nct, None, last_err
            time.sleep(0.8 * (attempt + 1))
        except Exception as exc:  # noqa: BLE001
            last_err = str(exc)
            time.sleep(0.8 * (attempt + 1))
    return nct, None, last_err


def main() -> None:
    targets_by_nct: dict[str, list[Path]] = defaultdict(list)
    already_full = 0

    for tdir in TRIAL_DIRS:
        if not tdir.exists():
            continue
        for fpath in sorted(tdir.glob("NCT*.json")):
            if _needs_refresh(fpath):
                targets_by_nct[fpath.stem].append(fpath)
            else:
                already_full += 1

    unique_ncts = sorted(targets_by_nct)
    print(f"Found {len(unique_ncts)} unique NCTs needing full API v2 refresh ({already_full} files already full).", flush=True)

    fetched_ok = 0
    failed: list[tuple[str, str]] = []
    if unique_ncts:
        with ThreadPoolExecutor(max_workers=4) as pool:
            futs = {pool.submit(_fetch_study, nct): nct for nct in unique_ncts}
            done = 0
            for fut in as_completed(futs):
                done += 1
                nct, payload, status = fut.result()
                if payload is not None:
                    text = json.dumps(payload, ensure_ascii=False)
                    for dest in targets_by_nct[nct]:
                        dest.write_text(text, encoding="utf-8")
                    fetched_ok += 1
                else:
                    failed.append((nct, status))
                if done % 40 == 0 or done == len(unique_ncts):
                    print(f"  Progress: {done}/{len(unique_ncts)} (ok={fetched_ok}, failed={len(failed)})", flush=True)

    # Summarize coverage across all cached files
    total_files = 0
    with_first_sub = 0
    with_res_sub = 0
    with_res_om = 0
    for tdir in TRIAL_DIRS:
        if not tdir.exists():
            continue
        for fpath in sorted(tdir.glob("NCT*.json")):
            total_files += 1
            data = json.loads(fpath.read_text(encoding="utf-8"))
            sm = data.get("protocolSection", {}).get("statusModule", {})
            rm = data.get("resultsSection", {}).get("outcomeMeasuresModule", {})
            if sm.get("studyFirstSubmitDate"):
                with_first_sub += 1
            if sm.get("resultsFirstSubmitDate"):
                with_res_sub += 1
            if rm.get("outcomeMeasures"):
                with_res_om += 1

    print(
        f"Summary: total_files={total_files}, studyFirstSubmitDate={with_first_sub}, "
        f"resultsFirstSubmitDate={with_res_sub}, resultsOutcomeMeasures={with_res_om}, failed={failed}",
        flush=True,
    )


if __name__ == "__main__":
    main()
