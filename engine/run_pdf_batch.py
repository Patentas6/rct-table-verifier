"""STAGED (run after gaming): Hybrid Docling CUDA + MinerU PDF crop verification for flagged corpus papers."""
from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

os.environ.setdefault("HF_HUB_DISABLE_SYMLINKS_WARNING", "1")

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
if str(ROOT / "app") not in sys.path:
    sys.path.insert(0, str(ROOT / "app"))

CORPUS_DIR = ROOT / "corpus"
DATASET_PATH = CORPUS_DIR / "alzheimers_rct_dataset.json"
PDF_DIR = CORPUS_DIR / "pdfs"
PDF_CROPS_DIR = CORPUS_DIR / "pdf_crops"
OA_CLI = r"C:\Users\Nikolas\.gemini\config\plugins\scientific-literature\skills\literature_search_openalex\scripts\openalex_cli.py"


def run_with_tree_kill(cmd: list[str], timeout_sec: int = 25) -> int:
    proc = subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        return proc.wait(timeout=timeout_sec)
    except subprocess.TimeoutExpired:
        subprocess.run(["taskkill", "/F", "/T", "/PID", str(proc.pid)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return -1


def main() -> None:
    from docling.datamodel.accelerator_options import AcceleratorDevice, AcceleratorOptions
    from docling.datamodel.base_models import InputFormat
    from docling.datamodel.pipeline_options import PdfPipelineOptions
    from docling.document_converter import DocumentConverter, PdfFormatOption
    from verifier import _crop_pdf_table

    PDF_DIR.mkdir(parents=True, exist_ok=True)
    PDF_CROPS_DIR.mkdir(parents=True, exist_ok=True)

    dataset = json.loads(DATASET_PATH.read_text(encoding="utf-8"))
    flagged = [p for p in dataset if any(f["severity"] == "HARD_ERROR" for f in p["findings"])]
    print(f"Flagged papers for PDF visual verification: {len(flagged)}")

    opts = PdfPipelineOptions(do_ocr=False, do_table_structure=True)
    opts.accelerator_options = AcceleratorOptions(num_threads=4, device=AcceleratorDevice.CUDA)
    converter = DocumentConverter(format_options={InputFormat.PDF: PdfFormatOption(pipeline_options=opts)})

    for p in flagged:
        pmcid = p["pmcid"]
        doi = p.get("doi")
        pdf_path = PDF_DIR / f"{pmcid}.pdf"
        if not pdf_path.exists() and doi:
            run_with_tree_kill(["uv", "run", OA_CLI, "download-pdf", f"https://doi.org/{doi}", str(pdf_path)], timeout_sec=25)
        if not pdf_path.exists() or pdf_path.stat().st_size < 50_000:
            print(f"  {pmcid}: PDF unavailable via OA fallback")
            continue

        doc = converter.convert(str(pdf_path)).document
        target_tbl_idxs = {f["table_idx"] for f in p["findings"] if f["severity"] == "HARD_ERROR" and f["table_idx"] >= 0}
        for idx in sorted(target_tbl_idxs):
            if idx < len(doc.tables) and getattr(doc.tables[idx], "prov", None):
                prov = doc.tables[idx].prov[0]
                out_png = PDF_CROPS_DIR / f"{pmcid}_table_{idx}.png"
                _crop_pdf_table(pdf_path, prov.page_no, prov.bbox, out_png)
                print(f"  {pmcid}: cropped table {idx} -> {out_png}")


if __name__ == "__main__":
    main()
