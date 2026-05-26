"""Train/Test 2x2 perturbation decomposition (response to ed-review item A2).

For perturbations P4 (medical-ICU only) and P7 (exclude readmissions) on each task:
    - (train default, test default)   ← baseline
    - (train default, test perturbed) ← evaluation-side effect
    - (train perturbed, test default) ← training-side effect
    - (train perturbed, test perturbed) ← both effects (matches M2 P4/P7 result)

Test universe is FIXED (test subject_ids from default cohort split).
Different perturbations carve different subsets out of this universe.

This separates "training distribution shift" from "evaluation cohort difficulty"
— making the LOPO observation that "P4 is load-bearing" causally interpretable.
"""
from __future__ import annotations
import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import GroupShuffleSplit

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from cpl import CohortLibrary, apply_perturbation
from tasks.data_loader import load_stays, featurize
from tasks.aki_24h import aki_24h_labels
from tasks.vasopressor_24h import vasopressor_24h_labels
from models import LogRegModel, XGBModel, MLPModel


SEEDS = (0, 1, 2)
MODELS_LIST = [("logreg", LogRegModel), ("xgb", XGBModel), ("mlp", MLPModel)]
TASKS = [("aki_24h", aki_24h_labels), ("vasopressor_24h", vasopressor_24h_labels)]
DEFAULT_PERT_ID = "P1"
TARGET_PERTS = ["P4", "P7"]   # the two load-bearing perturbations


def fit_eval(mcls, X_tr, y_tr, X_te, y_te, seed: int) -> float:
    if len(np.unique(y_te)) < 2 or len(np.unique(y_tr)) < 2:
        return float("nan")
    m = mcls(seed=seed)
    m.fit(X_tr, y_tr)
    return float(roc_auc_score(y_te, m.predict_proba(X_te)))


def build_quadrants(stays: pd.DataFrame, y: pd.Series, default_pert, target_pert, seed: int):
    """Build 4 (X_train, y_train, X_test, y_test) quadrants for the 2x2 decomposition."""
    default_cohort = apply_perturbation(stays, default_pert)
    target_cohort = apply_perturbation(stays, target_pert)

    # Subject-level split on default cohort.
    default_groups = default_cohort["subject_id"].to_numpy()
    gss = GroupShuffleSplit(n_splits=1, test_size=0.2, random_state=seed)
    tr_default_idx, te_default_idx = next(gss.split(default_cohort, default_cohort.index, groups=default_groups))
    train_subjects = set(default_groups[tr_default_idx])
    test_subjects = set(default_groups[te_default_idx])

    # Default train + test from the default split.
    default_train = default_cohort.iloc[tr_default_idx].reset_index(drop=True)
    default_test = default_cohort.iloc[te_default_idx].reset_index(drop=True)

    # Target cohort, restricted to the same train/test subjects.
    target_train = target_cohort[target_cohort["subject_id"].isin(train_subjects)].reset_index(drop=True)
    target_test = target_cohort[target_cohort["subject_id"].isin(test_subjects)].reset_index(drop=True)

    quadrants = {
        "tr_default__te_default": (default_train, default_test),
        "tr_default__te_target":  (default_train, target_test),
        "tr_target__te_default":  (target_train, default_test),
        "tr_target__te_target":   (target_train, target_test),
    }

    out = {}
    for name, (tr, te) in quadrants.items():
        if len(tr) < 50 or len(te) < 20:
            out[name] = None
            continue
        X_tr, _ = featurize(tr)
        X_te, _ = featurize(te)
        y_tr = y.loc[tr["stay_id"].values].to_numpy()
        y_te = y.loc[te["stay_id"].values].to_numpy()
        out[name] = (X_tr, y_tr, X_te, y_te, len(tr), len(te))
    return out


