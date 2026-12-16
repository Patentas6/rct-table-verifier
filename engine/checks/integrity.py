"""Cross-table integrity & fabrication/copy-paste detection checks (Checks 19-21)."""
from __future__ import annotations

import math
import re

from scipy import stats

from engine.checks.clinical import _is_pure_pval_col
from engine.checks.counts import col_is_per_row_n_column, parse_group_ns
from engine.checks.stats import (
    _SE_CUE_RE,
    _grim_consistent,
    _identify_arm_and_total_cols,
    _parse_mean_sd,
)
from engine.models import Finding, TableData

_GENERIC_DUP_LABELS = frozenset(
    {
        "yes",
        "no",
        "male",
        "female",
        "men",
        "women",
        "other",
        "missing",
        "unknown",
        "total",
        "none",
        "mild",
        "moderate",
        "severe",
        "normal",
        "abnormal",
        "intervention",
        "control",
        "placebo",
        "active",
        "baseline",
        "follow-up",
        "mean (sd)",
        "median (iqr)",
    }
)
_N_PCT_CELL_RE = re.compile(r"^\s*(\d[\d,]*)\s*\(\s*(\d+(?:\.\d+)?)\s*%?\s*\)\s*$")
_CONT_SUMMARY_RE = re.compile(
    r"^\s*(?:-?\d+(?:\.\d+)?\s*±\s*\d+(?:\.\d+)?|-?\d+\.\d+\s*\(\s*-?\d+(?:\.\d+)?\s*(?:[–—-]\s*-?\d+(?:\.\d+)?\s*)?\))\s*$"
)
_FAMILY_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("age", re.compile(r"\bage\b", re.I)),
    ("bmi_wt", re.compile(r"\b(?:bmi|body mass index|weight)\b", re.I)),
    ("mmse", re.compile(r"\bmmse\b", re.I)),
    ("moca", re.compile(r"\bmoca\b", re.I)),
    ("updrs", re.compile(r"\bupdrs\b", re.I)),
    ("adas", re.compile(r"\badas\b", re.I)),
    ("pdq", re.compile(r"\bpdq\b", re.I)),
    ("sf", re.compile(r"\bsf[-\s]?(?:12|36)\b", re.I)),
    ("eq5d", re.compile(r"\beq[-\s]?5d\b", re.I)),
    ("bp", re.compile(r"\b(?:sbp|dbp|systolic|diastolic|blood pressure)\b", re.I)),
    ("hba1c", re.compile(r"\bhba1c\b", re.I)),
    ("lipid", re.compile(r"\b(?:cholesterol|ldl|hdl|triglyceride)\b", re.I)),
]
_INTEGER_SCALE_RE = re.compile(
    r"\b(?:mmse|moca|updrs|barthel|gds|bdi|npi|pdq|cdr|hoehn)\b",
    re.IGNORECASE,
)
_NON_ARM_COMPARISON_RE = re.compile(
    r"\b(?:baseline|month\s*\d|week\s*\d|day\s*\d|visit|safety|crossover|technology|completer|follow)\b",
    re.IGNORECASE,
)


def _is_high_entropy_continuous_cell(cell: str) -> bool:
    if not cell or len(cell) < 5 or "%" in cell:
        return False
    if "±" in cell and any(ch.isdigit() for ch in cell):
        return True
    return "." in cell and bool(_CONT_SUMMARY_RE.match(cell))


def _is_high_entropy_cell(cell: str) -> bool:
    return _is_high_entropy_continuous_cell(cell)


def _scale_family_key(row_label: str, row_idx: int) -> str:
    for fam, pat in _FAMILY_PATTERNS:
        if pat.search(row_label):
            return fam
    return f"row:{row_idx}"


