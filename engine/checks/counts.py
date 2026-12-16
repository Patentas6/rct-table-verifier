"""Count and percentage consistency checks: n (%), split |n|%|, Total vs Arm sum, subgroup overflow."""
from __future__ import annotations

import re
from typing import Any

from engine.models import Finding, TableData

COL_N_RE = re.compile(r"(?:^|\b|\()[Nn]\s*=\s*(\d[\d,\s]*\d|\d)(?:\b|\)|$)")
ROW_N_RE = re.compile(r"\([Nn]\s*=\s*\d[\d,\s]*\)")
N_PCT_RE = re.compile(r"^\s*(\d[\d,]*)\s*\(\s*(\d+(?:\.\d+)?)\s*%?\s*\)\s*$")
INT_ONLY_RE = re.compile(r"^\s*(\d[\d,]*)\s*$")

CONTINUOUS_ROW_HINTS = (
    "mean",
    "sd",
    "iqr",
    "median",
    "age",
    "score",
    "years",
    "year",
    "change",
    "mmse",
    "moca",
    "adas",
    "cdr",
    "bmi",
    "weight",
    "height",
    "baseline",
    "duration",
    "dose",
    "95%",
    "ci",
    "range",
    "min",
    "max",
    "±",
    "ratio",
    "level",
    "concentration",
    "volume",
    "tau",
    "amyloid",
    "pressure",
    "pulse",
    "breathing",
    "time",
    "hours",
    "minutes",
    "days",
    "burden",
    "zbi",
    "hads",
    "gse",
    "qol",
    "whoqol",
    "physical",
    "psychological",
    "environment",
    "social",
    "symptom",
    "inventory",
    "scale",
    "index",
    "test",
    "fluency",
    "trail",
    "span",
    "speed",
    "balance",
    "strength",
    "gait",
    "tug",
    "katz",
    "barthel",
    "npi",
    "gds",
    "bdi",
    "iadl",
    "adl",
    "apathy",
    "sleep",
    "pain",
    "fatigue",
    "cognition",
    "memory",
    "executive",
    "attention",
    "language",
    "visuospatial",
    "efficacy",
    "depression",
    "anxiety",
    "quality of life",
    "ledd",
    "mg",
    "mg/day",
    "mg/dl",
    "mmol",
    "updrs",
    "mds-updrs",
    "pdq",
    "hoehn",
    "yahr",
    "bradykinesia",
    "rigidity",
    "tremor",
    "hba1c",
    "lvef",
    "ejection fraction",
    "creatinine",
    "egfr",
    "cholesterol",
    "glucose",
    "ldl",
    "hdl",
    "triglyceride",
    "hemoglobin",
    "platelet",
)

CATEGORICAL_HINTS = (
    "%",
    "no.",
    "count",
    "male",
    "female",
    "men",
    "women",
    "white",
    "black",
    "asian",
    "hispanic",
    "latino",
    "married",
    "single",
    "divorced",
    "widowed",
    "yes",
    "no",
    "education",
    "school",
    "college",
    "university",
    "apoe",
    "rural",
    "urban",
    "mild",
    "moderate",
    "severe",
    "ethnicity",
    "race",
    "nationality",
    "smoking",
    "antidepressant",
    "memantine",
    "achei",
    "sweden",
    "germany",
    "finland",
    "france",
)


def _to_int(s: str) -> int:
    return int(s.replace(",", "").replace(" ", "").strip())


def _decimal_places(num_str: str) -> int:
    return len(num_str.split(".")[1]) if "." in num_str else 0


def split_header_parts(header: str) -> tuple[str, str]:
    if "|" in header:
        left, right = header.rsplit("|", 1)
        return left.strip(), right.strip().lower()
    if "." in header:
        left, right = header.rsplit(".", 1)
        return left.strip(), right.strip().lower()
    return header.strip(), header.strip().lower()


def parse_group_ns(table: TableData) -> dict[int, int]:
    """Extract sample size N per column, taking the deepest/rightmost tier in multi-level headers."""
    col_ns: dict[int, int] = {}
    for col_i, h in enumerate(table.headers):
        hl = h.lower()
        if any(bad in hl for bad in ("age", "mmse", "score", "p value", "p-value")):
            continue
        matches = COL_N_RE.findall(h)
        if matches:
            col_ns[col_i] = _to_int(matches[-1])

    for row_i in range(min(2, len(table.rows))):
        for col_i in range(len(table.headers)):
            if col_i not in col_ns and col_i < len(table.rows[row_i]):
                cell = table.rows[row_i][col_i].strip()
                if len(cell) < 40:
                    matches = COL_N_RE.findall(cell)
                    if matches:
                        col_ns[col_i] = _to_int(matches[-1])
    return col_ns


