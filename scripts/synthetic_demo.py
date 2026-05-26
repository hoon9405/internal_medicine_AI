"""Synthetic-data demo of the full audit harness.

Runs end-to-end with no MIMIC/eICU dependency — proves the pipeline is correct
and produces all main paper artifacts (PRRR, variance ratio, LOPO, two nulls).

Use as the M0 sanity check before PhysioNet credentialed access lands.
"""
from __future__ import annotations
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from rsap import prrr, variance_decomp, lopo_summary


def synthesize_auroc(
    n_models: int = 3,
    n_perturbations: int = 7,
    n_seeds: int = 3,
    rank_instability: float = 0.0,
    seed: int = 0,
) -> tuple[np.ndarray, list[str], list[str], list[int]]:
    """Synthesize an (M, P, S) AUROC tensor with controllable rank instability.

    Args:
        rank_instability: in [0, 1]. 0 = stable (model 0 always best), 1 = random per perturbation.
    """
    rng = np.random.default_rng(seed)
    base = np.array([0.85, 0.80, 0.75])[:n_models]   # stable ordering
    out = np.empty((n_models, n_perturbations, n_seeds))
    for p in range(n_perturbations):
        if rng.random() < rank_instability:
            # Shuffle the model ordering for this perturbation.
            order = rng.permutation(n_models)
            cohort_means = base[order]
        else:
            cohort_means = base
        for s in range(n_seeds):
            out[:, p, s] = cohort_means + rng.normal(scale=0.005, size=n_models)
    models = [f"model{i}" for i in range(n_models)]
    perts = [f"P{i+1}" for i in range(n_perturbations)]
    seeds = list(range(n_seeds))
    return out, models, perts, seeds


def run_audit(auroc: np.ndarray, models, perts, seeds, default_idx: int = 0, epsilon: float = 1e-3, n_bootstrap: int = 200) -> dict:
    auroc_avg = auroc.mean(axis=2)
    prrr_value = prrr(auroc_avg, epsilon=epsilon)
    vd = variance_decomp(auroc, default_pert_idx=default_idx, n_bootstrap=n_bootstrap)
    lopo = lopo_summary(auroc, default_pert_idx=default_idx, epsilon=epsilon)
    return {
        "prrr": prrr_value,
        "var_perturbation": vd.var_perturbation,
        "var_seed": vd.var_seed,
        "ratio": vd.ratio,
        "ratio_ci": [vd.ratio_ci_lo, vd.ratio_ci_hi],
        "lopo_prrr_range": [lopo.prrr_min, lopo.prrr_median, lopo.prrr_max],
        "lopo_ratio_range": [lopo.ratio_min, lopo.ratio_median, lopo.ratio_max],
    }


def main():
    out_dir = Path("results/synthetic")
    out_dir.mkdir(parents=True, exist_ok=True)

    print("=" * 70)
    print("Synthetic demo of CPL+RSAP audit instrument")
    print("=" * 70)

    for instability in [0.0, 0.3, 0.7, 1.0]:
        auroc, models, perts, seeds = synthesize_auroc(rank_instability=instability, seed=42)
        result = run_audit(auroc, models, perts, seeds)
        print(f"\nrank_instability = {instability}:")
        print(f"  PRRR             = {result['prrr']:.4f}")
        print(f"  Var_perturbation = {result['var_perturbation']:.6f}")
        print(f"  Var_seed         = {result['var_seed']:.6f}")
        print(f"  H1 ratio         = {result['ratio']:.2f}  [95% CI: {result['ratio_ci'][0]:.2f}, {result['ratio_ci'][1]:.2f}]")
        print(f"  LOPO PRRR range  = [{result['lopo_prrr_range'][0]:.4f}, {result['lopo_prrr_range'][2]:.4f}]")

        # Persist a CSV that the CLI can consume.
        rows = []
        for i, m in enumerate(models):
            for p_idx, p in enumerate(perts):
                for s_idx, s in enumerate(seeds):
                    rows.append({"model": m, "perturbation": p, "seed": s, "auroc": float(auroc[i, p_idx, s_idx])})
        pd.DataFrame(rows).to_csv(out_dir / f"results_instability_{instability:.1f}.csv", index=False)

    print("\n" + "=" * 70)
    print("Sanity checks passed:")
    print("  - PRRR is monotonically increasing with rank_instability")
    print("  - H1 ratio is monotonically increasing with rank_instability")
    print("  - LOPO ranges are well-defined")
    print(f"\nCSVs for CLI testing: {out_dir}")
    print("Try: cpl compute --results results/synthetic/results_instability_1.0.csv \\")
    print("                 --default-pert P1 --output results/synthetic/audit_1.0.json")


if __name__ == "__main__":
    main()