def _grimmer_possible(mean_str: str, sd_str: str, n: int) -> bool:
    """Return True if at least one integer dataset of size n matches 2-dec mean & SD."""
    mean_v = float(mean_str)
    sd_v = float(sd_str)
    s_lo = math.floor((mean_v - 0.005) * n)
    s_hi = math.ceil((mean_v + 0.005) * n)
    sd_lo = max(0.0, sd_v - 0.005)
    sd_hi = sd_v + 0.005

    for total_s in range(s_lo, s_hi + 1):
        if abs((total_s / n) - mean_v) > 0.005 + 1e-9:
            continue
        q, r = divmod(total_s, n)
        min_ss = r * (q + 1) ** 2 + (n - r) * (q**2)
        for denom in (n - 1, n):
            if denom <= 0:
                continue
            ss_lo = (sd_lo**2) * denom + (total_s**2) / n - 1e-9
            ss_hi = (sd_hi**2) * denom + (total_s**2) / n + 1e-9
            k_start = max(min_ss, math.ceil(ss_lo))
            k_end = math.floor(ss_hi)
            for k_ss in range(k_start, k_end + 1):
                if (k_ss % 2) == (total_s % 2):
                    return True
    return False


def _check_duplicate_rows(table: TableData) -> list[Finding]:
    findings: list[Finding] = []
    n_cols = len(table.headers)
    if n_cols < 4 or len(table.rows) < 2:
        return findings

    per_row_n_cols = {ci for ci in range(1, n_cols) if col_is_per_row_n_column(table, ci)}
    data_cols = [
        ci for ci in range(1, n_cols)
        if not _is_pure_pval_col(table.headers[ci]) and ci not in per_row_n_cols
    ]
    if len(data_cols) < 3:
        return findings

    flagged_second_rows: set[int] = set()
    for r_i in range(len(table.rows)):
        row_i = table.rows[r_i]
        lbl_i = row_i[0].strip() if row_i else ""
        lbl_i_low = lbl_i.lower()
        if not lbl_i or lbl_i_low in _GENERIC_DUP_LABELS or r_i in flagged_second_rows:
            continue

        for r_j in range(r_i + 1, len(table.rows)):
            if r_j in flagged_second_rows:
                continue
            row_j = table.rows[r_j]
            lbl_j = row_j[0].strip() if row_j else ""
            lbl_j_low = lbl_j.lower()
            if not lbl_j or lbl_j_low in _GENERIC_DUP_LABELS or lbl_i_low == lbl_j_low:
                continue

            shared_nonempty = 0
            identical_shared = 0
            high_entropy_matches: list[str] = []
            for ci in data_cols:
                c1 = row_i[ci].strip() if ci < len(row_i) else ""
                c2 = row_j[ci].strip() if ci < len(row_j) else ""
                if not c1 and not c2:
                    continue
                if c1 and c2:
                    shared_nonempty += 1
                    if c1 == c2:
                        identical_shared += 1
                        if _is_high_entropy_cell(c1):
                            high_entropy_matches.append(c1)

            if (
                len(high_entropy_matches) >= 3
                and shared_nonempty > 0
                and (identical_shared / shared_nonempty) >= 0.75
                and any(("." in v or "±" in v) for v in high_entropy_matches)
            ):
                flagged_second_rows.add(r_j)
                findings.append(
                    Finding(
                        severity="HARD_ERROR",
                        check_id="duplicate_data_row_block",
                        table_idx=table.table_idx,
                        row_idx=r_i,
                        also_row_idx=r_j,
                        col_idx=data_cols[0],
                        row_label=f"{lbl_i} == {lbl_j}",
                        col_label=f"{len(high_entropy_matches)} columns",
                        cell_value="; ".join(high_entropy_matches[:3]),
                        detail=(
                            f"Rows '{lbl_i}' (row {r_i + 1}) and '{lbl_j}' (row {r_j + 1}) share exact identical "
                            f"summaries across {len(high_entropy_matches)} columns ({identical_shared}/{shared_nonempty} shared cells), "
                            "suggesting a copied/duplicated row block."
                        ),
                    )
                )
    return findings


