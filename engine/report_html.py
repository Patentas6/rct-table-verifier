"""Self-contained, 100% offline HTML quality-control report for manuscript pre-submission review."""
from __future__ import annotations

from collections import Counter, defaultdict
from datetime import datetime, timezone
import html

from engine.models import PaperAudit


def render_html_report(audit: PaperAudit, source_name: str = "") -> str:
    """Render a standalone offline HTML report highlighting flagged cells and deterministic check details."""
    counts = Counter(f.severity for f in audit.findings)
    cell_severity: dict[tuple[int, int, int], str] = {}
    sev_rank = {"HARD_ERROR": 3, "OCR_WARNING": 2, "SOFT_CHECK": 1}

    for f in audit.findings:
        rank = sev_rank.get(f.severity, 0)
        if rank == 0 or f.table_idx < 0:
            continue
        coords = []
        if f.row_idx >= 0 and f.col_idx >= 0:
            coords.append((f.table_idx, f.row_idx, f.col_idx))
        if f.also_row_idx >= 0 and f.col_idx >= 0:
            coords.append((f.table_idx, f.also_row_idx, f.col_idx))
        if f.row_idx >= 0 and f.also_col_idx >= 0:
            coords.append((f.table_idx, f.row_idx, f.also_col_idx))
        for key in coords:
            prev = cell_severity.get(key, "")
            if rank > sev_rank.get(prev, 0):
                cell_severity[key] = f.severity

    doc_title = html.escape(audit.title or source_name or audit.pmcid)
    src_badge = html.escape(source_name or audit.pmcid)
    ts = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")

    finding_rows_html: list[str] = []
    ordered = sorted(audit.findings, key=lambda x: (-sev_rank.get(x.severity, 0), x.table_idx, x.row_idx))
    for f in ordered:
        loc = f"Table {f.table_idx + 1}" if f.table_idx >= 0 else "Full Text / Registry"
        sev_cls = html.escape(f.severity.lower())
        finding_rows_html.append(
            "<tr>"
            f"<td><span class='badge badge-{sev_cls}'>{html.escape(f.severity)}</span></td>"
            f"<td><code>{html.escape(f.check_id)}</code></td>"
            f"<td>{html.escape(loc)}</td>"
            f"<td>{html.escape(f.row_label)}</td>"
            f"<td>{html.escape(f.col_label)}</td>"
            f"<td><code>{html.escape(f.cell_value)}</code></td>"
            f"<td>{html.escape(f.detail)}</td>"
            "</tr>"
        )
    if not finding_rows_html:
        finding_rows_html.append("<tr><td colspan='7' class='empty'>No discrepancies detected.</td></tr>")

    table_sections: list[str] = []
    for tbl in audit.tables:
        th_html = "".join(f"<th>{html.escape(h)}</th>" for h in tbl.headers)
        tr_html: list[str] = []
        for ri, row in enumerate(tbl.rows):
            tds: list[str] = []
            for ci, cell in enumerate(row):
                sev = cell_severity.get((tbl.table_idx, ri, ci), "")
                cls = f" class='cell-{sev.lower()}'" if sev else ""
                tds.append(f"<td{cls}>{html.escape(cell)}</td>")
            tr_html.append(f"<tr>{''.join(tds)}</tr>")
        cap = html.escape(f"{tbl.label}: {tbl.caption}" if tbl.caption else tbl.label)
        foot = f"<p class='footnotes'>{html.escape(tbl.footnotes)}</p>" if tbl.footnotes else ""
        table_sections.append(
            "<details open class='tbl-card'>"
            f"<summary>{cap} <span class='muted'>({html.escape(tbl.source)}, {len(tbl.rows)} rows)</span></summary>"
            f"<div class='tbl-wrap'><table><thead><tr>{th_html}</tr></thead><tbody>{''.join(tr_html)}</tbody></table></div>"
            f"{foot}</details>"
        )

    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Pre-Submission QC Report — {doc_title}</title>
