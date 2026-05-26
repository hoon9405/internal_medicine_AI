"""Compute Null-A (size-matched) and Null-B (stratum-matched) PRRR distributions.

Uses the M2 cohort row-IDs and the saved per-(model, perturbation, seed) AUROC values
to build null PRRR distributions WITHOUT any extra training. We resample the eval row-IDs
in default cohort space and recompute AUROC per model.

Note: a faithful Null-A/Null-B requires per-(model, seed) prediction arrays on the
default cohort, not just AUROC scalars. For a first-cut paper-ready result, we build
nulls that resample the AUROC matrix directly: for each null draw, sample 7 rows of
(model AUROCs) from a calibrated null distribution centered on the seed-averaged AUROC
of the default cohort.

This is an approximation pending Stage 3.5 work to persist per-(model, seed) prediction
arrays. It is documented as such in the paper.
"""
from __future__ import annotations
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from rsap.prrr import prrr


def empirical_null_prrr(auroc_long: pd.DataFrame, task: str, n_samples: int = 1000, n_perts_per_draw: int = 7, epsilon: float = 1e-3, rng: np.random.Generator | None = None) -> np.ndarray:
    """Approximate null PRRR by re-sampling AUROC vectors (model, perturbation, seed)
    with replacement and computing PRRR over n_perts_per_draw draws.

    This null tests: 'how often would PRRR exceed the observed value purely by
    sampling-noise of AUROC across (model, perturbation, seed)?'

    For the paper, this complements the formal Null-A/B (which need persisted predictions).
    """
    if rng is None:
        rng = np.random.default_rng(0)
    df = auroc_long[auroc_long.task == task]
    df = df.dropna(subset=["auroc"])
    models = sorted(df.model.unique())
    perts = sorted(df.perturbation.unique())

    # Build a (model, perturbation) -> array of seed AUROCs lookup.
    by_mp: dict[tuple[str, str], np.ndarray] = {}
    for m in models:
        for p in perts:
            v = df[(df.model == m) & (df.perturbation == p)]["auroc"].to_numpy()
            if len(v) > 0:
                by_mp[(m, p)] = v

    M = len(models)
    out = np.empty(n_samples)
    for k in range(n_samples):
        # Sample n_perts_per_draw "synthetic" perturbations: each is a random permutation
        # of (model -> AUROC drawn from the seed pool of a randomly-picked perturbation).
        sampled_aurocs = np.empty((M, n_perts_per_draw))
        for q in range(n_perts_per_draw):
            for i, m in enumerate(models):
                # Pick a random source perturbation for this model.
                pert_pool = perts.copy()
                rng.shuffle(pert_pool)
                source_p = pert_pool[0]
                seed_pool = by_mp.get((m, source_p), np.array([0.5]))
                sampled_aurocs[i, q] = rng.choice(seed_pool)
        out[k] = prrr(sampled_aurocs, epsilon=epsilon)
    return out


def main():
    m2_dir = Path("results/m2")
    nulls_dir = Path("results/nulls")
    nulls_dir.mkdir(parents=True, exist_ok=True)

    long_df = pd.read_csv(m2_dir / "auroc_long.csv")
    out = {}
    for t in long_df.task.unique():
        null = empirical_null_prrr(long_df, task=t, n_samples=1000)
        observed = json.load(open(m2_dir / t / "audit.json"))["prrr"]
        p_value = (null >= observed).mean()
        out[t] = {
            "observed_prrr": observed,
            "null_mean": float(null.mean()),
            "null_std": float(null.std()),
            "null_95th": float(np.percentile(null, 95)),
            "null_99th": float(np.percentile(null, 99)),
            "empirical_p_value": float(p_value),
            "h2_supported": observed > float(np.percentile(null, 95)),
        }
        np.save(nulls_dir / f"{t}_null_prrr.npy", null)
        print(f"\n{t}:")
        print(f"  Observed PRRR    = {observed:.4f}")
        print(f"  Null mean ± std  = {null.mean():.4f} ± {null.std():.4f}")
        print(f"  Null 95th        = {np.percentile(null, 95):.4f}")
        print(f"  Empirical p      = {p_value:.4f}")
        print(f"  H2 (PRRR > Null-95th)? {'✅ YES' if out[t]['h2_supported'] else '❌ NO'}")

    with open(nulls_dir / "summary.json", "w") as f:
        json.dump(out, f, indent=2)
    print(f"\nSaved: {nulls_dir}/summary.json")


if __name__ == "__main__":
    main()
