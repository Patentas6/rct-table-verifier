"""Statistical consistency checks: 95% CI ordering/containment, CI-vs-p discordance, statcheck, GRIM, pooled means, & 2-group/2x2 p-values."""
from __future__ import annotations

import math
import re

from scipy import stats

from engine.checks.clinical import _is_pure_pval_col
from engine.checks.counts import (
    CONTINUOUS_ROW_HINTS,
    INT_ONLY_RE,
    N_PCT_RE,
    _to_int,
    parse_group_ns,
    split_header_parts,
)
from engine.models import Finding, TableData

# CI patterns: strictly only applied when column/row explicitly indicates CI (never mean(SD) or IQR)
CI_PAIR_RE = re.compile(
    r"^\s*(?:(-?\d+(?:\.\d+)?)\s*)?[\(\[]\s*(-?\d+(?:\.\d+)?)\s*(?:,|;|to)\s*(-?\d+(?:\.\d+)?)\s*[\)\]]\s*$",
    re.IGNORECASE,
)
CI_DASH_RE = re.compile(
    r"^\s*(?:(-?\d+(?:\.\d+)?)\s*)?[\(\[]\s*(-?\d+(?:\.\d+)?)\s*[–—-]\s*(-?\d+(?:\.\d+)?)\s*[\)\]]\s*$"
)
MEAN_SD_RE = re.compile(r"^\s*(-?\d+(?:\.\d+)?)\s*(?:±|\+/-|\()\s*(\d+(?:\.\d+)?)\s*\)?\s*$")
MEAN_PLUSMINUS_RE = re.compile(r"^\s*(-?\d+(?:\.\d+)?)\s*(?:±|\+/-)\s*(\d+(?:\.\d+)?)\s*$")
MEAN_PAREN_SD_RE = re.compile(r"^\s*(-?\d+(?:\.\d+)?)\s*\(\s*(\d+(?:\.\d+)?)\s*\)\s*$")
PVAL_RE = re.compile(r"^\s*(?:p\s*=\s*)?([01](?:\.\d+)?|\.\d+)\s*\*?\s*$", re.IGNORECASE)
PVAL_INTERVAL_RE = re.compile(
    r"^\s*(?:p\s*)?([<>≤≥=]?)\s*([01](?:\.\d+)?|\.\d+)\s*[*†‡§]?\s*$",
    re.IGNORECASE,
)
_SE_CUE_RE = re.compile(r"\b(?:se|sem|s\.e\.m?\.?|standard errors?|std\.?\s*errors?)\b", re.IGNORECASE)
_NON_RAW_MODEL_RE = re.compile(
    r"\b(?:adjusted|adj\.?|ancova|manova|mixed|mmrm|mixed-effects|linear model|regression|"
    r"logistic|cox|glm|gee|propensity|weighted|covariate|mann[-–\s]whitney|wilcoxon|"
    r"kruskal|non[-–\s]?parametric|bonferroni|holm|hochberg|fdr|benjamini|"
    r"bootstrap|permutation|post[-–\s]?hoc|paired|baseline[-–\s]adjusted|least squares|"
    r"lsmean|ls mean|emmean|geometric|log[-–\s]?rank|trend)\b",
    re.IGNORECASE,
)

STAT_T_RE = re.compile(
    r"\bt\s*\(\s*(\d+(?:\.\d+)?)\s*\)\s*=\s*(-?\d+(?:\.\d+)?)\s*[,;]\s*p\s*([=<>])\s*(\.\d+|\d+\.\d+)",
    re.IGNORECASE,
)
STAT_F_RE = re.compile(
    r"\bF\s*\(\s*(\d+(?:\.\d+)?)\s*,\s*(\d+(?:\.\d+)?)\s*\)\s*=\s*(\d+(?:\.\d+)?)\s*[,;]\s*p\s*([=<>])\s*(\.\d+|\d+\.\d+)",
    re.IGNORECASE,
)
STAT_CHI2_RE = re.compile(
    r"(?:χ2|χ²|chi2|chi-square)\s*\(\s*(\d+(?:\.\d+)?)(?:\s*,\s*[Nn]\s*=\s*\d+)?\s*\)\s*=\s*(\d+(?:\.\d+)?)\s*[,;]\s*p\s*([=<>])\s*(\.\d+|\d+\.\d+)",
    re.IGNORECASE,
)


def _is_ci_context(header: str, row_label: str) -> bool:
    txt = f"{header} {row_label}".lower()
    if "iqr" in txt or "interquartile" in txt or "range" in txt:
        return False
    return ("ci" in re.findall(r"[a-z]+", txt)) or ("confidence interval" in txt) or ("95%" in txt)


def _grim_consistent(mean_str: str, n: int) -> bool:
    dec = len(mean_str.split(".")[1]) if "." in mean_str else 0
    if dec > 3 or n <= 0:
        return True
    target = float(mean_str)
    tol = 0.5 * (10 ** (-dec))
    low_int = math.floor(target * n - tol * n)
    high_int = math.ceil(target * n + tol * n)
    for k in range(max(0, low_int - 1), high_int + 2):
        if abs((k / n) - target) <= tol + 1e-9:
            return True
    return False


def _decimal_places_num(num_str: str) -> int:
    return len(num_str.split(".")[1]) if "." in num_str else 0


def _parse_pval_interval(cell: str) -> tuple[float, float, float] | None:
    """Parse p-value cell into (point, interval_low, interval_high) with +/-0.5 ULP."""
    m = PVAL_INTERVAL_RE.match(cell)
    if not m:
        return None
    op, num_str = m.group(1), m.group(2)
    val = float(num_str)
    if not (0.0 <= val <= 1.0):
        return None
    if op in ("<", "≤"):
        return (val, 0.0, val)
    if op in (">", "≥"):
        return (val, val, 1.0)
    tol = 0.5 * (10 ** (-_decimal_places_num(num_str)))
    return (val, max(0.0, val - tol), min(1.0, val + tol))


