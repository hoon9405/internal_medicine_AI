"""Leave-one-perturbation-out (LOPO) robustness summary."""
from dataclasses import dataclass
import numpy as np

from rsap.prrr import prrr
from rsap.variance import variance_decomp


@dataclass
class LopoSummary:
    prrr_min: float
    prrr_median: float
    prrr_max: float
    ratio_min: float
    ratio_median: float
    ratio_max: float
    n_perturbations: int


def lopo_summary(
    auroc: np.ndarray,
    default_pert_idx: int = 0,
    epsilon: float = 1e-3,
) -> LopoSummary:
    """Compute LOPO range for PRRR and H1 ratio.

    Args:
        auroc: (M, P, S). auroc[m, p, s] is AUROC for (model m, perturbation p, seed s).
        default_pert_idx: index of default perturbation.
        epsilon: PRRR tolerance.

    Returns:
        LopoSummary. Reports min/median/max of PRRR and variance ratio over the P
        leave-one-out subsets (each excludes a different perturbation index).
    """
    auroc = np.asarray(auroc, dtype=float)
    # Drop fully-NaN perturbation columns first.
    valid_p_mask = ~np.all(np.isnan(auroc), axis=(0, 2))
    if not valid_p_mask.all():
        valid_idx = np.where(valid_p_mask)[0]
        auroc = auroc[:, valid_idx, :]
        if default_pert_idx not in valid_idx:
            default_pert_idx = 0
        else:
            default_pert_idx = int(np.where(valid_idx == default_pert_idx)[0][0])
    M, P, S = auroc.shape
    if P < 3:
        raise ValueError("LOPO needs at least 3 perturbations.")

    auroc_avg = np.nanmean(auroc, axis=2)                          # (M, P)

    prrrs, ratios = [], []
    for k in range(P):
        keep = [j for j in range(P) if j != k]
        # New default index after removing k.
        if default_pert_idx == k:
            new_default = 0
        elif default_pert_idx > k:
            new_default = default_pert_idx - 1
        else:
            new_default = default_pert_idx
        sub_avg = auroc_avg[:, keep]                                # (M, P-1)
        prrrs.append(prrr(sub_avg, epsilon=epsilon))
        sub_full = auroc[:, keep, :]
        vd = variance_decomp(sub_full, default_pert_idx=new_default, n_bootstrap=1)
        ratios.append(vd.ratio)

    return LopoSummary(
        prrr_min=float(np.min(prrrs)),
        prrr_median=float(np.median(prrrs)),
        prrr_max=float(np.max(prrrs)),
        ratio_min=float(np.min(ratios)),
        ratio_median=float(np.median(ratios)),
        ratio_max=float(np.max(ratios)),
        n_perturbations=P,
    )
