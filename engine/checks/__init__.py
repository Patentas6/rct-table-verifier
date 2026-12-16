"""Modular deterministic check plugins."""
from engine.checks.clinical import check_clinical_table
from engine.checks.counts import check_counts_table, infer_paper_total_n, parse_group_ns
from engine.checks.integrity import check_integrity_table
from engine.checks.ocr_quality import check_ocr_table
from engine.checks.registry import check_registry
from engine.checks.stats import check_inline_stats, check_stats_table

__all__ = [
    "check_clinical_table",
    "check_counts_table",
    "check_inline_stats",
    "check_integrity_table",
    "check_ocr_table",
    "check_registry",
    "check_stats_table",
    "infer_paper_total_n",
    "parse_group_ns",
]