def infer_paper_total_n(tables: list[TableData]) -> int | None:
    """Infer total randomized/enrolled sample size from Table 1 column denominators."""
    for tbl in tables[:2]:
        col_ns = parse_group_ns(tbl)
        if not col_ns:
            continue
        total_cols = [
            n for ci, n in col_ns.items()
            if any(k in tbl.headers[ci].lower() for k in ("total", "overall", "all"))
        ]
        if total_cols:
            return max(total_cols)
        # Sum distinct arm Ns (deduplicate split subcolumns sharing prefix)
        seen_prefixes: dict[str, int] = {}
        for ci, n in col_ns.items():
            pref, _ = split_header_parts(tbl.headers[ci])
            if pref not in seen_prefixes:
                seen_prefixes[pref] = n
        if len(seen_prefixes) >= 2:
            return sum(seen_prefixes.values())
        return max(col_ns.values())
    return None


def _eval_n_pct(
    n_val: int,
    pct_str: str,
    N: int,
    is_event_col: bool,
    table_idx: int,
    row_idx: int,
    col_idx: int,
    row_label: str,
    col_label: str,
    cell_repr: str,
    check_id: str,
    also_col_idx: int = -1,
) -> Finding | None:
    pct_val = float(pct_str)
    dec = _decimal_places(pct_str)
    tol = 0.5 * (10 ** (-dec))
    exp_pct = 100.0 * n_val / N
    diff = abs(pct_val - exp_pct)

    if not is_event_col and n_val > N and pct_val <= 100.0:
        return Finding(
            severity="HARD_ERROR",
            check_id="n_gt_N",
            table_idx=table_idx,
            row_idx=row_idx,
            col_idx=col_idx,
            also_col_idx=also_col_idx,
            row_label=row_label,
            col_label=col_label,
            cell_value=cell_repr,
            detail=f"Count n={n_val} exceeds group denominator N={N}.",
        )
    if diff > max(1.0, tol + 1e-6):
        # Missing values (N_valid < N) inflate pct above 100*n/N; only pct BELOW expected is impossible under missingness
        if pct_val > exp_pct:
            return Finding(
                severity="SOFT_CHECK",
                check_id="possible_missing_data_or_pct_mismatch",
                table_idx=table_idx,
                row_idx=row_idx,
                col_idx=col_idx,
                also_col_idx=also_col_idx,
                row_label=row_label,
                col_label=col_label,
                cell_value=cell_repr,
                detail=f"{n_val}/{N} = {exp_pct:.2f}%, reported {pct_val}% (diff +{diff:.2f} pp; may reflect missing-data denominator N_valid < {N}).",
                confidence="medium",
            )
        return Finding(
            severity="HARD_ERROR",
            check_id=check_id,
            table_idx=table_idx,
            row_idx=row_idx,
            col_idx=col_idx,
            also_col_idx=also_col_idx,
            row_label=row_label,
            col_label=col_label,
            cell_value=cell_repr,
            detail=f"{n_val}/{N} = {exp_pct:.2f}%, reported {pct_val}% (diff -{diff:.2f} pp; reported % is lower than minimum possible).",
        )
    if diff > tol + 0.05:
        return Finding(
            severity="SOFT_CHECK",
            check_id=f"{check_id}_rounding",
            table_idx=table_idx,
            row_idx=row_idx,
            col_idx=col_idx,
            also_col_idx=also_col_idx,
            row_label=row_label,
            col_label=col_label,
            cell_value=cell_repr,
            detail=f"{n_val}/{N} = {exp_pct:.2f}%, reported {pct_val}% (diff {diff:.2f} pp).",
            confidence="medium",
        )
    return None


def _extract_row_count(cell: str, is_pct_col: bool) -> int | None:
    if is_pct_col:
        return None
    m = N_PCT_RE.match(cell)
    if m:
        return _to_int(m.group(1))
    m2 = INT_ONLY_RE.match(cell)
    if m2:
        return _to_int(m2.group(1))
    return None