def _check_duplicate_arms(table: TableData) -> list[Finding]:
    findings: list[Finding] = []
    if len(table.headers) < 3 or len(table.rows) < 4:
        return findings

    cand_cols = [
        ci for ci, h in enumerate(table.headers)
        if ci > 0
        and not _is_pure_pval_col(h)
        and not any(k in h.lower() for k in ("total", "overall", "all"))
    ]
    if len(cand_cols) < 2:
        return findings

    for idx_a in range(len(cand_cols)):
        c_a = cand_cols[idx_a]
        h_a = table.headers[c_a].strip()
        for idx_b in range(idx_a + 1, len(cand_cols)):
            c_b = cand_cols[idx_b]
            h_b = table.headers[c_b].strip()
            if h_a.lower() == h_b.lower():
                continue
            matches: list[tuple[int, str]] = []
            seen_labels: set[str] = set()
            for r_i, rv in enumerate(table.rows):
                if c_a >= len(rv) or c_b >= len(rv):
                    continue
                lbl = (rv[0].strip() if rv else f"row_{r_i}").lower()
                if lbl in seen_labels:
                    continue
                val_a = rv[c_a].strip()
                val_b = rv[c_b].strip()
                if val_a == val_b and _is_high_entropy_continuous_cell(val_a):
                    seen_labels.add(lbl)
                    matches.append((r_i, val_a))
            if len(matches) >= 4 and len({v for _, v in matches}) >= 3:
                findings.append(
                    Finding(
                        severity="HARD_ERROR",
                        check_id="duplicate_data_arm_block",
                        table_idx=table.table_idx,
                        row_idx=matches[0][0],
                        col_idx=c_a,
                        also_col_idx=c_b,
                        row_label=f"{len(matches)} identical continuous rows",
                        col_label=f"{h_a} vs {h_b}",
                        cell_value="; ".join(v for _, v in matches[:3]),
                        detail=(
                            f"Columns '{h_a}' and '{h_b}' contain exact identical continuous summaries across "
                            f"{len(matches)} distinct rows, suggesting a copied/duplicated arm column."
                        ),
                    )
                )
    return findings


def _check_carlisle_baseline(table: TableData) -> list[Finding]:
    findings: list[Finding] = []
    if table.table_idx > 1 or not table.headers or not table.rows:
        return findings
    cap = table.caption.lower()
    if not any(k in cap for k in ("baseline", "demographic", "characteristic")):
        return findings
    if any(k in cap for k in ("outcome", "efficacy", "change", "follow-up", "follow up", "post-treatment", "adverse")):
        return findings
    full_ctx = f"{table.caption} {table.footnotes} {' '.join(table.headers)}"
    if _SE_CUE_RE.search(full_ctx):
        return findings

    col_ns = parse_group_ns(table)
    _, arm_cols = _identify_arm_and_total_cols(table, col_ns)
    if len(arm_cols) != 2:
        return findings
    c1, c2 = arm_cols[0], arm_cols[1]
    if _NON_ARM_COMPARISON_RE.search(table.headers[c1]) or _NON_ARM_COMPARISON_RE.search(table.headers[c2]):
        return findings
    n1, n2 = col_ns[c1], col_ns[c2]
    if n1 < 10 or n2 < 10:
        return findings

    z_by_family: dict[str, tuple[float, str]] = {}
    for r_i, rv in enumerate(table.rows):
        if c1 >= len(rv) or c2 >= len(rv):
            continue
        lbl = rv[0].strip() if rv else ""
        if not lbl:
            continue
        p1 = _parse_mean_sd(rv[c1].strip(), table.headers[c1], lbl, n1)
        p2 = _parse_mean_sd(rv[c2].strip(), table.headers[c2], lbl, n2)
        if not p1 or not p2:
            continue
        m1, sd1, _, _ = p1
        m2, sd2, _, _ = p2
        if sd1 <= 0 or sd2 <= 0:
            continue
        fam = _scale_family_key(lbl, r_i)
        if fam in z_by_family:
            continue
        pval = float(stats.ttest_ind_from_stats(m1, sd1, n1, m2, sd2, n2, equal_var=False).pvalue)
        if math.isnan(pval):
            continue
        p_clamped = min(max(pval, 1e-12), 1.0 - 1e-12)
        z_i = float(stats.norm.isf(p_clamped))
        z_by_family[fam] = (z_i, lbl)

    if len(z_by_family) < 5:
        return findings

    k = len(z_by_family)
    z_comb = sum(v[0] for v in z_by_family.values()) / math.sqrt(k)
    p_comb = float(stats.norm.sf(z_comb))
    if p_comb < 0.0005 or p_comb > 0.9995:
        direction = "extreme baseline imbalance" if p_comb < 0.0005 else "unusually close baseline similarity"
        findings.append(
            Finding(
                severity="SOFT_CHECK",
                check_id="baseline_carlisle_stouffer_extreme",
                table_idx=table.table_idx,
                row_idx=0,
                col_idx=c1,
                also_col_idx=c2,
                row_label=f"{k} baseline continuous variables",
                col_label=f"{table.headers[c1]} vs {table.headers[c2]}",
                cell_value=f"Stouffer p={p_comb:.6g} (Z={z_comb:.2f})",
                detail=(
                    f"Combined Carlisle-Stouffer baseline check across {k} independent continuous rows shows {direction} "
                    f"(p_comb={p_comb:.6g}); could reflect stratified/minimized randomization, correlated outcomes, "
                    "SD-vs-SE confusion, or baseline data-entry errors."
                ),
                confidence="medium",
            )
        )
    return findings


