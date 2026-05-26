"""Null distributions for PRRR.

Null-A (size-matched): random row-ID subsets of size |cohort_default|.
Null-B (stratum-matched): random subsets stratified to preserve outcome prevalence
    AND a categorical stratum (e.g., ICU type) of the default cohort.

Both nulls use the *same* per-(model, sample) prediction matrix from the default-cohort
fit; we only resample the held-out evaluation row-IDs. This is what makes the nulls
zero-extra-training: we run inference once per (model, seed) and resample evaluation.
"""
from typing import Callable
import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score


def _auroc(y_true: np.ndarray, y_score: np.ndarray) -> float:
    if len(np.unique(y_true)) < 2:
        return float("nan")
    return float(roc_auc_score(y_true, y_score))


def null_a_size_matched(
    default_eval: pd.DataFrame,
    predictions: dict[str, np.ndarray],
    target_size: int,
    n_samples: int = 1000,
    rng: np.random.Generator | None = None,
) -> np.ndarray:
    """Null-A: 1000 random row-ID subsets of `target_size`.

    Args:
        default_eval: DataFrame with at least columns 'row_id' and 'y'.
        predictions: dict model_name -> ndarray of length len(default_eval), aligned to row order.
        target_size: |cohort_default| (the size we are matching).
        n_samples: number of null draws.
        rng: numpy Generator.

    Returns:
        (n_samples, M) array of AUROCs per model under each random subset.
        Caller can compute PRRR per row by feeding this into rsap.prrr.
    """
    if rng is None:
        rng = np.random.default_rng(seed=0)
    n = len(default_eval)
    if target_size > n:
        target_size = n
    model_names = list(predictions.keys())
    out = np.empty((n_samples, len(model_names)), dtype=float)
    y_all = default_eval["y"].to_numpy()
    for s in range(n_samples):
        idx = rng.choice(n, size=target_size, replace=False)
        y = y_all[idx]
        for i, name in enumerate(model_names):
            out[s, i] = _auroc(y, predictions[name][idx])
    return out


def null_b_stratum_matched(
    default_eval: pd.DataFrame,
    predictions: dict[str, np.ndarray],
    target_size: int,
    stratum_col: str,
    n_samples: int = 1000,
    rng: np.random.Generator | None = None,
) -> np.ndarray:
    """Null-B: random subsets that preserve outcome prevalence AND stratum proportions.

    Args:
        default_eval: DataFrame with 'row_id', 'y', and the stratum column.
        predictions: dict model_name -> ndarray aligned to row order.
        target_size: |cohort_default|.
        stratum_col: column name for the secondary stratum (e.g., 'first_careunit').
        n_samples: number of null draws.
        rng: numpy Generator.

    Returns:
        (n_samples, M) array of AUROCs.
    """
    if rng is None:
        rng = np.random.default_rng(seed=0)

    # Compute target proportions from default cohort.
    df = default_eval.copy()
    df["row_idx"] = np.arange(len(df))
    n = len(df)
    if target_size > n:
        target_size = n

    # Strata = (y, stratum_col). Preserve joint distribution.
    df["_stratum"] = df["y"].astype(str) + "|" + df[stratum_col].astype(str)
    target_props = df["_stratum"].value_counts(normalize=True)
    target_counts = (target_props * target_size).round().astype(int).to_dict()
    # Round-correction: ensure sum equals target_size.
    diff = target_size - sum(target_counts.values())
    if diff != 0:
        # Add/remove from the largest stratum.
        big = max(target_counts, key=target_counts.get)
        target_counts[big] += diff

    model_names = list(predictions.keys())
    out = np.empty((n_samples, len(model_names)), dtype=float)
    y_all = df["y"].to_numpy()

    for s in range(n_samples):
        sampled_idx = []
        for stratum, count in target_counts.items():
            pool = df.loc[df["_stratum"] == stratum, "row_idx"].to_numpy()
            if len(pool) == 0 or count == 0:
                continue
            replace = count > len(pool)
            sampled_idx.append(rng.choice(pool, size=count, replace=replace))
        idx = np.concatenate(sampled_idx) if sampled_idx else np.array([], dtype=int)
        if len(idx) == 0:
            out[s, :] = float("nan")
            continue
        y = y_all[idx]
        for i, name in enumerate(model_names):
            out[s, i] = _auroc(y, predictions[name][idx])
    return out


def null_prrr_distribution(
    null_aurocs: np.ndarray,
    pert_size: int,
    epsilon: float = 1e-3,
    n_pert_groups: int = 1000,
    rng: np.random.Generator | None = None,
) -> np.ndarray:
    """Convert per-sample null AUROCs into a null PRRR distribution.

    Args:
        null_aurocs: (n_samples, M) from null_a_size_matched / null_b_stratum_matched.
        pert_size: number of "perturbations" per null draw (e.g., 7 to match P1–P7).
        epsilon: tie tolerance.
        n_pert_groups: number of grouped null PRRR samples to compute.
        rng: numpy Generator.

    Returns:
        ndarray of n_pert_groups null PRRR values.
    """
    from rsap.prrr import prrr as _prrr
    if rng is None:
        rng = np.random.default_rng(seed=1)
    n_samples = null_aurocs.shape[0]
    out = np.empty(n_pert_groups, dtype=float)
    for k in range(n_pert_groups):
        idx = rng.choice(n_samples, size=pert_size, replace=False)
        # null_aurocs[idx] is (P_pert, M) — transpose to (M, P_pert) for prrr.
        out[k] = _prrr(null_aurocs[idx].T, epsilon=epsilon)
    return out