def col_is_per_row_n_column(table: TableData, col_i: int) -> bool:
    """Return True when a column stores per-row valid sample sizes N rather than summary outcomes."""
    cont_int_rows = 0
    total_nonempty = 0
    int_only_nonempty = 0
    for rv in table.rows:
        if col_i >= len(rv):
            continue
        cell = rv[col_i].strip()
        if not cell or cell in ("-", "—", "–"):
            continue
        total_nonempty += 1
        if INT_ONLY_RE.match(cell):
            int_only_nonempty += 1
            rl = (rv[0].strip() if rv else "").lower()
            other_has_stats = any(
                ci != col_i and ci != 0 and ci < len(rv) and ("(" in rv[ci] or "±" in rv[ci])
                for ci in range(len(rv))
            )
            if other_has_stats and any(h in rl for h in CONTINUOUS_ROW_HINTS):
                cont_int_rows += 1
    return cont_int_rows >= 2 and total_nonempty > 0 and (int_only_nonempty / total_nonempty) >= 0.8


def check_counts_table(table: TableData) -> list[Finding]:
    findings: list[Finding] = []
    if not table.headers or not table.rows:
        return findings

    col_ns = parse_group_ns(table)
    if not col_ns:
        return findings

    # Check 2 setup: split-column | count | % | pairs
    split_pairs: list[tuple[int, int, int, bool]] = []
    pct_col_indices: set[int] = set()
    for ci in range(len(table.headers) - 1):
        pref_c, leaf_c = split_header_parts(table.headers[ci])
        pref_n, leaf_n = split_header_parts(table.headers[ci + 1])
        if ci in col_ns and leaf_c in ("case", "cases", "n", "count", "counts", "event", "events") and leaf_n in ("%", "percent", "pct"):
            is_ev = leaf_c in ("event", "events")
            split_pairs.append((ci, ci + 1, col_ns[ci], is_ev))
            pct_col_indices.add(ci + 1)
            if pref_c != pref_n:
                findings.append(
                    Finding(
                        severity="INFO_NOTE",
                        check_id="split_col_header_drift",
                        table_idx=table.table_idx,
                        row_idx=-1,
                        col_idx=ci + 1,
                        row_label="(header)",
                        col_label=f"{table.headers[ci]} -> {table.headers[ci + 1]}",
                        cell_value="",
                        detail=f"Adjacent '%' column inherited '{pref_n}'; paired with '{pref_c}' (N={col_ns[ci]}).",
                    )
                )

    # Check 3 setup: Total column vs sum of arm columns (only when sum(arm_Ns) == total_N)
    total_arm_groups: list[tuple[int, list[int]]] = []
    total_candidates = [ci for ci in col_ns if any(k in table.headers[ci].lower() for k in ("total", "overall", "all")) and ci not in pct_col_indices]
    arm_candidates = [ci for ci in col_ns if ci not in total_candidates and ci not in pct_col_indices]
    # Keep only one column per group prefix for arm summing (prefer 'case'/'n' over 'event')
    dedup_arms: list[int] = []
    seen_arm_pref: set[str] = set()
    for ci in arm_candidates:
        pref, leaf = split_header_parts(table.headers[ci])
        if leaf in ("event", "events"):
            continue
        if pref not in seen_arm_pref:
            seen_arm_pref.add(pref)
            dedup_arms.append(ci)
    if len(total_candidates) == 1 and len(dedup_arms) >= 2:
        t_ci = total_candidates[0]
        if sum(col_ns[a] for a in dedup_arms) == col_ns[t_ci] and not col_is_per_row_n_column(table, t_ci):
            total_arm_groups.append((t_ci, dedup_arms))

    male_cells: dict[int, tuple[int, int]] = {}
    female_cells: dict[int, tuple[int, int]] = {}

    # Detect columns whose own Total row declares a different N (e.g., 91 total choices across 13 participants)
    skip_col_ns: set[int] = set()
    for rv in table.rows:
        rl0 = rv[0].strip().lower() if rv else ""
        if rl0.startswith("total") and ROW_N_RE.search(rl0):
            for ci, N in col_ns.items():
                if ci < len(rv):
                    m = N_PCT_RE.match(rv[ci].strip())
                    if m and _to_int(m.group(1)) > N and float(m.group(2)) >= 99.0:
                        skip_col_ns.add(ci)

    for row_i, row_vals in enumerate(table.rows):
        row_label = row_vals[0].strip() if row_vals else ""
        rl_low = row_label.lower()
        col1_low = row_vals[1].strip().lower() if len(row_vals) > 1 else ""
        has_sibling_mean_sd = any(
            ci in col_ns
            and (
                "±" in row_vals[ci]
                or bool(re.match(r"^\s*-?\d+\.\d+\s*\(\s*\d+(?:\.\d+)?\s*\)\s*$", row_vals[ci].strip()))
            )
            for ci in range(1, len(row_vals))
        )
        is_cont = (
            any(h in rl_low for h in CONTINUOUS_ROW_HINTS)
            or any(h in col1_low for h in ("mean", "sd", "median", "iqr"))
            or has_sibling_mean_sd
        )
        has_row_n = bool(ROW_N_RE.search(row_label))

        for col_i, N in col_ns.items():
            if col_i == 0 or col_i in skip_col_ns or N <= 0 or col_i >= len(row_vals):
                continue
            hl = table.headers[col_i].lower()
            cell = row_vals[col_i].strip()
            if not cell or cell.lower() in ("nan", "none", "-", "—"):
                continue

            if not is_cont and not has_row_n and "mean" not in hl and "median" not in hl and "event" not in hl:
                m = N_PCT_RE.match(cell)
                if m:
                    if "%" not in cell and float(m.group(2)) > 100.0:
                        continue
                    has_cat_ctx = ("%" in cell) or any(c in hl or c in rl_low for c in CATEGORICAL_HINTS)
                    if not has_cat_ctx and "." in m.group(2):
                        continue
                    n_val = _to_int(m.group(1))
                    f = _eval_n_pct(
                        n_val, m.group(2), N, False, table.table_idx, row_i, col_i, row_label, table.headers[col_i], cell, "n_pct_mismatch"
                    )
                    if f:
                        findings.append(f)
                    if re.search(r"\b(male|men)\b", rl_low) and "female" not in rl_low and "women" not in rl_low:
                        male_cells[col_i] = (row_i, n_val)
                    elif re.search(r"\b(female|women)\b", rl_low):
                        female_cells[col_i] = (row_i, n_val)

        # Check 2: Split | count | % |
        for c_cnt, c_pct, N, is_ev in split_pairs:
            if c_cnt >= len(row_vals) or c_pct >= len(row_vals):
                continue
            raw_n = row_vals[c_cnt].strip().replace(",", "")
            raw_p = row_vals[c_pct].strip().rstrip("%").strip()
            if re.fullmatch(r"\d+", raw_n) and re.fullmatch(r"\d+(?:\.\d+)?", raw_p):
                f = _eval_n_pct(
                    int(raw_n),
                    raw_p,
                    N,
                    is_ev,
                    table.table_idx,
                    row_i,
                    c_pct,
                    row_label,
                    f"{table.headers[c_cnt]} | {table.headers[c_pct]}",
                    f"{raw_n} | {raw_p}%",
                    "split_col_pct_mismatch",
                    also_col_idx=c_cnt,
                )
                if f:
                    findings.append(f)

        # Check 3: Total == sum(arms)
        if not is_cont:
            for t_ci, arm_cis in total_arm_groups:
                if t_ci >= len(row_vals) or any(a >= len(row_vals) for a in arm_cis):
                    continue
                t_cnt = _extract_row_count(row_vals[t_ci].strip(), t_ci in pct_col_indices)
                arm_cnts = [_extract_row_count(row_vals[a].strip(), a in pct_col_indices) for a in arm_cis]
                if t_cnt is not None and all(x is not None for x in arm_cnts):
                    arm_sum = sum(x for x in arm_cnts if x is not None)
                    if arm_sum != t_cnt:
                        findings.append(
                            Finding(
                                severity="HARD_ERROR",
                                check_id="total_arm_sum_mismatch",
                                table_idx=table.table_idx,
                                row_idx=row_i,
                                col_idx=t_ci,
                                row_label=row_label,
                                col_label=table.headers[t_ci],
                                cell_value=f"Total={t_cnt} vs Arms={' + '.join(str(x) for x in arm_cnts)} ({arm_sum})",
                                detail=f"Arm counts sum to {arm_sum}, which disagrees with reported Total {t_cnt}.",
                            )
                        )

    # Check 4: Subgroup overflow (Male + Female > N)
    for col_i, N in col_ns.items():
        if col_i in male_cells and col_i in female_cells:
            m_row, m_val = male_cells[col_i]
            f_row, f_val = female_cells[col_i]
            if m_val + f_val > N:
                findings.append(
                    Finding(
                        severity="HARD_ERROR",
                        check_id="subgroup_overflow",
                        table_idx=table.table_idx,
                        row_idx=f_row,
                        also_row_idx=m_row,
                        col_idx=col_i,
                        row_label="Male + Female",
                        col_label=table.headers[col_i],
                        cell_value=f"{m_val} + {f_val}",
                        detail=f"Subgroup sum {m_val + f_val} exceeds group denominator N={N}.",
                    )
                )

    return findings