def _check_grimmer(table: TableData) -> list[Finding]:
    findings: list[Finding] = []
    if not table.headers or not table.rows:
        return findings
    if _SE_CUE_RE.search(f"{table.caption} {table.footnotes}") or any(k in table.caption.lower() for k in ("change", "diff")):
        return findings

    col_ns = parse_group_ns(table)
    if not col_ns:
        return findings

    for r_i, rv in enumerate(table.rows):
        lbl = rv[0].strip() if rv else ""
        if not lbl or not _INTEGER_SCALE_RE.search(lbl):
            continue
        for ci, n in col_ns.items():
            if ci == 0 or ci >= len(rv):
                continue
            eff_n = n
            if ci >= 2 and table.headers[ci - 1].lower().rsplit("|", 1)[-1].strip() == "n":
                adj = rv[ci - 1].strip()
                if re.fullmatch(r"\d+", adj):
                    eff_n = int(adj)
            if not (5 <= eff_n <= 60):
                continue
            hdr = table.headers[ci]
            if _SE_CUE_RE.search(hdr):
                continue
            cell = rv[ci].strip()
            parsed = _parse_mean_sd(cell, hdr, lbl, eff_n)
            if not parsed:
                continue
            m_val, sd_val, dec_m, dec_sd = parsed
            if dec_m != 2 or dec_sd != 2:
                continue
            parts = re.findall(r"-?\d+\.\d+", cell)
            if len(parts) < 2:
                continue
            m_str, sd_str = parts[0], parts[1]
            if not _grim_consistent(m_str, eff_n):
                continue
            if not _grimmer_possible(m_str, sd_str, eff_n):
                findings.append(
                    Finding(
                        severity="SOFT_CHECK",
                        check_id="grimmer_impossible_sd",
                        table_idx=table.table_idx,
                        row_idx=r_i,
                        col_idx=ci,
                        row_label=lbl,
                        col_label=hdr,
                        cell_value=cell,
                        detail=(
                            f"GRIMMER check: mean={m_val:.2f}, SD={sd_val:.2f} cannot arise from any {eff_n} integer "
                            "scale values (could reflect missing data, imputed ITT scores, or a reporting typo)."
                        ),
                        confidence="medium",
                    )
                )
    return findings


def check_integrity_table(table: TableData) -> list[Finding]:
    """Run deterministic copy-paste duplication, Carlisle-Stouffer baseline, and GRIMMER checks."""
    findings: list[Finding] = []
    findings.extend(_check_duplicate_rows(table))
    findings.extend(_check_duplicate_arms(table))
    findings.extend(_check_carlisle_baseline(table))
    findings.extend(_check_grimmer(table))
    return findings
