"""Unit tests for deterministic registration timing, FDAAA results timeliness, and outcome integrity checks."""
from __future__ import annotations

import unittest
from typing import Any

from engine.checks.registry import check_registry


def _make_trial(
    *,
    status: str = "COMPLETED",
    has_results: bool = False,
    start_date: str = "2020-01-10",
    first_submit: str = "2020-01-05",
    primary_completion: str = "2022-06-01",
    results_submit: str = "",
    proto_outcomes: list[str] | None = None,
    res_outcomes: list[tuple[str, str]] | None = None,
    enrollment: int = 100,
) -> dict[str, Any]:
    return {
        "hasResults": has_results,
        "protocolSection": {
            "statusModule": {
                "overallStatus": status,
                "startDateStruct": {"date": start_date},
                "studyFirstSubmitDate": first_submit,
                "primaryCompletionDateStruct": {"date": primary_completion},
                **({"resultsFirstSubmitDate": results_submit} if results_submit else {}),
            },
            "designModule": {"enrollmentInfo": {"count": enrollment}, "phases": ["PHASE3"]},
            "sponsorCollaboratorsModule": {"leadSponsor": {"name": "Test Sponsor"}},
            "outcomesModule": {
                "primaryOutcomes": [{"measure": m} for m in (proto_outcomes or [])],
            },
        },
        **(
            {
                "resultsSection": {
                    "outcomeMeasuresModule": {
                        "outcomeMeasures": [{"type": tp, "title": title} for tp, title in res_outcomes]
                    }
                }
            }
            if res_outcomes is not None
            else {}
        ),
    }


