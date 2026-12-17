"""ClinicalTrials.gov API v2 cross-checks: status, results timeliness, registration timing, and outcome integrity."""
from __future__ import annotations

from datetime import date
import re
from typing import Any

from engine.models import Finding, RegistrySummary

REF_TODAY = date(2026, 12, 13)

SECONDARY_TITLE_TERMS = (
    "secondary analysis",
    "post-hoc",
    "post hoc",
    "exploratory",
    "substudy",
    "sub-study",
    "subgroup",
    "biomarker",
    "safety",
    "extension",
    "follow-up",
    "follow up",
    "pooled",
    "cost-effectiveness",
    "qualitative",
    "mechanism",
    "imaging",
    "pharmacokinetic",
)

OUTCOME_STOPWORDS = frozenset({
    "the", "of", "from", "to", "at", "in", "on", "with", "by", "for", "and", "or", "as", "per",
    "an", "is", "are", "was", "were", "be", "that", "this", "than", "vs", "versus",
    "change", "changes", "score", "scores", "baseline", "week", "weeks", "month", "months",
    "day", "days", "year", "years", "hour", "hours", "minute", "minutes",
    "participant", "participants", "subject", "subjects", "patient", "patients",
    "number", "percentage", "percent", "proportion", "rate", "rates", "ratio", "mean", "median",
    "total", "average", "overall", "all", "any", "measure", "measured", "measurement",
    "outcome", "outcomes", "primary", "endpoint", "endpoints", "evaluation", "assessment",
    "assess", "assessed", "study", "trial", "effect", "effects", "difference", "differences",
    "safety", "efficacy", "tolerability", "visit", "visits", "follow", "period", "time", "timeframe",
    "group", "groups", "arm", "arms", "treatment", "placebo", "active", "control",
    "after", "before", "during", "between", "up", "scale", "test", "level", "levels",
    "concentration", "volume", "status", "event", "events", "adverse", "serious", "incidence",
})

EXACT_DATE_RE = re.compile(r"^(\d{4})-(\d{2})-(\d{2})$")
MONTH_DATE_RE = re.compile(r"^(\d{4})-(\d{2})$")
ACRONYM_RE = re.compile(r"\b[A-Z][A-Za-z0-9]*(?:-[A-Za-z0-9]+)+\b|\b[A-Z]{2,}[0-9]*\b")


def _parse_iso_date(raw: str | None) -> tuple[date | None, bool]:
    """Parse YYYY-MM-DD (exact) or YYYY-MM (month-only) ISO dates safely."""
    s = (raw or "").strip()[:10]
    if not s:
        return None, False
    m = EXACT_DATE_RE.match(s)
    if m:
        try:
            return date(int(m.group(1)), int(m.group(2)), int(m.group(3))), False
        except ValueError:
            return None, False
    mm = MONTH_DATE_RE.match(s[:7])
    if mm:
        try:
            return date(int(mm.group(1)), int(mm.group(2)), 1), True
        except ValueError:
            return None, False
    return None, False


def _norm_tokens(text: str) -> set[str]:
    words = re.findall(r"[a-z0-9]{2,}", (text or "").lower())
    core = {w for w in words if w not in OUTCOME_STOPWORDS}
    return core if core else set(words)


def _jaccard(a: set[str], b: set[str]) -> float:
    if not a or not b:
        return 0.0
    return len(a & b) / len(a | b)


def _distinctive_tokens(measure: str) -> list[str]:
    tokens: list[str] = []
    seen: set[str] = set()
    for m in ACRONYM_RE.findall(measure or ""):
        low = m.lower()
        if low not in OUTCOME_STOPWORDS and low not in seen:
            seen.add(low)
            tokens.append(low)
    for w in re.findall(r"[a-z0-9]+(?:-[a-z0-9]+)*", (measure or "").lower()):
        if len(w) >= 4 and w not in OUTCOME_STOPWORDS and not w.isdigit() and w not in seen:
            seen.add(w)
            tokens.append(w)
    return tokens