def main():
    out_dir = Path("results/train_test_2x2")
    out_dir.mkdir(parents=True, exist_ok=True)

    print("=" * 70)
    print("Train/Test 2x2 perturbation decomposition (P4, P7)")
    print("=" * 70)

    stays = load_stays()
    lib = CohortLibrary.from_toml("conf/perturbations_v1.toml")
    default_pert = lib.by_id(DEFAULT_PERT_ID)
    rows = []

    for tname, lfn in TASKS:
        print(f"\n=== {tname} ===")
        y = lfn(stays)
        for tp in TARGET_PERTS:
            if tp not in [p.id for p in lib.for_task(tname)]:
                print(f"  {tp} not applicable to {tname}; skip")
                continue
            target_pert = lib.by_id(tp)
            print(f"\n--- {tp} {target_pert.description} ---")
            for seed in SEEDS:
                qs = build_quadrants(stays, y, default_pert, target_pert, seed)
                for quad_name, payload in qs.items():
                    if payload is None:
                        continue
                    X_tr, y_tr, X_te, y_te, n_tr, n_te = payload
                    for mname, mcls in MODELS_LIST:
                        t = time.time()
                        a = fit_eval(mcls, X_tr, y_tr, X_te, y_te, seed)
                        rows.append({
                            "task": tname, "target_pert": tp, "quadrant": quad_name,
                            "model": mname, "seed": seed,
                            "n_train": n_tr, "n_test": n_te,
                            "auroc": a, "time_s": time.time() - t,
                        })

    long_df = pd.DataFrame(rows)
    long_df.to_csv(out_dir / "auroc_long.csv", index=False)

    # Aggregate.
    summary = long_df.groupby(["task", "target_pert", "quadrant", "model"])["auroc"].mean().unstack("quadrant")
    summary.to_csv(out_dir / "summary_seed_avg.csv")
    print("\n=== Summary (seed-averaged AUROC per quadrant) ===")
    print(summary.round(4).to_string())

    # Table 5 markdown.
    md_lines = ["# Table 5 — Train/Test 2x2 perturbation decomposition\n\n"]
    md_lines.append("Each row: AUROC for `model` averaged over 3 seeds. Rows grouped by `target_pert` and `task`.\n\n")
    md_lines.append("**Quadrant labels**:\n")
    md_lines.append("- `tr_default__te_default`: baseline (default cohort train, default cohort test)\n")
    md_lines.append("- `tr_default__te_target`: evaluation-side effect of perturbation\n")
    md_lines.append("- `tr_target__te_default`: training-side effect of perturbation\n")
    md_lines.append("- `tr_target__te_target`: both effects (matches M2)\n\n")

    for (task, tp), grp in summary.groupby(level=[0, 1]):
        md_lines.append(f"## {task} × {tp}\n\n")
        md_lines.append("| Model | tr_def→te_def | tr_def→te_tgt | tr_tgt→te_def | tr_tgt→te_tgt | Δ_eval | Δ_train |\n")
        md_lines.append("|-------|---------------|---------------|---------------|---------------|--------|---------|\n")
        for (_, _, model), row in grp.iterrows():
            base = row.get("tr_default__te_default", float("nan"))
            te_only = row.get("tr_default__te_target", float("nan"))
            tr_only = row.get("tr_target__te_default", float("nan"))
            both = row.get("tr_target__te_target", float("nan"))
            d_eval = te_only - base
            d_train = tr_only - base
            md_lines.append(
                f"| {model} | {base:.4f} | {te_only:.4f} | {tr_only:.4f} | {both:.4f} | {d_eval:+.4f} | {d_train:+.4f} |\n"
            )
        md_lines.append("\n")

    md_lines.append("## Reading the decomposition\n\n")
    md_lines.append("- **Δ_eval = AUROC(tr_def→te_tgt) − AUROC(tr_def→te_def)**: how much the *evaluation* cohort change alone hurts (or helps).\n")
    md_lines.append("- **Δ_train = AUROC(tr_tgt→te_def) − AUROC(tr_def→te_def)**: how much *training* on the perturbed cohort hurts (or helps) when tested on the default.\n")
    md_lines.append("- If |Δ_eval| ≫ |Δ_train|: the perturbation primarily changes evaluation difficulty.\n")
    md_lines.append("- If |Δ_train| ≫ |Δ_eval|: training distribution shift dominates.\n")
    md_lines.append("- If both are comparable: the LOPO ratio drop is genuinely from both axes.\n")

    paper_dir = Path("paper")
    paper_dir.mkdir(parents=True, exist_ok=True)
    with open(paper_dir / "table5_train_test_2x2.md", "w") as f:
        f.writelines(md_lines)
    print(f"\nSaved: {paper_dir / 'table5_train_test_2x2.md'}")
    print(f"Saved: {out_dir / 'summary_seed_avg.csv'}")


if __name__ == "__main__":
    main()