class TestRegistryIntegrityChecks(unittest.TestCase):
    def test_prospective_and_retrospective_and_post_completion_registration(self) -> None:
        # Prospective (submitted before start) -> 0 timing flags
        t_ok = _make_trial(start_date="2021-03-01", first_submit="2021-02-20", primary_completion="2023-03-01", has_results=True, results_submit="2023-09-01")
        _, flags_ok = check_registry(t_ok, "NCT00000001", 100)
        self.assertEqual([f.check_id for f in flags_ok], [])

        # Exact-date retrospective (> 30 days)
        t_ret_exact = _make_trial(start_date="2021-01-01", first_submit="2021-03-15", primary_completion="2023-06-01", has_results=True, results_submit="2023-10-01")
        _, flags_ret_exact = check_registry(t_ret_exact, "NCT00000002", 100)
        self.assertIn("retrospective_registration", [f.check_id for f in flags_ret_exact])
        self.assertNotIn("registered_after_completion", [f.check_id for f in flags_ret_exact])

        # Month-only within 60d grace -> OK; >60d -> retrospective_registration
        t_mo_ok = _make_trial(start_date="2021-01", first_submit="2021-02-20", primary_completion="2023-06", has_results=True, results_submit="2023-10-01")
        _, flags_mo_ok = check_registry(t_mo_ok, "NCT00000003", 100)
        self.assertEqual([f.check_id for f in flags_mo_ok], [])

        t_mo_late = _make_trial(start_date="2021-01", first_submit="2021-05-01", primary_completion="2023-06", has_results=True, results_submit="2023-10-01")
        _, flags_mo_late = check_registry(t_mo_late, "NCT00000004", 100)
        self.assertIn("retrospective_registration", [f.check_id for f in flags_mo_late])

        # Submitted after primary completion (+ >30d grace)
        t_post_comp = _make_trial(start_date="2020-01-01", primary_completion="2021-06-01", first_submit="2021-08-15", has_results=True, results_submit="2021-09-01")
        _, flags_post = check_registry(t_post_comp, "NCT00000005", 100)
        self.assertIn("registered_after_completion", [f.check_id for f in flags_post])
        self.assertNotIn("retrospective_registration", [f.check_id for f in flags_post])

    def test_protocol_vs_results_outcome_mismatch(self) -> None:
        # Clean match
        t_match = _make_trial(
            has_results=True,
            results_submit="2022-12-01",
            proto_outcomes=["Change From Baseline in ADAS-Cog11 Score at Week 24"],
            res_outcomes=[("PRIMARY", "Change From Baseline in ADAS-Cog11 Score at Week 24"), ("SECONDARY", "MMSE Score")],
        )
        _, f_match = check_registry(t_match, "NCT00000010", 100)
        self.assertEqual([f.check_id for f in f_match], [])

        # Count mismatch (1 protocol primary vs 2 results PRIMARY)
        t_cnt = _make_trial(
            has_results=True,
            results_submit="2022-12-01",
            proto_outcomes=["Change From Baseline in ADAS-Cog11 Score"],
            res_outcomes=[("PRIMARY", "ADAS-Cog11"), ("PRIMARY", "CDR-SB")],
        )
        _, f_cnt = check_registry(t_cnt, "NCT00000011", 100)
        self.assertIn("protocol_vs_results_outcome_mismatch", [f.check_id for f in f_cnt])

        # Title swap mismatch (same count=1, zero clinical token overlap)
        t_swap = _make_trial(
            has_results=True,
            results_submit="2022-12-01",
            proto_outcomes=["Progression-Free Survival (PFS) per RECIST v1.1"],
            res_outcomes=[("PRIMARY", "Change in Hemoglobin A1c Concentration at Week 52")],
        )
        _, f_swap = check_registry(t_swap, "NCT00000012", 100)
        self.assertIn("protocol_vs_results_outcome_mismatch", [f.check_id for f in f_swap])

    def test_primary_outcome_missing_from_paper_and_secondary_guard(self) -> None:
        t = _make_trial(
            has_results=True,
            results_submit="2022-12-01",
            proto_outcomes=["Change From Baseline in MDS-UPDRS Part III Motor Examination"],
        )
        # Present in abstract -> 0 flags
        _, f_present = check_registry(
            t,
            "NCT00000020",
            100,
            paper_title="Randomized Trial of Levodopa Adjunct Therapy",
            abstract_text="The primary endpoint was MDS-UPDRS Part III score change at week 24.",
            full_text="Methods... MDS-UPDRS Part III ... Results...",
        )
        self.assertNotIn("primary_outcome_missing_from_paper", [f.check_id for f in f_present])

        # Missing from both abstract & full text -> flagged
        _, f_missing = check_registry(
            t,
            "NCT00000021",
            100,
            paper_title="Randomized Trial of Gut Microbiome Transplantation",
            abstract_text="Patients showed improved stool frequency and bacterial alpha diversity over 12 weeks.",
            full_text="We measured bowel habits, Bristol stool scale, and microbiome composition across visits.",
        )
        self.assertIn("primary_outcome_missing_from_paper", [f.check_id for f in f_missing])

        # Secondary analysis title guard -> skipped cleanly
        _, f_sec = check_registry(
            t,
            "NCT00000022",
            100,
            paper_title="Secondary Analysis of Sleep Biomarkers From a Parkinson's Trial",
            abstract_text="Exploratory sleep EEG biomarkers differed between arms.",
            full_text="Sleep architecture and biomarker ratios were analyzed.",
        )
        self.assertNotIn("primary_outcome_missing_from_paper", [f.check_id for f in f_sec])

    def test_results_timeliness_fdaaa_12_months(self) -> None:
        # Within 395 days -> clean
        t_on_time = _make_trial(primary_completion="2022-01-01", has_results=True, results_submit="2023-01-15")
        _, f_on_time = check_registry(t_on_time, "NCT00000030", 100)
        self.assertNotIn("late_results_reporting", [f.check_id for f in f_on_time])

        # Past 395 days -> flagged
        t_late = _make_trial(primary_completion="2022-01-01", has_results=True, results_submit="2023-06-01")
        _, f_late = check_registry(t_late, "NCT00000031", 100)
        self.assertIn("late_results_reporting", [f.check_id for f in f_late])


if __name__ == "__main__":
    unittest.main()