def _parse_mean_sd(
    cell: str,
    header: str,
    row_label: str,
    col_n: int | None,
) -> tuple[float, float, int, int] | None:
    """Parse mean +- SD or mean (SD) strictly excluding median(IQR) and n (%)."""
    ctx = f"{header} {row_label}".lower()
    if any(bad in ctx for bad in ("median", "iqr", "interquartile", "range", "95%", "ci")):
        return None

    m_pm = MEAN_PLUSMINUS_RE.match(cell)
    if m_pm:
        m_s, sd_s = m_pm.group(1), m_pm.group(2)
        return (float(m_s), float(sd_s), _decimal_places_num(m_s), _decimal_places_num(sd_s))

    m_par = MEAN_PAREN_SD_RE.match(cell)
    if m_par:
        if any(bad in ctx for bad in ("n (%)", "%", "event", "(n)", "no. of")):
            return None
        has_cont_cue = (
            "mean" in ctx
            or "sd" in ctx
            or any(hint in ctx for hint in CONTINUOUS_ROW_HINTS)
        )
        if not has_cont_cue:
            return None
        m_s, sd_s = m_par.group(1), m_par.group(2)
        m_val, sd_val = float(m_s), float(sd_s)
        # Disambiguate integer count(percent) like "12 (24.0)" if plausible for col_n
        if col_n and col_n > 0 and "." not in m_s and 0 <= m_val <= col_n:
            if abs(100.0 * m_val / col_n - sd_val) < 1.5 and "mean" not in ctx and "sd" not in ctx:
                return None
        return (m_val, sd_val, _decimal_places_num(m_s), _decimal_places_num(sd_s))

    return None


def _identify_arm_and_total_cols(
    table: TableData,
    col_ns: dict[int, int],
) -> tuple[int | None, list[int]]:
    """Return (total_col_or_None, deduplicated_arm_cols) excluding p-value, %, and event cols."""
    total_candidates: list[int] = []
    raw_arm_cols: list[int] = []
    for ci, n in sorted(col_ns.items()):
        if ci == 0 or ci >= len(table.headers):
            continue
        h = table.headers[ci]
        if _is_pure_pval_col(h):
            continue
        _, leaf = split_header_parts(h)
        if leaf in ("%", "percent", "pct", "event", "events"):
            continue
        if any(k in h.lower() for k in ("total", "overall", "all")):
            total_candidates.append(ci)
        else:
            raw_arm_cols.append(ci)

    arm_cols: list[int] = []
    seen_arm_keys: set[str] = set()
    for ci in raw_arm_cols:
        pref, leaf = split_header_parts(table.headers[ci])
        arm_key = pref if leaf in ("case", "cases", "n", "count", "counts") else f"{pref}|{leaf}"
        if arm_key not in seen_arm_keys:
            seen_arm_keys.add(arm_key)
            arm_cols.append(ci)

    total_col = total_candidates[0] if len(total_candidates) == 1 else None
    return total_col, arm_cols


def _extract_2x2_count(
    cell: str,
    header: str,
    row_label: str,
    N: int,
    allow_int_only: bool = True,
) -> int | None:
    """Extract binary count n (0 <= n <= N) only if percentage agrees with N (no missingness shift)."""
    m = N_PCT_RE.match(cell)
    if m:
        n_val = _to_int(m.group(1))
        pct_val = float(m.group(2))
        if not (0 <= n_val <= N) or N <= 0:
            return None
        if abs(100.0 * n_val / N - pct_val) > 1.5:
            return None
        return n_val
    if allow_int_only:
        ctx = f"{header} {row_label}".lower()
        if any(bad in ctx for bad in CONTINUOUS_ROW_HINTS):
            return None
        m2 = INT_ONLY_RE.match(cell)
        if m2:
            n_val = _to_int(m2.group(1))
            if 0 <= n_val <= N:
                return n_val
    return None


def _row_has_arm_counts(row_vals: list[str], arm1: int, arm2: int, N1: int, N2: int) -> bool:
    if arm1 >= len(row_vals) or arm2 >= len(row_vals):
        return False
    c1, c2 = row_vals[arm1].strip(), row_vals[arm2].strip()
    if not c1 or not c2:
        return False
    return bool(
        (N_PCT_RE.match(c1) or INT_ONLY_RE.match(c1))
        and (N_PCT_RE.match(c2) or INT_ONLY_RE.match(c2))
    )


def _arms_look_paired(h1: str, h2: str, table_meta: str) -> bool:
    """Return True when two arm columns look like paired dyad or pre/post within-subject comparisons."""
    hl1, hl2 = h1.lower(), h2.lower()
    cg_pat = re.compile(r"(?:caregiver|\bcg\b)", re.IGNORECASE)
    pwd_pat = re.compile(r"(?:patient|\bpwd\b|person with dementia|resident)", re.IGNORECASE)
    if (cg_pat.search(hl1) and pwd_pat.search(hl2)) or (cg_pat.search(hl2) and pwd_pat.search(hl1)):
        return True
    pre_pat = re.compile(r"\b(?:baseline|pre|t0|m0)\b", re.IGNORECASE)
    post_pat = re.compile(r"\b(?:follow[- ]?up|post|month|week|t1|m12|m24)\b", re.IGNORECASE)
    if (pre_pat.search(hl1) and post_pat.search(hl2)) or (pre_pat.search(hl2) and post_pat.search(hl1)):
        return True
    return bool(re.search(r"\b(?:paired|mcnemar|dyad)\b", table_meta, re.IGNORECASE))


def _cell_empty_or_dash(row_vals: list[str], col_i: int) -> bool:
    if col_i >= len(row_vals):
        return True
    v = row_vals[col_i].strip()
    return v in ("", "-", "—", "–", "NA", "N/A", "na")


