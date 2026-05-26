"""M2 main MIMIC — full cohort × 7 perturbations × 2 tasks × 3 models × 3 seeds = 126 fits.

Decisive primary numbers for the paper: H1 variance ratio with bootstrap CI, PRRR.
Output:
  results/m2/auroc_long.csv                    — long-format raw AUROCs
  results/m2/aki_24h/audit.json                — per-task audit summary
  results/m2/vasopressor_24h/audit.json        — per-task audit summary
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

from cpl import CohortLibrary, apply_perturbation, cohort_hash
from rsap import variance_decomp, prrr, lopo_summary
from tasks.data_loader import load_stays, featurize
from tasks.aki_24h import aki_24h_labels
from tasks.vasopressor_24h import vasopressor_24h_labels
from models import LogRegModel, XGBModel, MLPModel


SEEDS = (0, 1, 2)
MODELS_LIST = [("logreg", LogRegModel), ("xgb", XGBModel), ("mlp", MLPModel)]
TASKS = [("aki_24h", aki_24h_labels), ("vasopressor_24h", vasopressor_24h_labels)]
EPSILON = 1e-3


def fit_eval(mcls, X_tr, y_tr, X_te, y_te, seed: int) -> float:
    m = mcls(seed=seed)
    m.fit(X_tr, y_tr)
    return float(roc_auc_score(y_te, m.predict_proba(X_te)))


def run_task(stays: pd.DataFrame, y: pd.Series, perts: list, task_name: str, out_dir: Path) -> dict:
    auroc = np.full((len(MODELS_LIST), len(perts), len(SEEDS)), np.nan)
    rows = []
    print(f"\n--- TASK: {task_name} ({len(perts)} perturbations) ---")
    for p_idx, pert in enumerate(perts):
        cohort = apply_perturbation(stays, pert)
        if len(cohort) < 200:
            print(f"  [{pert.id}] cohort too small ({len(cohort)}); SKIP")
            continue
        h = cohort_hash(cohort["stay_id"].tolist())
        y_pert = y.loc[cohort["stay_id"].values].to_numpy()
        prev = y_pert.mean()
        X_pert, _ = featurize(cohort)
        if y_pert.sum() < 10 or (y_pert == 0).sum() < 10:
            print(f"  [{pert.id}] insufficient class balance; SKIP")
            continue
        groups = cohort["subject_id"].to_numpy()
        print(f"  [{pert.id}] cohort={len(cohort):,} subjects={len(np.unique(groups)):,} prev={prev:.3%} hash={h[:12]}...")
        for s_idx, seed in enumerate(SEEDS):
            gss = GroupShuffleSplit(n_splits=1, test_size=0.2, random_state=seed)
            tr_idx, te_idx = next(gss.split(X_pert, y_pert, groups=groups))
            X_tr, X_te = X_pert[tr_idx], X_pert[te_idx]
            y_tr, y_te = y_pert[tr_idx], y_pert[te_idx]
            assert len(set(groups[tr_idx]) & set(groups[te_idx])) == 0, "patient leakage detected"
            for m_idx, (mname, mcls) in enumerate(MODELS_LIST):
                t = time.time()
                a = fit_eval(mcls, X_tr, y_tr, X_te, y_te, seed)
                auroc[m_idx, p_idx, s_idx] = a
                rows.append({"task": task_name, "model": mname, "perturbation": pert.id, "seed": seed, "auroc": a, "time_s": time.time() - t, "cohort_size": len(cohort), "cohort_hash": h, "prevalence": prev})

    # Compute audit metrics.
    auroc_avg = auroc.mean(axis=2)
    prrr_value = prrr(auroc_avg, epsilon=EPSILON)
    vd = variance_decomp(auroc, default_pert_idx=0, n_bootstrap=1000)
    lopo = lopo_summary(auroc, default_pert_idx=0, epsilon=EPSILON)

    # ε sensitivity sweep.
    eps_sweep = {f"eps_{e:.0e}": prrr(auroc_avg, epsilon=e) for e in [1e-4, 1e-3, 1e-2]}

    summary = {
        "task": task_name,
        "perturbations": [p.id for p in perts],
        "models": [m for m, _ in MODELS_LIST],
        "seeds": list(SEEDS),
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
        "auroc_seed_averaged": pd.DataFrame(auroc_avg, index=[m for m, _ in MODELS_LIST], columns=[p.id for p in perts]).to_dict(),
    }

    task_dir = out_dir / task_name
    task_dir.mkdir(parents=True, exist_ok=True)
    with open(task_dir / "audit.json", "w") as f:
        json.dump(summary, f, indent=2)
    pd.DataFrame(auroc_avg, index=[m for m, _ in MODELS_LIST], columns=[p.id for p in perts]).to_csv(task_dir / "auroc_seed_avg.csv")

    print(f"\n  AUROC seed-averaged (rows=models, cols=perturbations):")
    print(pd.DataFrame(auroc_avg, index=[m for m, _ in MODELS_LIST], columns=[p.id for p in perts]).round(4))
    print(f"\n  PRRR (eps=1e-3) = {prrr_value:.4f}")
    print(f"  PRRR sensitivity: {eps_sweep}")
    print(f"  Var ratio       = {vd.ratio:.3f}  [95% CI: {vd.ratio_ci_lo:.3f}, {vd.ratio_ci_hi:.3f}]")
    print(f"  LOPO PRRR range = [{lopo.prrr_min:.4f}, {lopo.prrr_max:.4f}]")
    print(f"  LOPO ratio range = [{lopo.ratio_min:.3f}, {lopo.ratio_max:.3f}]")
    return {"summary": summary, "rows": rows}


def main():
    print("=" * 70)
    print("M2 main MIMIC — full cohort × 7 perturbations × 2 tasks × 3 models × 3 seeds")
    print("=" * 70)

    print("\n[1/3] Loading MIMIC-IV...")
    t0 = time.time()
    stays = load_stays()
    print(f"  loaded {len(stays):,} stays in {time.time() - t0:.1f}s")

    lib = CohortLibrary.from_toml("conf/perturbations_v1.toml")

    out_dir = Path("results/m2")
    out_dir.mkdir(parents=True, exist_ok=True)
    all_rows = []

    print("\n[2/3] Computing labels...")
    labels = {}
    for tname, lfn in TASKS:
        t = time.time()
        labels[tname] = lfn(stays)
        print(f"  {tname}: prevalence={labels[tname].mean():.3%}; {time.time() - t:.1f}s")

    print("\n[3/3] Running per-task audits...")
    for tname, _ in TASKS:
        perts = lib.for_task(tname, tier="minimal_plausible")
        result = run_task(stays, labels[tname], perts, tname, out_dir)
        all_rows.extend(result["rows"])

    pd.DataFrame(all_rows).to_csv(out_dir / "auroc_long.csv", index=False)
    total_time = time.time() - t0
    print(f"\nTotal wall time: {total_time:.1f}s ({total_time/60:.1f} min)")
    print(f"Saved: {out_dir}/")


if __name__ == "__main__":
    main()
