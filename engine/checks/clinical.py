"""Clinical & physiological sanity checks: SBP<DBP inversion, min-max/IQR order, scale bounds, p-value bounds."""
from __future__ import annotations

import re

from engine.checks.counts import col_is_per_row_n_column, parse_group_ns
from engine.models import Finding, TableData

FIRST_FLOAT_RE = re.compile(r"^\s*(-?\d+(?:\.\d+)?)")
SCI_FLOAT_RE = re.compile(r"^\s*([+-]?\d+(?:\.\d+)?(?:[eE][+-]?\d+)?)")
INLINE_PEQ_RE = re.compile(r"\bp\s*=\s*([+-]?\d+(?:\.\d+)?(?:[eE][+-]?\d+)?)", re.IGNORECASE)
PAREN_RANGE_AFTER_SD_RE = re.compile(r"±\s*\d+(?:\.\d+)?\s*\(\s*(-?\d+(?:\.\d+)?)\s*[–—-]\s*(-?\d+(?:\.\d+)?)\s*\)")
MED_IQR_RE = re.compile(r"^\s*(-?\d+(?:\.\d+)?)\s*[\(\[]\s*(-?\d+(?:\.\d+)?)\s*(?:[–—-]|to|,|;)\s*(-?\d+(?:\.\d+)?)\s*[\)\]]\s*$")


def _is_pure_pval_col(header: str) -> bool:
    hl = header.lower().strip()
    if "," in hl or "χ" in hl or "chi" in hl or re.search(r"\b(t|f|z|u|h|w)\s*\(\s*p", hl) or any(bad in hl for bad in ("95%", "ci", "r (", "r(", "or", "hr", "beta", "diff", "mean", "fold", "estimate")):
        return False
    leaf = hl.rsplit("|", 1)[-1].strip()
    if re.search(r"\bdf\b", leaf):
        return False
    return ("p value" in leaf or "p-value" in leaf or leaf == "p" or bool(re.fullmatch(r"p\d+", leaf)) or leaf.endswith("p value") or leaf.endswith("p-value"))


def _is_non_scale_col(header: str, row0_cell: str = "") -> bool:
    hl = header.lower().strip()
    leaf = hl.rsplit("|", 1)[-1].strip()
    r0 = row0_cell.lower().strip()
    if leaf in ("n", "n (%)", "t", "f", "z", "chi", "χ2", "sd", "se", "df", "smd", "b", "beta", "β", "or", "hr", "rr", "irr", "coef", "coefficient", "exp(b)", "η2", "η2p", "ŋ2", "ŋ2p") or leaf.startswith("col_") or leaf.startswith("n,"):
        return True
    if bool(re.fullmatch(r"p[a-zªᵃᵇᶜ†‡*]?", leaf)):
        return True
    if any(k in hl for k in ("statistical test", "test statistic", "u / x", "u/x", "mann-whitney", "chi-square", "kruskal", "iqr", "η2", "ŋ2", "eta2", "partial eta")):
        return True
    if "n, mean" in hl or "r (" in hl or "r(" in hl or leaf == "r" or "no. of" in hl or "participants" in hl or "events" in hl:
        return True
    if r0 in ("p", "p value", "p values", "p-value", "p-values", "missing"):
        return True
    if any(k in hl for k in ("adcs", "adas", "npi", "gds", "zbi", "bdi")):
        return True
    return False


