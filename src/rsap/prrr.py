"""Pairwise Rank-Reversal Rate (PRRR) — primary fragility statistic.

Frozen formula (FINAL_PROPOSAL.md):
    PRRR_t = 2/(|P|(|P|-1)) * sum_{p<p'} 2/(M(M-1)) * sum_{i<j} 1{ ord(i,j; p) != ord(i,j; p') }
    ord(i,j; p) = sign(AUROC_avg(m_i; p) - AUROC_avg(m_j; p))  if abs > epsilon, else 0.
    Range [0, 1]. Random-rank baseline ~ 0.5.
"""
from itertools import combinations
import numpy as np


def ord_sign(diff: float, epsilon: float = 1e-3) -> int:
    """Tie-tolerant sign. Returns -1, 0, or +1."""
    if diff > epsilon:
        return 1
    if diff < -epsilon:
        return -1
    return 0


def prrr(scores: np.ndarray, epsilon: float = 1e-3) -> float:
    """Compute PRRR.

    Args:
        scores: (M, P) array. scores[i, p] = seed-averaged AUROC for model i on perturbation p.
        epsilon: tie tolerance. Pre-registered 1e-3 in EXPERIMENT_PLAN.md.

    Returns:
        PRRR in [0, 1]. 0 = perfect rank stability. ~0.5 = random.
    """
    scores = np.asarray(scores, dtype=float)
    if scores.ndim != 2:
        raise ValueError(f"scores must be 2D (M, P); got shape {scores.shape}")
    M, P = scores.shape
    if M < 2 or P < 2:
        return 0.0

    pert_pairs = list(combinations(range(P), 2))
    model_pairs = list(combinations(range(M), 2))
    if not pert_pairs or not model_pairs:
        return 0.0

    flips = 0
    total = 0
    for p, q in pert_pairs:
        for i, j in model_pairs:
            o_p = ord_sign(scores[i, p] - scores[j, p], epsilon)
            o_q = ord_sign(scores[i, q] - scores[j, q], epsilon)
            if o_p != o_q:
                flips += 1
            total += 1
    return flips / total if total else 0.0