def _token_in_text(tok: str, text_low: str, text_alnum: str) -> bool:
    if re.search(rf"(?<![a-z0-9]){re.escape(tok)}(?![a-z0-9])", text_low):
        return True
    tok_norm = re.sub(r"[^a-z0-9]+", " ", tok).strip()
    if tok_norm and tok_norm != tok and re.search(rf"(?<![a-z0-9]){re.escape(tok_norm)}(?![a-z0-9])", text_alnum):
        return True
    return False


def check_registry(
    trial_json: dict[str, Any] | None,
    nct_id: str,
    paper_reported_n: int | None,
    *,
    paper_title: str = "",
    abstract_text: str = "",
    full_text: str = "",
) -> tuple[RegistrySummary | None, list[Finding]]:
    if not trial_json or not nct_id:
        return None, []

    proto = trial_json.get("protocolSection", {})
    status_mod = proto.get("statusModule", {})
    status = status_mod.get("overallStatus", "")
    pcomp = status_mod.get("primaryCompletionDateStruct", {}).get("date", "")
    start_date_str = status_mod.get("startDateStruct", {}).get("date", "")
    study_first_submit = (
        status_mod.get("studyFirstSubmitDate")
        or status_mod.get("studyFirstPostDateStruct", {}).get("date", "")
        or ""
    )
    results_first_submit = (
        status_mod.get("resultsFirstSubmitDate")
        or status_mod.get("resultsFirstPostDateStruct", {}).get("date", "")
        or ""
    )
    design_mod = proto.get("designModule", {})
    phases = design_mod.get("phases", [])
    reg_enrollment = design_mod.get("enrollmentInfo", {}).get("count")
    sponsor = proto.get("sponsorCollaboratorsModule", {}).get("leadSponsor", {}).get("name", "")
    primary_outcomes = proto.get("outcomesModule", {}).get("primaryOutcomes", [])
    has_results = trial_json.get("hasResults")

    sub_dt, sub_mo = _parse_iso_date(study_first_submit)
    start_dt, start_mo = _parse_iso_date(start_date_str)
    pcomp_dt, pcomp_mo = _parse_iso_date(pcomp)
    res_dt, _ = _parse_iso_date(results_first_submit)

    reg_delay_days = (sub_dt - start_dt).days if (sub_dt and start_dt) else None
    res_delay_days = (res_dt - pcomp_dt).days if (res_dt and pcomp_dt) else None

    flags: list[Finding] = []
    if status == "UNKNOWN":
        flags.append(
            Finding(
                severity="REGISTRY_FLAG",
                check_id="registry_status_unknown",
                table_idx=-1,
                row_idx=-1,
                col_idx=-1,
                row_label=nct_id,
                col_label="ClinicalTrials.gov",
                cell_value=status,
                detail=f"ClinicalTrials.gov status is UNKNOWN (primary completion '{pcomp}', hasResults={has_results}) despite published paper.",
            )
        )
    elif status == "COMPLETED" and has_results is False and len(pcomp) >= 7:
        try:
            parts = [int(x) for x in pcomp.split("-")[:2]]
            comp_date = date(parts[0], parts[1], 1)
            if (REF_TODAY - comp_date).days > 365:
                flags.append(
                    Finding(
                        severity="REGISTRY_FLAG",
                        check_id="completed_without_posted_results",
                        table_idx=-1,
                        row_idx=-1,
                        col_idx=-1,
                        row_label=nct_id,
                        col_label="ClinicalTrials.gov",
                        cell_value=pcomp,
                        detail=f"Trial marked COMPLETED (primary completion {pcomp}, >12 months ago) with hasResults=False on ClinicalTrials.gov.",
                    )
                )
        except ValueError:
            pass

    if isinstance(reg_enrollment, int) and reg_enrollment > 0 and isinstance(paper_reported_n, int) and paper_reported_n >= 10:
        rel_diff = abs(reg_enrollment - paper_reported_n) / max(reg_enrollment, paper_reported_n)
        if rel_diff > 0.25:
            flags.append(
                Finding(
                    severity="REGISTRY_FLAG",
                    check_id="enrollment_mismatch",
                    table_idx=-1,
                    row_idx=-1,
                    col_idx=-1,
                    row_label=nct_id,
                    col_label="Enrollment",
                    cell_value=f"Registry={reg_enrollment} vs Paper={paper_reported_n}",
                    detail=f"Registry enrollment ({reg_enrollment}) differs >25% from paper Table 1 N ({paper_reported_n}); could reflect sub-study, multi-cohort trial, or drop-out/early stop.",
                    confidence="medium",
                )
            )

    # R4a / R4b: Retrospective registration & post-completion registration
    grace_comp = 60 if (sub_mo or pcomp_mo) else 30
    grace_start = 60 if (sub_mo or start_mo) else 30
    if sub_dt and pcomp_dt and (sub_dt - pcomp_dt).days > grace_comp:
        delta = (sub_dt - pcomp_dt).days
        flags.append(
            Finding(
                severity="REGISTRY_FLAG",
                check_id="registered_after_completion",
                table_idx=-1,
                row_idx=-1,
                col_idx=-1,
                row_label=nct_id,
                col_label="Registration Timing",
                cell_value=f"FirstSubmit={study_first_submit} vs PrimaryCompletion={pcomp}",
                detail=f"Trial record was first submitted {delta} days after primary completion date (exceeds {grace_comp}-day grace margin).",
                confidence="high",
            )
        )
    elif sub_dt and start_dt and (sub_dt - start_dt).days > grace_start:
        delta = (sub_dt - start_dt).days
        flags.append(
            Finding(
                severity="REGISTRY_FLAG",
                check_id="retrospective_registration",
                table_idx=-1,
                row_idx=-1,
                col_idx=-1,
                row_label=nct_id,
                col_label="Registration Timing",
                cell_value=f"FirstSubmit={study_first_submit} vs Start={start_date_str}",
                detail=f"Trial was registered retrospectively {delta} days after study start date (exceeds {grace_start}-day grace margin).",
                confidence="high",
            )
        )

    # R5: Protocol primaryOutcomes vs posted results PRIMARY outcomeMeasures mismatch
    if has_results is True:
        proto_prim = [o for o in primary_outcomes if (o.get("measure") or "").strip()]
        res_om = trial_json.get("resultsSection", {}).get("outcomeMeasuresModule", {}).get("outcomeMeasures", [])
        res_prim = [o for o in res_om if o.get("type") == "PRIMARY" and (o.get("title") or "").strip()]
        if proto_prim and res_prim:
            if len(proto_prim) != len(res_prim):
                flags.append(
                    Finding(
                        severity="REGISTRY_FLAG",
                        check_id="protocol_vs_results_outcome_mismatch",
                        table_idx=-1,
                        row_idx=-1,
                        col_idx=-1,
                        row_label=nct_id,
                        col_label="Primary Outcomes",
                        cell_value=f"Protocol={len(proto_prim)} vs Results={len(res_prim)}",
                        detail=f"Registered protocol lists {len(proto_prim)} primary outcome(s) whereas posted ClinicalTrials.gov results list {len(res_prim)} PRIMARY measure(s).",
                        confidence="high",
                    )
                )
            else:
                res_token_sets = [_norm_tokens(r.get("title", "")) for r in res_prim]
                low_sim: list[tuple[str, float]] = []
                for po in proto_prim:
                    pm = po.get("measure", "")
                    ptoks = _norm_tokens(pm)
                    best_j = max((_jaccard(ptoks, rt) for rt in res_token_sets), default=0.0)
                    if best_j < 0.40:
                        low_sim.append((pm[:80], best_j))
                if low_sim:
                    ex_pm, ex_j = low_sim[0]
                    flags.append(
                        Finding(
                            severity="REGISTRY_FLAG",
                            check_id="protocol_vs_results_outcome_mismatch",
                            table_idx=-1,
                            row_idx=-1,
                            col_idx=-1,
                            row_label=nct_id,
                            col_label="Primary Outcomes",
                            cell_value=f"Max Jaccard={ex_j:.2f}",
                            detail=f"Registered protocol primary outcome '{ex_pm}' has low token overlap (Jaccard={ex_j:.2f} < 0.40) with posted results PRIMARY titles.",
                            confidence="medium",
                        )
                    )

    # R6: Registered primary outcome alignment against published abstract + full text
    title_l = (paper_title or "").lower()
    is_secondary_paper = any(term in title_l for term in SECONDARY_TITLE_TERMS)
    if (abstract_text or full_text) and primary_outcomes and not is_secondary_paper:
        abs_low = (abstract_text or "").lower()
        abs_alnum = re.sub(r"[^a-z0-9]+", " ", abs_low)
        full_low = (full_text or "").lower()
        full_alnum = re.sub(r"[^a-z0-9]+", " ", full_low)

        per_outcome_tokens = [_distinctive_tokens(o.get("measure", "")) for o in primary_outcomes if (o.get("measure") or "").strip()]
        flat_tokens = [tok for toks in per_outcome_tokens for tok in toks]
        if flat_tokens:
            any_in_abs = any(
                any(_token_in_text(tok, abs_low, abs_alnum) for tok in toks)
                for toks in per_outcome_tokens if toks
            )
            unique_flat = list(dict.fromkeys(flat_tokens))
            full_hits = sum(1 for tok in unique_flat if _token_in_text(tok, full_low, full_alnum))
            full_cov = full_hits / len(unique_flat)
            if not any_in_abs and full_cov < 0.25:
                sample_po = (primary_outcomes[0].get("measure") or "")[:90]
                flags.append(
                    Finding(
                        severity="REGISTRY_FLAG",
                        check_id="primary_outcome_missing_from_paper",
                        table_idx=-1,
                        row_idx=-1,
                        col_idx=-1,
                        row_label=nct_id,
                        col_label="Outcome Alignment",
                        cell_value=f"Abstract=0, FullText={full_hits}/{len(unique_flat)} tokens",
                        detail=(
                            f"Distinctive terms for registered primary outcome '{sample_po}' were not matched in the abstract "
                            f"and covered <25% in full text ({full_hits}/{len(unique_flat)} tokens); screens for unreported/switched "
                            "primary outcomes or unlabeled secondary publications and does not imply misconduct."
                        ),
                        confidence="medium",
                    )
                )

    # R7: Late results submission (> 12 months + 30d grace = 395 days after primary completion)
    if has_results is True and res_dt and pcomp_dt and (res_dt - pcomp_dt).days > 395:
        delay = (res_dt - pcomp_dt).days
        flags.append(
            Finding(
                severity="REGISTRY_FLAG",
                check_id="late_results_reporting",
                table_idx=-1,
                row_idx=-1,
                col_idx=-1,
                row_label=nct_id,
                col_label="Results Timeliness",
                cell_value=f"ResultsSubmit={results_first_submit} ({delay}d after {pcomp})",
                detail=f"Results were first submitted {delay} days after primary completion date (>395 days / >12 months + 30-day grace).",
                confidence="high",
            )
        )

    summary = RegistrySummary(
        nct_id=nct_id,
        overall_status=status,
        phases=phases,
        sponsor=sponsor,
        registry_enrollment=reg_enrollment,
        paper_reported_n=paper_reported_n,
        primary_completion=pcomp,
        has_results=has_results,
        primary_outcomes=primary_outcomes,
        flags=flags,
        study_first_submit=study_first_submit,
        start_date=start_date_str,
        results_first_submit=results_first_submit,
        registration_delay_days=reg_delay_days,
        results_delay_days=res_delay_days,
    )
    return summary, flags
