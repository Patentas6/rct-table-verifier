"""Download OA PDFs (via OpenAlex fallback) and render flagged table pages via pypdfium2 (CPU-only)."""
from __future__ import annotations

import argparse
import json
import subprocess
from collections import defaultdict
from pathlib import Path

import pypdfium2 as pdfium

ROOT = Path(__file__).resolve().parent.parent
CORPUS_DIR = ROOT / "corpus"
DATASET_PATH = CORPUS_DIR / "alzheimers_rct_dataset.json"
MANIFEST_PATH = CORPUS_DIR / "corpus_manifest.json"
PDF_DIR = CORPUS_DIR / "pdfs"
VERIF_DIR = CORPUS_DIR / "pdf_verification"

OA_CLI = r"C:\Users\Nikolas\.gemini\config\plugins\scientific-literature\skills\literature_search_openalex\scripts\openalex_cli.py"


def run_with_tree_kill(cmd: list[str], timeout_sec: int = 25) -> int:
    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    try:
        out, _ = proc.communicate(timeout=timeout_sec)
        if proc.returncode != 0:
            for line in (out or "").splitlines()[-4:]:
                print("   ", line, flush=True)
        return proc.returncode
    except subprocess.TimeoutExpired:
        subprocess.run(["taskkill", "/F", "/T", "/PID", str(proc.pid)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        proc.communicate()
        return -1


def is_valid_pdf(path: Path) -> bool:
    return path.exists() and path.stat().st_size > 50_000 and path.open("rb").read(5) == b"%PDF-"


def find_table_page(pdf_path: Path, keywords: list[str]) -> int:
    pdf = pdfium.PdfDocument(str(pdf_path))
    try:
        best_page = 0
        best_score = -1
        for i in range(len(pdf)):
            txt = pdf[i].get_textpage().get_text_range().lower()
            score = sum(2 if kw.lower() in txt else 0 for kw in keywords[:-1])
            if keywords and keywords[-1].lower() in txt:
                score += 1
            if score > best_score:
                best_score = score
                best_page = i
        return best_page
    finally:
        pdf.close()


def render_page_png(pdf_path: Path, page_idx: int, out_png: Path, scale: float = 2.0) -> None:
    pdf = pdfium.PdfDocument(str(pdf_path))
    try:
        img = pdf[page_idx].render(scale=scale).to_pil()
        out_png.parent.mkdir(parents=True, exist_ok=True)
        img.save(out_png)
    finally:
        pdf.close()


def _collect_flagged_targets(
    dataset_path: Path = DATASET_PATH,
    only_pmcids: set[str] | None = None,
) -> dict[tuple[str, int], list[str]]:
    """Collect (pmcid, table_idx) -> search keywords for all HARD_ERRORs in the audited dataset."""
    dataset = json.loads(dataset_path.read_text(encoding="utf-8"))
    targets: dict[tuple[str, int], list[str]] = defaultdict(list)
    for paper in dataset:
        pmcid = paper["pmcid"]
        if only_pmcids is not None and pmcid not in only_pmcids:
            continue
        tables = paper.get("tables", [])
        for f in paper.get("findings", []):
            if f.get("severity") != "HARD_ERROR":
                continue
            t_idx = int(f.get("table_idx", -1))
            key = (pmcid, t_idx)
            rl = (f.get("row_label") or "").split("(")[0].strip()
            if rl and rl not in targets[key] and len(rl) >= 3:
                targets[key].append(rl)
            if len(targets[key]) < 2:
                cv = (f.get("cell_value") or "").split("|")[0].strip()
                if cv and cv not in targets[key]:
                    targets[key].append(cv)
        for key in list(targets):
            if key[0] == pmcid:
                t_idx = key[1]
                lbl = tables[t_idx].get("label", f"Table {t_idx + 1}") if 0 <= t_idx < len(tables) else ""
                if lbl:
                    targets[key].append(lbl)
    return dict(targets)


def main() -> None:
    parser = argparse.ArgumentParser(description="Download OA PDFs and render HARD_ERROR table pages.")
    parser.add_argument("--corpus-dir", type=str, default="corpus")
    parser.add_argument("--prefix", type=str, default="alzheimers")
    parser.add_argument("--pmcids", type=str, default="")
    args = parser.parse_args()

    c_arg = Path(args.corpus_dir)
    corpus_dir = c_arg if c_arg.is_absolute() else (ROOT / c_arg).resolve()
    dataset_path = corpus_dir / f"{args.prefix}_rct_dataset.json"
    manifest_path = corpus_dir / "corpus_manifest.json"
    pdf_dir = corpus_dir / "pdfs"
    verif_dir = corpus_dir / "pdf_verification"
    only_pmcids = {p.strip() for p in args.pmcids.split(",") if p.strip()} or None

    pdf_dir.mkdir(parents=True, exist_ok=True)
    verif_dir.mkdir(parents=True, exist_ok=True)
    manifest = {p["pmcid"]: p for p in json.loads(manifest_path.read_text(encoding="utf-8"))}
    targets = _collect_flagged_targets(dataset_path=dataset_path, only_pmcids=only_pmcids)
    print(f"Found {len(targets)} flagged (pmcid, table_idx) targets with HARD_ERROR.", flush=True)

    results = []
    for (pmcid, t_idx), kws in targets.items():
        meta = manifest.get(pmcid, {})
        doi = meta.get("doi") or ""
        t_tag = f"table{t_idx + 1}" if t_idx >= 0 else "inline"
        out_png = verif_dir / f"{pmcid}_{t_tag}.png"
        if out_png.exists() and out_png.stat().st_size > 10_000:
            print(f"  [CACHED] {pmcid} ({t_tag}) -> {out_png}", flush=True)
            results.append({"pmcid": pmcid, "table_idx": t_idx, "doi": doi, "status": "cached", "png": str(out_png)})
            continue

        pdf_path = pdf_dir / f"{pmcid}.pdf"
        if not is_valid_pdf(pdf_path) and doi:
            print(f"Downloading PDF for {pmcid} (https://doi.org/{doi})...", flush=True)
            run_with_tree_kill(["uv", "run", OA_CLI, "download-pdf", f"https://doi.org/{doi}", str(pdf_path)], timeout_sec=25)
        if not is_valid_pdf(pdf_path):
            if pdf_path.exists():
                pdf_path.unlink()
            print(f"  [GATED] {pmcid} ({t_tag}): PDF unavailable via OA fallback -> check https://doi.org/{doi}", flush=True)
            results.append({"pmcid": pmcid, "table_idx": t_idx, "doi": doi, "status": "gated", "png": None})
            continue

        page_idx = find_table_page(pdf_path, kws)
        render_page_png(pdf_path, page_idx, out_png, scale=2.0)
        print(f"  [RENDERED] {pmcid} ({t_tag}): page {page_idx + 1} -> {out_png}", flush=True)
        results.append({"pmcid": pmcid, "table_idx": t_idx, "doi": doi, "page": page_idx + 1, "status": "rendered", "png": str(out_png)})

    (verif_dir / "verification_manifest.json").write_text(json.dumps(results, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
