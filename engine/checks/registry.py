"""ClinicalTrials.gov API v2 cross-checks: status, unreported results, enrollment mismatch."""
from __future__ import annotations

from datetime import date
from typing import Any

from engine.models import Finding, RegistrySummary

REF_TODAY = date(2026, 12, 13)


def check_registry(
    trial_json: dict[str, Any] | None,
    nct_id: str,
    paper_reported_n: int | None,
) -> tuple[RegistrySummary | None, list[Finding]]:
    if not trial_json or not nct_id:
        return None, []

    proto = trial_json.get("protocolSection", {})
    status = proto.get("statusModule", {}).get("overallStatus", "")
    pcomp = proto.get("statusModule", {}).get("primaryCompletionDateStruct", {}).get("date", "")
    design_mod = proto.get("designModule", {})
    phases = design_mod.get("phases", [])
    reg_enrollment = design_mod.get("enrollmentInfo", {}).get("count")
    sponsor = proto.get("sponsorCollaboratorsModule", {}).get("leadSponsor", {}).get("name", "")
    primary_outcomes = proto.get("outcomesModule", {}).get("primaryOutcomes", [])
    has_results = trial_json.get("hasResults")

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
    )
    return summary, flags