def check_stats_table(table: TableData) -> list[Finding]:
    findings: list[Finding] = []
    if not table.headers or not table.rows:
        return findings

    col_ns = parse_group_ns(table)
    p_cols = [
        ci for ci, h in enumerate(table.headers)
        if ci > 0 and _is_pure_pval_col(h)
    ]
    raw_p_cols = [
        ci for ci in p_cols
        if not any(k in table.headers[ci].lower() for k in ("adj", "fdr", "q-val", "q val", "corrected"))
    ]
    total_col, arm_cols = _identify_arm_and_total_cols(table, col_ns)
    valid_total_arms = (
        total_col is not None
        and len(arm_cols) >= 2
        and sum(col_ns[a] for a in arm_cols) == col_ns[total_col]
    )
    table_meta = f"{table.caption} {table.footnotes}"
    table_has_model_or_nonparam = bool(_NON_RAW_MODEL_RE.search(table_meta))
    table_has_effect_col = any(
        any(k in h.lower() for k in ("odds ratio", "hazard ratio", "risk ratio", "between group difference", "between-group difference", "mean difference", "lsm"))
        for h in table.headers
    )
    table_has_se_cue = bool(_SE_CUE_RE.search(table_meta))
    single_raw_p_col = raw_p_cols[0] if len(raw_p_cols) == 1 else None
    current_subhdr_is_modeled = False
    current_ci_subhdr = ""

    for row_i, row_vals in enumerate(table.rows):
        row_label = row_vals[0].strip() if row_vals else ""
        effective_row_label = row_label or (row_vals[1].strip() if len(row_vals) > 1 and 1 not in col_ns else "")
        rl_low = effective_row_label.lower()

        row_txt_all = " ".join(c.strip() for c in row_vals if c.strip()).lower()
        if any(k in row_txt_all for k in ("97.5% ci", "99% ci", "90% ci", "95% ci")):
            current_ci_subhdr = row_txt_all

        if len(arm_cols) == 2 and arm_cols[0] < len(row_vals) and arm_cols[1] < len(row_vals):
            row_txt = row_txt_all
            is_subhdr = (
                (_cell_empty_or_dash(row_vals, single_raw_p_col) if single_raw_p_col is not None else True)
                and (
                    (_cell_empty_or_dash(row_vals, arm_cols[0]) and _cell_empty_or_dash(row_vals, arm_cols[1]))
                    or any(k in row_txt for k in ("odds ratio", "hazard ratio", "risk ratio", "lsm", "95% ci", "97.5% ci", "change from baseline"))
                )
            )
            if is_subhdr:
                if _NON_RAW_MODEL_RE.search(row_txt) or any(
                    k in row_txt for k in ("odds ratio", "hazard ratio", "risk ratio", "lsm", "95% ci", "97.5% ci")
                ):
                    current_subhdr_is_modeled = True
                elif "baseline" in row_txt and "change" not in row_txt:
                    current_subhdr_is_modeled = False

        row_cis: list[tuple[int, float | None, float, float, str, int, int, int]] = []
        for col_i, raw in enumerate(row_vals):
            if col_i == 0 or col_i >= len(table.headers):
                continue
            cell = raw.strip()
            if not cell:
                continue

            if _is_ci_context(table.headers[col_i], row_label):
                hl = table.headers[col_i].lower()
                header_is_pval_ci = hl.startswith("p value") or hl.startswith("p-value") or hl.startswith("p ")
                m = CI_PAIR_RE.match(cell) or CI_DASH_RE.match(cell)
                if m:
                    est = None if header_is_pval_ci else (float(m.group(1)) if m.group(1) is not None else None)
                    low = float(m.group(2))
                    high = float(m.group(3))
                    if low > high:
                        findings.append(
                            Finding(
                                severity="HARD_ERROR",
                                check_id="ci_order_inverted",
                                table_idx=table.table_idx,
                                row_idx=row_i,
                                col_idx=col_i,
                                row_label=row_label,
                                col_label=table.headers[col_i],
                                cell_value=cell,
                                detail=f"Confidence interval lower bound ({low}) > upper bound ({high}).",
                            )
                        )
                    elif est is not None and (est < low - 1e-4 or est > high + 1e-4):
                        findings.append(
                            Finding(
                                severity="HARD_ERROR",
                                check_id="estimate_outside_ci",
                                table_idx=table.table_idx,
                                row_idx=row_i,
                                col_idx=col_i,
                                row_label=row_label,
                                col_label=table.headers[col_i],
                                cell_value=cell,
                                detail=f"Point estimate {est} lies outside its reported CI [{low}, {high}].",
                            )
                        )
                    else:
                        d_est = _decimal_places_num(m.group(1)) if m.group(1) is not None else 0
                        d_low = _decimal_places_num(m.group(2))
                        d_high = _decimal_places_num(m.group(3))
                        row_cis.append((col_i, est, low, high, cell, d_est, d_low, d_high))

            # GRIM soft check on integer cognitive scales (MMSE / MoCA) when N <= 100
            N = col_ns.get(col_i, 0)
            if 5 <= N <= 100 and ("mmse" in rl_low or "moca" in rl_low) and "change" not in rl_low:
                ms = MEAN_SD_RE.match(cell)
                if ms and not _grim_consistent(ms.group(1), N):
                    findings.append(
                        Finding(
                            severity="SOFT_CHECK",
                            check_id="grim_integer_scale",
                            table_idx=table.table_idx,
                            row_idx=row_i,
                            col_idx=col_i,
                            row_label=row_label,
                            col_label=table.headers[col_i],
                            cell_value=cell,
                            detail=f"Mean {ms.group(1)} is inconsistent with integer scale & N={N} (could reflect imputed/ITT mean or completer sub-N).",
                            confidence="low",
                        )
                    )

        # Check 17 (Altman-Bland CI-implied p-value) & CI-vs-p discordance
        if len(row_cis) == 1 and len(p_cols) == 1:
            ci_col, est_val, low, high, ci_cell, d_est, d_low, d_high = row_cis[0]
            p_col = p_cols[0]
            if p_col < len(row_vals):
                p_cell_raw = row_vals[p_col].strip()
                p_int = _parse_pval_interval(p_cell_raw)
                ctx_ci = f"{table.headers[ci_col]} {effective_row_label} {current_ci_subhdr}".lower()
                ctx_all = f"{table_meta} {table.headers[ci_col]} {table.headers[p_col]} {effective_row_label} {current_ci_subhdr}".lower()
                is_ratio = any(k in ctx_ci for k in ("odds ratio", "hazard ratio", "risk ratio", "relative risk", "irr", " or ", " hr ", " rr "))
                is_add = any(k in ctx_ci for k in ("difference", "diff", "change", "beta", "mean diff", "lsm"))

                fired_ab = False
                exclude_mods = (
                    "90%", "97.5%", "99%", "bonferroni", "holm", "hochberg", "fdr", "benjamini",
                    "bootstrap", "exact", "clopper", "wilson", "hodges", "adj", "q-val", "q val",
                    "corrected", "anova", "between-group", "correlation", "intraclass", "icc",
                    "kappa", "cronbach", "trend",
                )
                if (
                    p_int is not None
                    and est_val is not None
                    and low < high
                    and "95%" in ctx_ci
                    and not any(mod in ctx_all for mod in exclude_mods)
                    and (is_ratio or is_add)
                ):
                    rep_p, rep_low, rep_high = p_int
                    t_e = 0.5 * (10 ** (-d_est))
                    t_l = 0.5 * (10 ** (-d_low))
                    t_h = 0.5 * (10 ** (-d_high))
                    ok_scale = True
                    if is_ratio:
                        if low <= 0 or est_val <= 0 or high <= 0 or (low - t_l) <= 0 or (est_val - t_e) <= 0:
                            ok_scale = False
                        else:
                            est_lo, est_hi = math.log(est_val - t_e), math.log(est_val + t_e)
                            lo_lo, lo_hi = math.log(low - t_l), math.log(low + t_l)
                            hi_lo, hi_hi = math.log(high - t_h), math.log(high + t_h)
                    else:
                        est_lo, est_hi = est_val - t_e, est_val + t_e
                        lo_lo, lo_hi = low - t_l, low + t_l
                        hi_lo, hi_hi = high - t_h, high + t_h

                    if ok_scale:
                        e_mid = 0.5 * (est_lo + est_hi)
                        w_mid = 0.5 * ((hi_lo + hi_hi) - (lo_lo + lo_hi))
                        is_sym = w_mid > 1e-6 and abs(e_mid - 0.25 * (lo_lo + lo_hi + hi_lo + hi_hi)) <= 0.15 * w_mid + 0.02
                        if is_sym:
                            abs_e_max = max(abs(est_lo), abs(est_hi))
                            abs_e_min = 0.0 if (est_lo <= 0.0 <= est_hi) else min(abs(est_lo), abs(est_hi))
                            w_min = max(1e-9, hi_lo - lo_hi)
                            w_max = max(w_min, hi_hi - lo_lo)
                            se_min = w_min / (2.0 * 2.22814)
                            se_max = w_max / (2.0 * 1.95996)
                            p_min = max(0.0, float(2.0 * stats.norm.sf(abs_e_max / max(1e-9, se_min))))
                            p_max = 1.0 if abs_e_min == 0.0 else min(1.0, float(2.0 * stats.t.sf(abs_e_min / max(1e-9, se_max), df=10)))
                            gap = 0.0
                            if rep_high < p_min:
                                gap = p_min - rep_high
                            elif rep_low > p_max:
                                gap = rep_low - p_max
                            if gap > 0.0 and ((rep_high < 0.05 and p_min > 0.15) or (rep_low > 0.15 and p_max < 0.005) or gap > 0.25):
                                findings.append(
                                    Finding(
                                        severity="HARD_ERROR",
                                        check_id="ci_implied_pvalue_mismatch",
                                        table_idx=table.table_idx,
                                        row_idx=row_i,
                                        col_idx=ci_col,
                                        also_col_idx=p_col,
                                        row_label=effective_row_label,
                                        col_label=table.headers[ci_col],
                                        cell_value=f"{ci_cell} | p={p_cell_raw}",
                                        detail=(
                                            f"95% CI {ci_cell} implies two-sided Wald/t p in [{p_min:.4f}, {p_max:.4f}], "
                                            f"irreconcilable with reported p={p_cell_raw}."
                                        ),
                                    )
                                )
                                fired_ab = True

                pm = PVAL_RE.match(p_cell_raw)
                if not fired_ab and pm:
                    pv = float(pm.group(1))
                    ctx = f"{table.headers[ci_col]} {effective_row_label}".lower()
                    null_val = 1.0 if is_ratio else (0.0 if is_add else None)
                    if null_val is not None:
                        width = max(1e-6, high - low)
                        if (low > null_val + 0.05 * width or high < null_val - 0.05 * width) and pv > 0.10:
                            findings.append(
                                Finding(
                                    severity="SOFT_CHECK",
                                    check_id="ci_pvalue_discordance",
                                    table_idx=table.table_idx,
                                    row_idx=row_i,
                                    col_idx=ci_col,
                                    also_col_idx=p_col,
                                    row_label=effective_row_label,
                                    col_label=table.headers[ci_col],
                                    cell_value=f"{ci_cell} | p={pv}",
                                    detail=f"95% CI [{low}, {high}] excludes null={null_val}, yet p={pv} > 0.10 (may reflect multiplicity adjustment).",
                                    confidence="medium",
                                )
                            )
                        elif (low < null_val - 0.05 * width and high > null_val + 0.05 * width) and pv < 0.01:
                            findings.append(
                                Finding(
                                    severity="SOFT_CHECK",
                                    check_id="ci_pvalue_discordance",
                                    table_idx=table.table_idx,
                                    row_idx=row_i,
                                    col_idx=ci_col,
                                    also_col_idx=p_col,
                                    row_label=effective_row_label,
                                    col_label=table.headers[ci_col],
                                    cell_value=f"{ci_cell} | p={pv}",
                                    detail=f"95% CI [{low}, {high}] includes null={null_val}, yet p={pv} < 0.01.",
                                    confidence="medium",
                                )
                            )

        # Check 14: Total pooled mean must lie within [min(arm_means), max(arm_means)] (+ ULP)
        if (
            valid_total_arms
            and total_col is not None
            and total_col < len(row_vals)
            and all(a < len(row_vals) for a in arm_cols)
            and not any(k in rl_low for k in ("sum", "event", "death", "median", "iqr", "odds", "hazard", "risk ratio", "p value", "p-value", "n (%)"))
        ):
            tot_parsed = _parse_mean_sd(row_vals[total_col].strip(), table.headers[total_col], row_label, col_ns[total_col])
            arm_parsed = [
                _parse_mean_sd(row_vals[a].strip(), table.headers[a], row_label, col_ns[a])
                for a in arm_cols
            ]
            if tot_parsed is not None and all(p is not None for p in arm_parsed):
                m_tot, _, dm_tot, _ = tot_parsed
                tol_tot = 0.5 * (10 ** (-dm_tot))
                arm_vals = [p for p in arm_parsed if p is not None]
                arm_tols = [0.5 * (10 ** (-p[2])) for p in arm_vals]
                min_arm = min(p[0] - t for p, t in zip(arm_vals, arm_tols))
                max_arm = max(p[0] + t for p, t in zip(arm_vals, arm_tols))
                if m_tot + tol_tot < min_arm - 0.01 or m_tot - tol_tot > max_arm + 0.01:
                    arm_desc = ", ".join(f"{table.headers[a]}={p[0]}" for a, p in zip(arm_cols, arm_vals))
                    findings.append(
                        Finding(
                            severity="HARD_ERROR",
                            check_id="total_mean_impossible",
                            table_idx=table.table_idx,
                            row_idx=row_i,
                            col_idx=total_col,
                            row_label=row_label,
                            col_label=table.headers[total_col],
                            cell_value=f"Total={row_vals[total_col].strip()} | {arm_desc}",
                            detail=(
                                f"Reported Total mean ({m_tot}) lies outside the range of arm means "
                                f"[{min_arm:.3f}, {max_arm:.3f}], which is impossible for any pooled average."
                            ),
                        )
                    )
                else:
                    n_tot = col_ns[total_col]
                    exp_mean = sum(col_ns[a] * p[0] for a, p in zip(arm_cols, arm_vals)) / n_tot
                    exp_low = sum(col_ns[a] * (p[0] - t) for a, p, t in zip(arm_cols, arm_vals, arm_tols)) / n_tot
                    exp_high = sum(col_ns[a] * (p[0] + t) for a, p, t in zip(arm_cols, arm_vals, arm_tols)) / n_tot
                    soft_margin = max(0.25, 0.01 * max(abs(exp_mean), 1.0))
                    if m_tot + tol_tot < exp_low - soft_margin or m_tot - tol_tot > exp_high + soft_margin:
                        arm_desc = ", ".join(f"{table.headers[a]}={p[0]} (N={col_ns[a]})" for a, p in zip(arm_cols, arm_vals))
                        findings.append(
                            Finding(
                                severity="SOFT_CHECK",
                                check_id="total_weighted_mean_mismatch",
                                table_idx=table.table_idx,
                                row_idx=row_i,
                                col_idx=total_col,
                                row_label=effective_row_label,
                                col_label=table.headers[total_col],
                                cell_value=f"Total={row_vals[total_col].strip()} | {arm_desc}",
                                detail=f"Reported Total mean ({m_tot}) differs from N-weighted mean ({exp_mean:.2f}); may reflect item missingness.",
                                confidence="medium",
                            )
                        )
                    elif (
                        not table_has_se_cue
                        and not _SE_CUE_RE.search(
                            f"{effective_row_label} " + " ".join(table.headers[c] for c in [total_col, *arm_cols])
                        )
                        and n_tot >= 4
                        and all(col_ns[a] >= 2 for a in arm_cols)
                        and tot_parsed[1] > 0
                        and all(p[1] > 0 for p in arm_vals)
                        and m_tot + tol_tot >= exp_low - 0.15
                        and m_tot - tol_tot <= exp_high + 0.15
                    ):
                        # Check 18: Law of Total Variance for pooled SD across +/-0.5 ULP corners
                        sd_tot, dsd_tot = tot_parsed[1], tot_parsed[3]
                        tol_sd_tot = 0.5 * (10 ** (-dsd_tot))
                        tol_exp = max(arm_tols)
                        ss_w_low = sum(
                            (col_ns[a] - 1) * (max(1e-6, p[1] - 0.5 * (10 ** (-p[3]))) ** 2)
                            for a, p in zip(arm_cols, arm_vals)
                        )
                        ss_w_high = sum(
                            (col_ns[a] - 1) * ((p[1] + 0.5 * (10 ** (-p[3]))) ** 2)
                            for a, p in zip(arm_cols, arm_vals)
                        )
                        ss_b_min = sum(
                            col_ns[a] * (max(0.0, abs(p[0] - exp_mean) - t - tol_exp) ** 2)
                            for a, p, t in zip(arm_cols, arm_vals, arm_tols)
                        )
                        ss_b_max = sum(
                            col_ns[a] * ((abs(p[0] - exp_mean) + t + tol_exp) ** 2)
                            for a, p, t in zip(arm_cols, arm_vals, arm_tols)
                        )
                        sd_exp_low = math.sqrt((ss_w_low + ss_b_min) / (n_tot - 1))
                        sd_exp_high = math.sqrt((ss_w_high + ss_b_max) / (n_tot - 1))
                        hard_pad_low = max(0.5, 0.20 * sd_exp_low)
                        hard_pad_high = max(0.5, 0.20 * sd_exp_high)
                        arm_sd_desc = ", ".join(f"{table.headers[a]}={p[0]}±{p[1]}" for a, p in zip(arm_cols, arm_vals))
                        if sd_tot + tol_sd_tot < sd_exp_low - hard_pad_low or sd_tot - tol_sd_tot > sd_exp_high + hard_pad_high:
                            findings.append(
                                Finding(
                                    severity="HARD_ERROR",
                                    check_id="total_sd_impossible",
                                    table_idx=table.table_idx,
                                    row_idx=row_i,
                                    col_idx=total_col,
                                    row_label=effective_row_label,
                                    col_label=table.headers[total_col],
                                    cell_value=f"Total={row_vals[total_col].strip()} | {arm_sd_desc}",
                                    detail=(
                                        f"Reported Total SD ({sd_tot}) violates pooled ANOVA Law of Total Variance: "
                                        f"exact pooled SD lies in [{sd_exp_low:.3f}, {sd_exp_high:.3f}]."
                                    ),
                                )
                            )
                        elif sd_tot + tol_sd_tot < sd_exp_low - 0.3 or sd_tot - tol_sd_tot > sd_exp_high + 0.3:
                            findings.append(
                                Finding(
                                    severity="SOFT_CHECK",
                                    check_id="total_sd_mismatch_minor",
                                    table_idx=table.table_idx,
                                    row_idx=row_i,
                                    col_idx=total_col,
                                    row_label=effective_row_label,
                                    col_label=table.headers[total_col],
                                    cell_value=f"Total={row_vals[total_col].strip()} | {arm_sd_desc}",
                                    detail=(
                                        f"Reported Total SD ({sd_tot}) slightly outside pooled SD interval "
                                        f"[{sd_exp_low:.3f}, {sd_exp_high:.3f}]."
                                    ),
                                    confidence="medium",
                                )
                            )

        # Checks 15 & 16 require strictly 2 independent arm columns (N >= 5) and 1 unadjusted p-value column
        if (
            len(arm_cols) == 2
            and single_raw_p_col is not None
            and single_raw_p_col < len(row_vals)
            and not table_has_model_or_nonparam
            and not table_has_effect_col
            and not current_subhdr_is_modeled
        ):
            a1, a2 = arm_cols[0], arm_cols[1]
            n1, n2 = col_ns[a1], col_ns[a2]
            if n1 >= 5 and n2 >= 5 and a1 < len(row_vals) and a2 < len(row_vals):
                p_cell = row_vals[single_raw_p_col].strip()
                p_parsed = _parse_pval_interval(p_cell)
                row_is_modeled = bool(_NON_RAW_MODEL_RE.search(f"{effective_row_label} {table.headers[single_raw_p_col]}"))
                row_has_ci_col = any(
                    col_i not in (0, a1, a2, single_raw_p_col)
                    and bool(CI_PAIR_RE.match(cell.strip()) or CI_DASH_RE.match(cell.strip()))
                    for col_i, cell in enumerate(row_vals)
                )
                h1, h2 = table.headers[a1], table.headers[a2]
                arms_paired = _arms_look_paired(h1, h2, table_meta)
                if p_parsed is not None and not row_is_modeled and not row_has_ci_col and not arms_paired:
                    rep_p, rep_low, rep_high = p_parsed
                    c1, c2 = row_vals[a1].strip(), row_vals[a2].strip()

                    # Check 15: pvalue_from_mean_sd_mismatch (Student + Welch over +/-0.5 ULP box)
                    has_se_cue = table_has_se_cue or bool(_SE_CUE_RE.search(f"{effective_row_label} {h1} {h2}"))
                    ms1 = None if has_se_cue else _parse_mean_sd(c1, h1, effective_row_label, n1)
                    ms2 = None if has_se_cue else _parse_mean_sd(c2, h2, effective_row_label, n2)
                    if ms1 is not None and ms2 is not None and ms1[1] > 0 and ms2[1] > 0:
                        m1, sd1, dm1, ds1 = ms1
                        m2, sd2, dm2, ds2 = ms2
                        tol_m = 0.5 * (10 ** (-dm1)) + 0.5 * (10 ** (-dm2))
                        tol_s1 = 0.5 * (10 ** (-ds1))
                        tol_s2 = 0.5 * (10 ** (-ds2))
                        dm_raw = abs(m1 - m2)
                        dm_min = max(0.0, dm_raw - tol_m)
                        dm_max = dm_raw + tol_m
                        s1_min, s1_max = max(1e-6, sd1 - tol_s1), sd1 + tol_s1
                        s2_min, s2_max = max(1e-6, sd2 - tol_s2), sd2 + tol_s2

                        p_cands_low = [
                            float(stats.ttest_ind_from_stats(0.0, s1_min, n1, dm_max, s2_min, n2, equal_var=eq).pvalue)
                            for eq in (True, False)
                        ]
                        if dm_min == 0.0:
                            p_cands_high = [1.0]
                        else:
                            p_cands_high = [
                                float(stats.ttest_ind_from_stats(0.0, s1_max, n1, dm_min, s2_max, n2, equal_var=eq).pvalue)
                                for eq in (True, False)
                            ]
                        p_min = max(0.0, min(p_cands_low))
                        p_max = min(1.0, max(p_cands_high))

                        if rep_high < p_min:
                            gap = p_min - rep_high
                            if (rep_high < 0.05 and p_min > 0.12) or gap > 0.15:
                                findings.append(
                                    Finding(
                                        severity="HARD_ERROR",
                                        check_id="pvalue_from_mean_sd_mismatch",
                                        table_idx=table.table_idx,
                                        row_idx=row_i,
                                        col_idx=single_raw_p_col,
                                        also_col_idx=a1,
                                        row_label=effective_row_label,
                                        col_label=table.headers[single_raw_p_col],
                                        cell_value=f"{c1} vs {c2} | p={p_cell}",
                                        detail=(
                                            f"Summary stats ({m1}±{sd1}, N={n1} vs {m2}±{sd2}, N={n2}) yield two-sided "
                                            f"t-test p in [{p_min:.4f}, {p_max:.4f}] across Student/Welch & rounding, "
                                            f"irreconcilable with reported p={p_cell}."
                                        ),
                                    )
                                )
                            elif gap > 0.03 or (rep_high < 0.05 <= p_min):
                                findings.append(
                                    Finding(
                                        severity="SOFT_CHECK",
                                        check_id="pvalue_from_mean_sd_mismatch_minor",
                                        table_idx=table.table_idx,
                                        row_idx=row_i,
                                        col_idx=single_raw_p_col,
                                        also_col_idx=a1,
                                        row_label=effective_row_label,
                                        col_label=table.headers[single_raw_p_col],
                                        cell_value=f"{c1} vs {c2} | p={p_cell}",
                                        detail=(
                                            f"Summary t-test p in [{p_min:.4f}, {p_max:.4f}] vs reported p={p_cell} "
                                            f"(could reflect unstated covariate adjustment or subgroup N)."
                                        ),
                                        confidence="medium",
                                    )
                                )
                        elif rep_low > p_max:
                            gap = rep_low - p_max
                            if rep_low > 0.10 and p_max < 0.001:
                                findings.append(
                                    Finding(
                                        severity="HARD_ERROR",
                                        check_id="pvalue_from_mean_sd_mismatch",
                                        table_idx=table.table_idx,
                                        row_idx=row_i,
                                        col_idx=single_raw_p_col,
                                        also_col_idx=a1,
                                        row_label=effective_row_label,
                                        col_label=table.headers[single_raw_p_col],
                                        cell_value=f"{c1} vs {c2} | p={p_cell}",
                                        detail=(
                                            f"Summary stats ({m1}±{sd1}, N={n1} vs {m2}±{sd2}, N={n2}) yield p <= {p_max:.4f}, "
                                            f"irreconcilable with reported non-significant p={p_cell}."
                                        ),
                                    )
                                )
                            elif (rep_low > 0.10 and p_max < 0.02) or gap > 0.04 or (p_max < 0.05 <= rep_low):
                                findings.append(
                                    Finding(
                                        severity="SOFT_CHECK",
                                        check_id="pvalue_from_mean_sd_mismatch_minor",
                                        table_idx=table.table_idx,
                                        row_idx=row_i,
                                        col_idx=single_raw_p_col,
                                        also_col_idx=a1,
                                        row_label=effective_row_label,
                                        col_label=table.headers[single_raw_p_col],
                                        cell_value=f"{c1} vs {c2} | p={p_cell}",
                                        detail=(
                                            f"Summary t-test p in [{p_min:.4f}, {p_max:.4f}] vs reported p={p_cell} "
                                            f"(could reflect unstated missing data or non-parametric test)."
                                        ),
                                        confidence="medium",
                                    )
                                )

                    # Check 16: pvalue_from_2x2_mismatch (strictly standalone binary rows, RxC guarded)
                    elif ms1 is None and ms2 is None:
                        prev_is_rxc_sibling = (
                            row_i > 0
                            and _cell_empty_or_dash(table.rows[row_i - 1], single_raw_p_col)
                            and _row_has_arm_counts(table.rows[row_i - 1], a1, a2, n1, n2)
                        )
                        next_is_rxc_sibling = (
                            row_i + 1 < len(table.rows)
                            and _cell_empty_or_dash(table.rows[row_i + 1], single_raw_p_col)
                            and _row_has_arm_counts(table.rows[row_i + 1], a1, a2, n1, n2)
                        )
                        # Guard rowspan-expanded RxC p-values: identical p shared across an empty-arm parent or >=3 contiguous rows
                        same_p_run = 1
                        k_up = row_i - 1
                        has_same_p_empty_parent = False
                        while k_up >= 0 and single_raw_p_col < len(table.rows[k_up]) and table.rows[k_up][single_raw_p_col].strip() == p_cell:
                            same_p_run += 1
                            if _cell_empty_or_dash(table.rows[k_up], a1) and _cell_empty_or_dash(table.rows[k_up], a2):
                                has_same_p_empty_parent = True
                            k_up -= 1
                        k_dn = row_i + 1
                        while k_dn < len(table.rows) and single_raw_p_col < len(table.rows[k_dn]) and table.rows[k_dn][single_raw_p_col].strip() == p_cell:
                            same_p_run += 1
                            k_dn += 1
                        is_rowspan_rxc = has_same_p_empty_parent or same_p_run >= 3
                        if not prev_is_rxc_sibling and not next_is_rxc_sibling and not is_rowspan_rxc:
                            k1 = _extract_2x2_count(c1, h1, effective_row_label, n1)
                            k2 = _extract_2x2_count(c2, h2, effective_row_label, n2)
                            if k1 is not None and k2 is not None:
                                obs = [[k1, n1 - k1], [k2, n2 - k2]]
                                try:
                                    p_chi = float(stats.chi2_contingency(obs, correction=False).pvalue)
                                    p_yates = float(stats.chi2_contingency(obs, correction=True).pvalue)
                                    p_fisher = float(stats.fisher_exact(obs, alternative="two-sided").pvalue)
                                except ValueError:
                                    p_chi = p_yates = p_fisher = 1.0
                                p_min = max(0.0, min(p_chi, p_yates, p_fisher))
                                p_max = min(1.0, max(p_chi, p_yates, p_fisher))

                                gap = 0.0
                                if rep_high < p_min:
                                    gap = p_min - rep_high
                                elif rep_low > p_max:
                                    gap = rep_low - p_max

                                if gap > 0.0:
                                    is_hard = (
                                        gap > 0.15
                                        or (rep_high < 0.05 and p_min > 0.12)
                                        or (rep_low > 0.10 and p_max < 0.01)
                                    )
                                    if is_hard:
                                        findings.append(
                                            Finding(
                                                severity="HARD_ERROR",
                                                check_id="pvalue_from_2x2_mismatch",
                                                table_idx=table.table_idx,
                                                row_idx=row_i,
                                                col_idx=single_raw_p_col,
                                                also_col_idx=a1,
                                                row_label=effective_row_label,
                                                col_label=table.headers[single_raw_p_col],
                                                cell_value=f"{k1}/{n1} vs {k2}/{n2} | p={p_cell}",
                                                detail=(
                                                    f"2x2 table ({k1}/{n1} vs {k2}/{n2}) yields two-sided p in "
                                                    f"[{p_min:.4f}, {p_max:.4f}] (Pearson/Yates/Fisher), irreconcilable with p={p_cell}."
                                                ),
                                            )
                                        )
                                    elif gap > 0.03 or (rep_high < 0.05 <= p_min) or (p_max < 0.05 <= rep_low):
                                        findings.append(
                                            Finding(
                                                severity="SOFT_CHECK",
                                                check_id="pvalue_from_2x2_mismatch_minor",
                                                table_idx=table.table_idx,
                                                row_idx=row_i,
                                                col_idx=single_raw_p_col,
                                                also_col_idx=a1,
                                                row_label=effective_row_label,
                                                col_label=table.headers[single_raw_p_col],
                                                cell_value=f"{k1}/{n1} vs {k2}/{n2} | p={p_cell}",
                                                detail=(
                                                    f"2x2 p in [{p_min:.4f}, {p_max:.4f}] vs reported p={p_cell}."
                                                ),
                                                confidence="medium",
                                            )
                                        )

    return findings


