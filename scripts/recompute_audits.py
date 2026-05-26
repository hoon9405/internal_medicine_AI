"""Recompute M2 + M3 audit JSONs from cached AUROC long-format CSVs.

Use after fixing rsap/* — recomputes PRRR, variance decomp, LOPO without re-running fits.
"""
from __future__ import annotations
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from rsap import prrr, variance_decomp, lopo_summary

EPSILON = 1e-3


def recompute(long_csv: Path, out_dir: Path, suffix: str = ""):
    df = pd.read_csv(long_csv)
    if df.empty:
        return
    for task in df.task.unique():
        sub = df[df.task == task].dropna(subset=["auroc"])
        models = sorted(sub.model.unique())
        perts = sorted(sub.perturbation.unique())
        seeds = sorted(sub.seed.unique())
        if len(models) < 2 or len(perts) < 2 or len(seeds) < 2:
            continue
        auroc = np.full((len(models), len(perts), len(seeds)), np.nan)
        for i, m in enumerate(models):
            for p_idx, p in enumerate(perts):
                for s_idx, s in enumerate(seeds):
                    rows = sub[(sub.model == m) & (sub.perturbation == p) & (sub.seed == s)]
                    if len(rows) == 1:
                        auroc[i, p_idx, s_idx] = rows.iloc[0].auroc
        auroc_avg = np.nanmean(auroc, axis=2)
        prrr_value = prrr(auroc_avg, epsilon=EPSILON)
        vd = variance_decomp(auroc, default_pert_idx=0, n_bootstrap=2000)
        lopo = lopo_summary(auroc, default_pert_idx=0, epsilon=EPSILON)

        eps_sweep = {f"eps_{e:.0e}": prrr(auroc_avg, epsilon=e) for e in [1e-4, 1e-3, 1e-2]}

        summary = {
            "task": task,
            "perturbations": perts,
            "models": models,
            "seeds": [int(s) for s in seeds],
            "epsilon": EPSILON,
            "prrr": float(prrr_value),
            "prrr_eps_sensitivity": eps_sweep,
            "variance_decomp": {
                "var_perturbation": float(vd.var_perturbation),
                "var_seed": float(vd.var_seed),
                "ratio": float(vd.ratio),
                "ratio_ci_lo": float(vd.ratio_ci_lo),
                "ratio_ci_hi": float(vd.ratio_ci_hi),
                "n_bootstrap": vd.n_bootstrap,
            },
            "lopo": {
                "prrr_min": float(lopo.prrr_min),
                "prrr_median": float(lopo.prrr_median),
                "prrr_max": float(lopo.prrr_max),
                "ratio_min": float(lopo.ratio_min),
                "ratio_median": float(lopo.ratio_median),
                "ratio_max": float(lopo.ratio_max),
            },
            "auroc_seed_averaged": pd.DataFrame(auroc_avg, index=models, columns=perts).to_dict(),
        }
        task_dir = out_dir / task
        task_dir.mkdir(parents=True, exist_ok=True)
        outfile = task_dir / f"audit{suffix}.json"
        with open(outfile, "w") as f:
            json.dump(summary, f, indent=2)
        print(f"  [{task}] PRRR={prrr_value:.4f} ratio={vd.ratio:.2f} [{vd.ratio_ci_lo:.2f}, {vd.ratio_ci_hi:.2f}]")
        print(f"    LOPO PRRR=[{lopo.prrr_min:.4f}, {lopo.prrr_max:.4f}]  ratio=[{lopo.ratio_min:.2f}, {lopo.ratio_max:.2f}]")
        print(f"    saved {outfile}")


def main():
    print("=" * 70)
    print("Recomputing M2 audits with capped bootstrap CI...")
    print("=" * 70)
    print("\nM2:")
    recompute(Path("results/m2/auroc_long.csv"), Path("results/m2"))

    m3_csv = Path("results/m3_size_matched/auroc_long.csv")
    if m3_csv.exists():
        print("\nM3 size-matched:")
        recompute(m3_csv, Path("results/m3_size_matched"), suffix="_size_matched")
    else:
        print("\n(M3 not yet finished; rerun this script after M3 completes.)")


if __name__ == "__main__":
    main()