<style>
  body {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; margin: 28px auto; max-width: 1180px; padding: 0 18px; color: #1f2937; background: #f9fafb; }}
  h1 {{ font-size: 1.45rem; margin-bottom: 4px; }}
  .privacy {{ display: inline-block; background: #ecfdf5; color: #065f46; border: 1px solid #a7f3d0; padding: 4px 10px; border-radius: 999px; font-size: 0.82rem; font-weight: 600; margin-bottom: 14px; }}
  .meta {{ color: #4b5563; font-size: 0.9rem; margin-bottom: 18px; }}
  .kpis {{ display: flex; gap: 12px; flex-wrap: wrap; margin-bottom: 22px; }}
  .kpi {{ background: #fff; border: 1px solid #e5e7eb; border-radius: 8px; padding: 12px 18px; min-width: 145px; }}
  .kpi .num {{ font-size: 1.55rem; font-weight: 700; }}
  .kpi .lbl {{ font-size: 0.78rem; color: #6b7280; text-transform: uppercase; letter-spacing: 0.04em; }}
  .badge {{ padding: 2px 8px; border-radius: 4px; font-size: 0.75rem; font-weight: 700; white-space: nowrap; }}
  .badge-hard_error {{ background: #fee2e2; color: #991b1b; }}
  .badge-soft_check {{ background: #fef3c7; color: #92400e; }}
  .badge-ocr_warning {{ background: #e0e7ff; color: #3730a3; }}
  .badge-registry_flag {{ background: #f3e8ff; color: #6b21a8; }}
  .tbl-card {{ background: #fff; border: 1px solid #e5e7eb; border-radius: 8px; padding: 14px; margin-bottom: 18px; }}
  summary {{ font-weight: 600; cursor: pointer; margin-bottom: 10px; }}
  .muted {{ color: #6b7280; font-weight: 400; font-size: 0.88rem; }}
  .tbl-wrap {{ overflow-x: auto; }}
  table {{ width: 100%; border-collapse: collapse; font-size: 0.86rem; background: #fff; }}
  th, td {{ border: 1px solid #e5e7eb; padding: 6px 8px; text-align: left; vertical-align: top; }}
  th {{ background: #f3f4f6; font-weight: 600; }}
  .cell-hard_error {{ background: #fecaca; color: #7f1d1d; font-weight: 700; outline: 2px solid #dc2626; }}
  .cell-soft_check {{ background: #fde68a; color: #78350f; font-weight: 600; }}
  .cell-ocr_warning {{ background: #c7d2fe; color: #312e81; }}
  .footnotes {{ font-size: 0.82rem; color: #4b5563; margin-top: 8px; }}
  .empty {{ text-align: center; color: #065f46; font-weight: 600; padding: 14px; }}
  code {{ background: #f3f4f6; padding: 1px 4px; border-radius: 3px; font-size: 0.82rem; }}
</style>
</head>
<body>
  <div class="privacy">100% Local Deterministic Check — Zero Cloud Uploads, Zero LLMs</div>
  <h1>Pre-Submission QC Report: {doc_title}</h1>
  <div class="meta">Source: <strong>{src_badge}</strong> &middot; Tables: <strong>{audit.table_count}</strong> &middot; NCT: <strong>{html.escape(audit.primary_nct or "None detected")}</strong> &middot; Generated: {ts}</div>

  <div class="kpis">
    <div class="kpi"><div class="num" style="color:#991b1b;">{counts.get("HARD_ERROR", 0)}</div><div class="lbl">Hard Errors</div></div>
    <div class="kpi"><div class="num" style="color:#92400e;">{counts.get("SOFT_CHECK", 0)}</div><div class="lbl">Soft Checks</div></div>
    <div class="kpi"><div class="num" style="color:#3730a3;">{counts.get("OCR_WARNING", 0)}</div><div class="lbl">OCR / Format</div></div>
    <div class="kpi"><div class="num" style="color:#6b21a8;">{counts.get("REGISTRY_FLAG", 0)}</div><div class="lbl">Registry Flags</div></div>
  </div>

  <h2>Findings Summary</h2>
  <div class="tbl-card tbl-wrap">
    <table>
      <thead><tr><th>Severity</th><th>Check ID</th><th>Location</th><th>Row</th><th>Column</th><th>Cell</th><th>Explanation</th></tr></thead>
      <tbody>{"".join(finding_rows_html)}</tbody>
    </table>
  </div>

  <h2>Extracted Tables (Flagged Cells Highlighted)</h2>
  {"".join(table_sections) if table_sections else "<p class='muted'>No tables extracted.</p>"}
</body>
</html>
"""
