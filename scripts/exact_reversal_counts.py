"""Exact reversal counts + pairwise margins (response to ed-review item A4).

For each (task, perturbation pair, model pair):
    - is the rank reversed?
    - what is the AUROC margin in default cohort?
    - what AUROC swing is needed to flip the rank?

This translates PRRR=0.0952 from a faux-precision number into "X reversals out of Y opportunities."
"""
from __future__ import annotations
import json
import sys
from itertools import combinations
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))


EPSILON = 1e-3
DEFAULT_PERT = "P1"


def analyze(long_csv: Path, scope: str) -> tuple[pd.DataFrame, dict]:
    df = pd.read_csv(long_csv).dropna(subset=["auroc"])
    out_per_task = {}
    rows_long = []
    for task in df.task.unique():
        sub = df[df.task == task]
        models = sorted(sub.model.unique())
        perts = sorted(sub.perturbation.unique())
        if DEFAULT_PERT not in perts:
            continue
        # Seed-averaged AUROC per (model, perturbation).
        avg = sub.groupby(["model", "perturbation"])["auroc"].mean().unstack(fill_value=np.nan)
        # avg: rows=models, cols=perturbations.
        avg = avg.loc[models, perts]

        # Default cohort baseline pairwise margins.
        default_aurocs = avg[DEFAULT_PERT]
        baseline_margins = {}
        for i, j in combinations(models, 2):
            baseline_margins[(i, j)] = float(default_aurocs[i] - default_aurocs[j])

        # Count reversals.
        pert_pairs = list(combinations(perts, 2))
        model_pairs = list(combinations(models, 2))
        total_opportunities = len(pert_pairs) * len(model_pairs)
        reversals = 0
        reversal_details = []
        for p, q in pert_pairs:
            for i, j in model_pairs:
                d_p = avg.loc[i, p] - avg.loc[j, p]
                d_q = avg.loc[i, q] - avg.loc[j, q]
                # Reversal if signs differ AND both are >epsilon (not tied).
                if abs(d_p) > EPSILON and abs(d_q) > EPSILON and (d_p > 0) != (d_q > 0):
                    reversals += 1
                    reversal_details.append({
                        "task": task,
                        "scope": scope,
                        "model_pair": f"{i} vs {j}",
                        "pert_pair": f"{p} vs {q}",
                        "diff_at_p1": float(d_p),
                        "diff_at_p2": float(d_q),
                        "swing": float(d_q - d_p),
                        "baseline_margin": float(baseline_margins[(i, j)]),
                    })

        prrr = reversals / total_opportunities if total_opportunities > 0 else 0
        out_per_task[task] = {
            "scope": scope,
            "n_models": len(models),
            "n_perturbations": len(perts),
            "n_pert_pairs": len(pert_pairs),
            "n_model_pairs": len(model_pairs),
            "total_opportunities": total_opportunities,
            "reversals": reversals,
            "prrr_strict": prrr,
            "baseline_pairwise_margins": {f"{i} - {j}": v for (i, j), v in baseline_margins.items()},
            "min_baseline_margin": float(min(abs(v) for v in baseline_margins.values())) if baseline_margins else 0.0,
            "max_baseline_margin": float(max(abs(v) for v in baseline_margins.values())) if baseline_margins else 0.0,
        }
        rows_long.extend(reversal_details)

    return pd.DataFrame(rows_long), out_per_task


def main():
    out_dir = Path("paper")
    out_dir.mkdir(parents=True, exist_ok=True)

    summaries = {}
    all_details = []
    for scope, csv_path in [("raw", Path("results/m2/auroc_long.csv")),
                            ("size_matched", Path("results/m3_size_matched/auroc_long.csv"))]:
        if not csv_path.exists():
            continue
        details, summary = analyze(csv_path, scope)
        summaries[scope] = summary
        all_details.append(details)

    full = pd.concat(all_details, ignore_index=True) if all_details else pd.DataFrame()
    full.to_csv(out_dir / "reversal_details.csv", index=False)

    # Build markdown summary.
    lines = ["# Exact reversal counts + pairwise baseline margins\n\n"]
    lines.append("Resolves the faux-precision concern: PRRR translated to explicit reversals/opportunities.\n\n")
    for scope, by_task in summaries.items():
        lines.append(f"## Scope: {scope}\n\n")
        lines.append("| Task | Reversals / Opportunities | PRRR (strict ε=1e-3) | Min baseline margin | Max baseline margin |\n")
        lines.append("|---|---|---|---|---|\n")
        for task, info in by_task.items():
            lines.append(
                f"| {task} | **{info['reversals']} / {info['total_opportunities']}** "
                f"({info['n_pert_pairs']} pert × {info['n_model_pairs']} model pairs) | "
                f"{info['prrr_strict']:.4f} | {info['min_baseline_margin']:.4f} | "
                f"{info['max_baseline_margin']:.4f} |\n"
            )
        lines.append("\n### Default-cohort pairwise AUROC margins (ceiling-effect check)\n\n")
        for task, info in by_task.items():
            lines.append(f"**{task}**: ")
            margin_strs = [f"`{k}` = {v:+.4f}" for k, v in info["baseline_pairwise_margins"].items()]
            lines.append(", ".join(margin_strs) + "\n\n")

    if not full.empty:
        lines.append("\n## Reversal-by-reversal table (model_pair × pert_pair)\n\n")
        lines.append("| Task | Scope | Model pair | Pert pair | diff at p1 | diff at p2 | swing | baseline margin |\n")
        lines.append("|------|-------|------------|-----------|------------|------------|-------|-----------------|\n")
        for _, r in full.iterrows():
            lines.append(
                f"| {r.task} | {r.scope} | {r.model_pair} | {r.pert_pair} | "
                f"{r.diff_at_p1:+.4f} | {r.diff_at_p2:+.4f} | {r.swing:+.4f} | {r.baseline_margin:+.4f} |\n"
            )

    with open(out_dir / "exact_reversals.md", "w") as f:
        f.writelines(lines)
    with open(out_dir / "exact_reversals.json", "w") as f:
        json.dump(summaries, f, indent=2)
    print(f"\nSaved: {out_dir / 'exact_reversals.md'}")
    print(f"Saved: {out_dir / 'reversal_details.csv'}")
    print(f"Saved: {out_dir / 'exact_reversals.json'}")
    for scope, by_task in summaries.items():
        for task, info in by_task.items():
            print(f"  {task} ({scope}): {info['reversals']} / {info['total_opportunities']} reversals; baseline margin range = [{info['min_baseline_margin']:.4f}, {info['max_baseline_margin']:.4f}]")


if __name__ == "__main__":
    main()
