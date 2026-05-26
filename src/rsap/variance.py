"""Variance decomposition on within-model AUROC deltas (H1 primary).

For each model m and perturbation p:
    delta_m(p) = AUROC_avg(m; p) - AUROC_avg(m; default)

Var_perturbation := mean over models of Var_p[delta_m(p)]
Var_seed         := mean over (m, p) of Var_seed[AUROC(m; p, seed)]

H1 evidence: ratio Var_perturbation / Var_seed > 1 with bootstrap 95% CI excluding 1.
"""
from dataclasses import dataclass
import numpy as np


@dataclass
class VarianceDecomp:
    var_perturbation: float
    var_seed: float
    ratio: float
    ratio_ci_lo: float
    ratio_ci_hi: float
    n_bootstrap: int


def _ratio(var_pert: float, var_seed: float) -> float:
    if var_seed <= 0:
        return float("inf") if var_pert > 0 else 0.0
    return var_pert / var_seed


def variance_decomp(
    auroc: np.ndarray,
    default_pert_idx: int = 0,
    n_bootstrap: int = 1000,
    rng: np.random.Generator | None = None,
) -> VarianceDecomp:
    """Compute variance decomposition + bootstrap CI on the ratio.

    Args:
        auroc: (M, P, S) array. auroc[m, p, s] = AUROC for model m on perturbation p with seed s.
        default_pert_idx: index of the default perturbation in axis P.
        n_bootstrap: bootstrap resamples (over (seed, fold) jointly — caller provides
            seeds-as-folds for the simple version; if eval-fold variability is to be
            included, expand auroc to (M, P, S*F)).
        rng: numpy Generator for reproducibility.

    Returns:
        VarianceDecomp with point estimates and 95% bootstrap CI on the ratio.
    """
    if rng is None:
        rng = np.random.default_rng(seed=0)

    auroc = np.asarray(auroc, dtype=float)
    if auroc.ndim != 3:
        raise ValueError(f"auroc must be (M, P, S); got {auroc.shape}")
    M, P, S = auroc.shape
    if S < 2:
        raise ValueError("Need at least 2 seeds to estimate Var_seed.")

    # Drop perturbation columns where ALL seeds are NaN for ALL models — those are
    # genuinely empty cohorts (filter matched 0 rows). They should not contribute to
    # the variance decomposition.
    valid_p_mask = ~np.all(np.isnan(auroc), axis=(0, 2))
    if not valid_p_mask.all():
        valid_idx = np.where(valid_p_mask)[0]
        auroc = auroc[:, valid_idx, :]
        # Remap default_pert_idx through the valid columns; if it was dropped, fall back to first valid.
        if default_pert_idx not in valid_idx:
            default_pert_idx = 0
        else:
            default_pert_idx = int(np.where(valid_idx == default_pert_idx)[0][0])
    M, P, S = auroc.shape

    # Point estimates.
    auroc_avg_seed = np.nanmean(auroc, axis=2)         # (M, P)
    delta = auroc_avg_seed - auroc_avg_seed[:, default_pert_idx:default_pert_idx + 1]

    var_pert_per_m = np.nanvar(delta, axis=1, ddof=1)  # (M,)
    var_perturbation = np.nanmean(var_pert_per_m)

    var_seed_per_mp = np.nanvar(auroc, axis=2, ddof=1) # (M, P)
    var_seed = np.nanmean(var_seed_per_mp)

    point_ratio = _ratio(var_perturbation, var_seed)

    # Bootstrap over the seed axis.
    ratios = np.empty(n_bootstrap, dtype=float)
    for b in range(n_bootstrap):
        idx = rng.integers(0, S, size=S)               # resample seed indices with replacement
        sample = auroc[:, :, idx]                       # (M, P, S)
        sample_avg_seed = np.nanmean(sample, axis=2)
        sample_delta = sample_avg_seed - sample_avg_seed[:, default_pert_idx:default_pert_idx + 1]
        v_pert = np.nanmean(np.nanvar(sample_delta, axis=1, ddof=1))
        v_seed = np.nanmean(np.nanvar(sample, axis=2, ddof=1))
        ratios[b] = _ratio(v_pert, v_seed)
    # Drop infinite values + clip extreme tails from CI computation. With S=3 seeds,
    # bootstrap-with-replacement sometimes produces all-same-seed draws (var_seed → 0,
    # ratio → astronomical). We clip absurd values: for the paper, the LOWER 95% CI
    # bound is the meaningful quantity for H1 (test "ratio > 1"). The upper bound is
    # reported with cap noted; expand bootstrap unit to (seed × eval-fold) for a tight
    # upper bound when needed.
    finite = ratios[np.isfinite(ratios)]
    # Cap at 1000x the point estimate as a sane upper bound.
    cap = max(point_ratio * 1000, 1e3) if np.isfinite(point_ratio) else 1e3
    finite = np.clip(finite, 0, cap)
    if len(finite) >= 2:
        ci_lo, ci_hi = np.percentile(finite, [2.5, 97.5])
    else:
        ci_lo = ci_hi = float(point_ratio)

    return VarianceDecomp(
        var_perturbation=float(var_perturbation),
        var_seed=float(var_seed),
        ratio=float(point_ratio),
        ratio_ci_lo=float(ci_lo),
        ratio_ci_hi=float(ci_hi),
        n_bootstrap=n_bootstrap,
    )