def check_clinical_table(table: TableData) -> list[Finding]:
    findings: list[Finding] = []
    if not table.headers or not table.rows:
        return findings

    col_ns = parse_group_ns(table)
    per_row_n_cols = {ci for ci in range(1, len(table.headers)) if col_is_per_row_n_column(table, ci)}
    sbp_rows: list[tuple[int, str]] = []
    dbp_rows: list[tuple[int, str]] = []

    for row_i, row_vals in enumerate(table.rows):
        row_label = row_vals[0].strip() if row_vals else ""
        rl_low = row_label.lower()

        if "systolic" in rl_low and "diastolic" not in rl_low and "change" not in rl_low:
            sbp_rows.append((row_i, row_label))
        if "diastolic" in rl_low and "systolic" not in rl_low and "change" not in rl_low:
            dbp_rows.append((row_i, row_label))

        is_change_or_diff = any(
            k in rl_low for k in ("change", "diff", "delta", "slope", "beta", "log2", "fold", "ratio", "improvement", "decline", "events", "<", ">", "≤", "≥")
        )

        for col_i, raw in enumerate(row_vals):
            if col_i == 0 or col_i >= len(table.headers):
                continue
            cell = raw.strip()
            if not cell or cell.lower() in ("nan", "none", "-", "—"):
                continue

            hl = table.headers[col_i].lower()
            is_pval_col = _is_pure_pval_col(table.headers[col_i])
            is_change_col = any(k in hl for k in ("change", "diff", "variation", "delta", "log2", "fold", "ratio", "effect", "beta", "95% ci", "ci)"))

            # Check 10a: min-max range after ± SD, e.g. "4 ± 5 (12–0)"
            rm = PAREN_RANGE_AFTER_SD_RE.search(cell)
            if rm:
                low_v, high_v = float(rm.group(1)), float(rm.group(2))
                if low_v > high_v:
                    findings.append(
                        Finding(
                            severity="HARD_ERROR",
                            check_id="min_max_inverted",
                            table_idx=table.table_idx,
                            row_idx=row_i,
                            col_idx=col_i,
                            row_label=row_label,
                            col_label=table.headers[col_i],
                            cell_value=cell,
                            detail=f"Reported min-max range ({low_v}–{high_v}) has min > max.",
                        )
                    )

            # Check 10b: median (Q1-Q3) order when explicitly labeled IQR / median
            if ("iqr" in rl_low or "median" in rl_low or "iqr" in hl or "median" in hl) and "ci" not in hl and "ci" not in rl_low:
                iqrm = MED_IQR_RE.match(cell)
                if iqrm:
                    med, q1, q3 = float(iqrm.group(1)), float(iqrm.group(2)), float(iqrm.group(3))
                    if q1 > q3 or med < q1 - 1e-4 or med > q3 + 1e-4:
                        findings.append(
                            Finding(
                                severity="HARD_ERROR",
                                check_id="iqr_order_inverted",
                                table_idx=table.table_idx,
                                row_idx=row_i,
                                col_idx=col_i,
                                row_label=row_label,
                                col_label=table.headers[col_i],
                                cell_value=cell,
                                detail=f"Reported median/IQR {med} ({q1}–{q3}) violates Q1 <= median <= Q3.",
                            )
                        )

            # Check 11a: p-value column bounds [0, 1]
            if is_pval_col:
                p_clean = cell.replace(",", ".")
                pm = INLINE_PEQ_RE.search(p_clean)
                if pm:
                    pv = float(pm.group(1))
                else:
                    if "(" in cell or "±" in cell or re.match(r"^[<>≤≥~=\s]*10\s*[–—-]\s*\d+\s*\*?$", p_clean):
                        continue
                    fm = SCI_FLOAT_RE.match(p_clean.lstrip("<>=~ ").strip())
                    pv = float(fm.group(1)) if (fm and "'" not in cell) else None
                if pv is not None and (pv < 0 or pv > 1.0):
                    if (
                        pv > 1.0
                        and col_i >= 2
                        and table.headers[col_i - 1].lower().rsplit("|", 1)[-1].strip() == "f"
                        and col_i + 1 < len(row_vals)
                        and re.match(r"^\s*(?:<\s*)?0?\.\d+\*?\s*$", row_vals[col_i + 1].strip())
                    ):
                        continue
                    findings.append(
                        Finding(
                            severity="HARD_ERROR",
                            check_id="pvalue_out_of_bounds",
                            table_idx=table.table_idx,
                            row_idx=row_i,
                            col_idx=col_i,
                            row_label=row_label,
                            col_label=table.headers[col_i],
                            cell_value=cell,
                            detail=f"Reported p-value {pv} outside [0, 1].",
                        )
                    )
                continue

            # Check 11b: Clinical scale bounds (only on baseline/cross-sectional continuous rows, NOT change/pct/n)
            row0_c = table.rows[0][col_i] if (table.rows and col_i < len(table.rows[0])) else ""
            if (
                is_change_or_diff
                or is_change_col
                or col_i in per_row_n_cols
                or _is_non_scale_col(table.headers[col_i], row0_c)
                or (
                    col_i >= 2
                    and table.headers[col_i] == table.headers[col_i - 1]
                    and any(k in table.caption.lower() for k in ("iqr", "sd", "standard deviation", "interquartile"))
                )
                or "%" in cell
                or "(%)" in rl_low
            ):
                continue
            fm = FIRST_FLOAT_RE.match(re.sub(r"(?<=\d),(?=\d{3}(?!\d))", "", cell))
            if not fm:
                continue
            val = float(fm.group(1))
            if re.search(r"\b(mmse|moca)\b", rl_low) and "subscale" not in rl_low and not (0 <= val <= 30):
                findings.append(
                    Finding(
                        severity="HARD_ERROR",
                        check_id="clinical_scale_out_of_bounds",
                        table_idx=table.table_idx,
                        row_idx=row_i,
                        col_idx=col_i,
                        row_label=row_label,
                        col_label=table.headers[col_i],
                        cell_value=cell,
                        detail=f"Reported MMSE/MoCA score {val} outside valid [0, 30] range.",
                    )
                )
            elif re.search(r"\bcdr[-\s]?(?:sb|sob)\b", rl_low) and not (0 <= val <= 18):
                findings.append(
                    Finding(
                        severity="HARD_ERROR",
                        check_id="clinical_scale_out_of_bounds",
                        table_idx=table.table_idx,
                        row_idx=row_i,
                        col_idx=col_i,
                        row_label=row_label,
                        col_label=table.headers[col_i],
                        cell_value=cell,
                        detail=f"Reported CDR-SB score {val} outside valid [0, 18] range.",
                    )
                )
            elif re.search(r"\bage\b", rl_low) and "years" in rl_low and "onset" not in rl_low and not (0 <= val <= 120):
                findings.append(
                    Finding(
                        severity="HARD_ERROR",
                        check_id="clinical_scale_out_of_bounds",
                        table_idx=table.table_idx,
                        row_idx=row_i,
                        col_idx=col_i,
                        row_label=row_label,
                        col_label=table.headers[col_i],
                        cell_value=cell,
                        detail=f"Reported Age (years) {val} outside valid [0, 120] range.",
                    )
                )
            elif re.search(r"\bbmi\b|\bbody mass index\b", rl_low) and "modified" not in rl_low and "mbmi" not in rl_low and not (10 <= val <= 80):
                findings.append(
                    Finding(
                        severity="HARD_ERROR",
                        check_id="clinical_scale_out_of_bounds",
                        table_idx=table.table_idx,
                        row_idx=row_i,
                        col_idx=col_i,
                        row_label=row_label,
                        col_label=table.headers[col_i],
                        cell_value=cell,
                        detail=f"Reported BMI {val} outside plausible [10, 80] range.",
                    )
                )

    # Check 9: Systolic vs Diastolic Blood Pressure inversion
    if sbp_rows and dbp_rows:
        sbp_i, sbp_lbl = sbp_rows[0]
        dbp_i, dbp_lbl = dbp_rows[0]
        check_cols = list(col_ns.keys()) if col_ns else [
            ci for ci, h in enumerate(table.headers)
            if ci > 0 and "p value" not in h.lower() and "p-value" not in h.lower()
        ]
        for col_i in check_cols:
            if col_i >= len(table.rows[sbp_i]) or col_i >= len(table.rows[dbp_i]):
                continue
            sm = FIRST_FLOAT_RE.match(table.rows[sbp_i][col_i].strip())
            dm = FIRST_FLOAT_RE.match(table.rows[dbp_i][col_i].strip())
            if sm and dm:
                s_val, d_val = float(sm.group(1)), float(dm.group(1))
                if s_val < d_val:
                    findings.append(
                        Finding(
                            severity="HARD_ERROR",
                            check_id="sbp_dbp_inverted",
                            table_idx=table.table_idx,
                            row_idx=sbp_i,
                            also_row_idx=dbp_i,
                            col_idx=col_i,
                            row_label=f"{sbp_lbl} vs {dbp_lbl}",
                            col_label=table.headers[col_i],
                            cell_value=f"SBP={s_val}, DBP={d_val}",
                            detail=f"Physiological inversion: reported Systolic BP ({s_val}) < Diastolic BP ({d_val}) — rows likely swapped.",
                        )
                    )

    return findings