def check_inline_stats(full_text: str) -> list[Finding]:
    findings: list[Finding] = []

    def eval_p(stat_label: str, raw: str, calc_p: float, op: str, p_str: str) -> None:
        rep_p = float(p_str)
        if op == "=":
            diff = abs(calc_p - rep_p)
            crosses_05 = (calc_p < 0.05) != (rep_p < 0.05)
            if crosses_05 or diff > 0.02:
                findings.append(
                    Finding(
                        severity="HARD_ERROR",
                        check_id="statcheck_p_mismatch",
                        table_idx=-1,
                        row_idx=-1,
                        col_idx=-1,
                        row_label=f"Inline {stat_label}",
                        col_label="Full Text",
                        cell_value=raw,
                        detail=f"Reported p={rep_p}, recalculated two-tailed p={calc_p:.4f} (diff={diff:.4f}).",
                    )
                )
            elif diff > 0.005:
                findings.append(
                    Finding(
                        severity="SOFT_CHECK",
                        check_id="statcheck_p_mismatch",
                        table_idx=-1,
                        row_idx=-1,
                        col_idx=-1,
                        row_label=f"Inline {stat_label}",
                        col_label="Full Text",
                        cell_value=raw,
                        detail=f"Reported p={rep_p}, recalculated two-tailed p={calc_p:.4f} (diff={diff:.4f}).",
                        confidence="medium",
                    )
                )
        elif op == "<" and calc_p >= rep_p + 1e-4:
            findings.append(
                Finding(
                    severity="HARD_ERROR",
                    check_id="statcheck_inequality_violation",
                    table_idx=-1,
                    row_idx=-1,
                    col_idx=-1,
                    row_label=f"Inline {stat_label}",
                    col_label="Full Text",
                    cell_value=raw,
                    detail=f"Reported p < {rep_p}, but recalculated p={calc_p:.4f}.",
                )
            )
        elif op == ">" and calc_p <= rep_p - 1e-4:
            findings.append(
                Finding(
                    severity="HARD_ERROR",
                    check_id="statcheck_inequality_violation",
                    table_idx=-1,
                    row_idx=-1,
                    col_idx=-1,
                    row_label=f"Inline {stat_label}",
                    col_label="Full Text",
                    cell_value=raw,
                    detail=f"Reported p > {rep_p}, but recalculated p={calc_p:.4f}.",
                )
            )

    for m in STAT_T_RE.finditer(full_text):
        df_val, t_val = float(m.group(1)), float(m.group(2))
        if df_val > 0:
            eval_p("t-test", m.group(0), float(2.0 * stats.t.sf(abs(t_val), df_val)), m.group(3), m.group(4))

    for m in STAT_F_RE.finditer(full_text):
        df1, df2, f_val = float(m.group(1)), float(m.group(2)), float(m.group(3))
        if df1 > 0 and df2 > 0 and f_val >= 0:
            eval_p("F-test", m.group(0), float(stats.f.sf(f_val, df1, df2)), m.group(4), m.group(5))

    for m in STAT_CHI2_RE.finditer(full_text):
        df_val, chi_val = float(m.group(1)), float(m.group(2))
        if df_val > 0 and chi_val >= 0:
            eval_p("chi2-test", m.group(0), float(stats.chi2.sf(chi_val, df_val)), m.group(3), m.group(4))

    return findings
