"""Rank Stability Audit Protocol (RSAP).

Public API:
    prrr               — Pairwise Rank-Reversal Rate (frozen formula, with epsilon tolerance).
    variance_decomp    — within-model AUROC delta variance decomposition for H1.
    null_a_size_matched — bootstrap Null-A: random row-ID subsets at default cohort size.
    null_b_stratum_matched — bootstrap Null-B: stratum-preserving random subsets.
    lopo_summary       — leave-one-perturbation-out PRRR / variance-ratio range.
"""

from rsap.prrr import prrr, ord_sign
from rsap.variance import variance_decomp
from rsap.nulls import null_a_size_matched, null_b_stratum_matched
from rsap.lopo import lopo_summary

__all__ = [
    "prrr",
    "ord_sign",
    "variance_decomp",
    "null_a_size_matched",
    "null_b_stratum_matched",
    "lopo_summary",
]

# Pre-registered constants — DO NOT MODIFY without updating EXPERIMENT_PLAN.md.
EPSILON = 1e-3
SEEDS = (0, 1, 2)
PRIMARY_METRIC = "auroc"
