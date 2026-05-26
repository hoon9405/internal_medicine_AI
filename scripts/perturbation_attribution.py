"""Per-perturbation attribution — identify which P_i drives the H1/H3 effect.

Reads results/m2 + results/m3 long CSVs and produces:
    paper/perturbation_attribution.md   — per-(task, perturbation) ΔAUROC + drop-out impact

For each (task, perturbation p):
    Δ_p = mean over models of (AUROC_avg(m; p) - AUROC_avg(m; default))
    Drop_p = (Var_perturbation including p) - (Var_perturbation excluding p)
"""
from __future__ import annotations
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from rsap import variance_decomp


def per_perturbation_attribution(long_csv: Path, default_pert: str = "P1") -> pd.DataFrame:
    df = pd.read_csv(long_csv).dropna(subset=["auroc"])
    rows = []
    for task in df.task.unique():
        sub = df[df.task == task]
        models = sorted(sub.model.unique())
        perts = sorted(sub.perturbation.unique())
        seeds = sorted(sub.seed.unique())
        if default_pert not in perts:
            continue

        # Build (M, P, S) tensor.
        auroc = np.full((len(models), len(perts), len(seeds)), np.nan)
        for i, m in enumerate(models):
            for p_idx, p in enumerate(perts):
                for s_idx, s in enumerate(seeds):
                    r = sub[(sub.model == m) & (sub.perturbation == p) & (sub.seed == s)]
                    if len(r) == 1:
                        auroc[i, p_idx, s_idx] = r.iloc[0].auroc

        auroc_avg = np.nanmean(auroc, axis=2)                      # (M, P)
        default_idx = perts.index(default_pert)
        delta = auroc_avg - auroc_avg[:, default_idx:default_idx + 1]  # (M, P)

        # Full-set H1 ratio.
        full_vd = variance_decomp(auroc, default_pert_idx=default_idx, n_bootstrap=200)

        for p_idx, p in enumerate(perts):
            # Per-perturbation ΔAUROC averaged across models.
            delta_p = delta[:, p_idx]
            mean_delta = float(np.nanmean(delta_p))
            max_drop = float(np.nanmin(delta_p))
            max_gain = float(np.nanmax(delta_p))

            # Drop-out impact: variance ratio with this perturbation removed.
            keep_idx = [j for j in range(len(perts)) if j != p_idx]
            if len(keep_idx) >= 2:
                if default_idx > p_idx:
                    new_default = default_idx - 1
                elif default_idx == p_idx:
                    new_default = 0
                else:
                    new_default = default_idx
                sub_auroc = auroc[:, keep_idx, :]
                lopo_vd = variance_decomp(sub_auroc, default_pert_idx=new_default, n_bootstrap=200)
                drop_in_ratio = full_vd.ratio - lopo_vd.ratio
            else:
                lopo_vd = None
                drop_in_ratio = float("nan")

            rows.append({
                "task": task,
                "perturbation": p,
                "is_default": p == default_pert,
                "mean_delta_auroc": mean_delta,
                "max_drop_auroc": max_drop,
                "max_gain_auroc": max_gain,
                "ratio_with_p": full_vd.ratio,
                "ratio_without_p": lopo_vd.ratio if lopo_vd else float("nan"),
                "ratio_drop_when_removed": drop_in_ratio,
            })
    return pd.DataFrame(rows)


def main():
    out_dir = Path("paper")
    out_dir.mkdir(parents=True, exist_ok=True)

    print("=" * 70)
    print("Perturbation attribution — M2 (raw) + M3 (size-matched)")
    print("=" * 70)

    m2_attr = per_perturbation_attribution(Path("results/m2/auroc_long.csv"))
    m2_attr["scope"] = "raw"
    m3_attr = per_perturbation_attribution(Path("results/m3_size_matched/auroc_long.csv"))
    m3_attr["scope"] = "size_matched"
    full = pd.concat([m2_attr, m3_attr], ignore_index=True)
    full.to_csv(out_dir / "perturbation_attribution.csv", index=False)

    md_lines = ["# Perturbation Attribution\n"]
    md_lines.append("\nFor each task × perturbation p, we report:\n")
    md_lines.append("- **mean_delta**: average over models of `AUROC_avg(m; p) - AUROC_avg(m; default)`\n")
    md_lines.append("- **ratio_with_p**: H1 variance ratio including this p\n")
    md_lines.append("- **ratio_without_p**: H1 variance ratio with p removed (LOPO)\n")
    md_lines.append("- **ratio_drop_when_removed**: how much p contributes to the headline ratio\n")
    md_lines.append("\nA perturbation with a large `ratio_drop_when_removed` is load-bearing.\n")

    for scope in ["raw", "size_matched"]:
        md_lines.append(f"\n## Scope: {scope}\n\n")
        for task in full.task.unique():
            sub = full[(full.task == task) & (full.scope == scope)].copy()
            sub = sub.sort_values("ratio_drop_when_removed", ascending=False)
            md_lines.append(f"### {task}\n\n")
            md_lines.append("| Perturbation | mean Δ AUROC | max drop | max gain | Ratio w/ | Ratio w/o | Drop |\n")
            md_lines.append("|---|---|---|---|---|---|---|\n")
            for _, r in sub.iterrows():
                star = " 🔥" if r.ratio_drop_when_removed > 0.5 else ""
                md_lines.append(
                    f"| {r.perturbation}{star} | {r.mean_delta_auroc:+.4f} | {r.max_drop_auroc:+.4f} | "
                    f"{r.max_gain_auroc:+.4f} | {r.ratio_with_p:.2f} | {r.ratio_without_p:.2f} | {r.ratio_drop_when_removed:+.2f} |\n"
                )
            md_lines.append("\n")

    md_lines.append("\n## Reading the attribution\n\n")
    md_lines.append("- 🔥 marks perturbations whose removal drops the variance ratio by more than 0.5 — the `load-bearing` ones.\n")
    md_lines.append("- A robust audit result has *no single perturbation* with extreme drop. If one perturbation marked 🔥 emerges, the paper must report it explicitly.\n")

    with open(out_dir / "perturbation_attribution.md", "w") as f:
        f.writelines(md_lines)
    print(f"\nWritten: {out_dir / 'perturbation_attribution.md'}")
    print(f"Written: {out_dir / 'perturbation_attribution.csv'}")

    # Print headline table.
    print("\nLOAD-BEARING perturbations (drop > 0.5):")
    for _, r in full[full.ratio_drop_when_removed > 0.5].iterrows():
        print(f"  {r.task} ({r.scope}): {r.perturbation}  drop={r.ratio_drop_when_removed:+.2f}  Δ={r.mean_delta_auroc:+.4f}")


if __name__ == "__main__":
    main()
