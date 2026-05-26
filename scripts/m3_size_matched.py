"""M3 size-matched (B3 simplicity check) — same M2 grid but each cohort downsampled to common N.

Tests H3: H1 effect persists after cohort size-matching. Rules out "rank instability is
just sample-size variance."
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
DOWNSAMPLE_SEED = 42  # pre-registered


def fit_eval(mcls, X_tr, y_tr, X_te, y_te, seed: int) -> float:
    m = mcls(seed=seed)
    m.fit(X_tr, y_tr)
    return float(roc_auc_score(y_te, m.predict_proba(X_te)))


def run_task(stays: pd.DataFrame, y: pd.Series, perts: list, task_name: str, out_dir: Path) -> dict:
    cohorts = []
    for pert in perts:
        c = apply_perturbation(stays, pert)
        if len(c) >= 200 and y.loc[c["stay_id"].values].sum() >= 10 and (y.loc[c["stay_id"].values] == 0).sum() >= 10:
            cohorts.append((pert, c))
    if not cohorts:
        return {}
    common_n = min(len(c) for _, c in cohorts)
    print(f"\n--- TASK: {task_name} (size-matched to common N = {common_n:,}) ---")

    rng = np.random.default_rng(DOWNSAMPLE_SEED)
    auroc = np.full((len(MODELS_LIST), len(cohorts), len(SEEDS)), np.nan)
    rows = []
    for p_idx, (pert, full_cohort) in enumerate(cohorts):
        idx = rng.choice(len(full_cohort), size=common_n, replace=False)
        cohort = full_cohort.iloc[idx].reset_index(drop=True)
        h = cohort_hash(cohort["stay_id"].tolist())
        y_pert = y.loc[cohort["stay_id"].values].to_numpy()
        if y_pert.sum() < 5 or (y_pert == 0).sum() < 5:
            continue
        X_pert, _ = featurize(cohort)
        prev = y_pert.mean()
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
                rows.append({"task": task_name, "model": mname, "perturbation": pert.id, "seed": seed, "auroc": a, "time_s": time.time() - t, "cohort_size": len(cohort), "cohort_hash": h})

    auroc_avg = auroc.mean(axis=2)
    prrr_value = prrr(auroc_avg, epsilon=EPSILON)
    vd = variance_decomp(auroc, default_pert_idx=0, n_bootstrap=1000)
    lopo = lopo_summary(auroc, default_pert_idx=0, epsilon=EPSILON)

    summary = {
        "task": task_name,
        "common_n": int(common_n),
        "downsample_seed": DOWNSAMPLE_SEED,
        "perturbations": [p.id for p, _ in cohorts],
        "models": [m for m, _ in MODELS_LIST],
        "seeds": list(SEEDS),
        "epsilon": EPSILON,
        "prrr": float(prrr_value),
        "variance_decomp": {
            "var_perturbation": float(vd.var_perturbation),
            "var_seed": float(vd.var_seed),
            "ratio": float(vd.ratio),
            "ratio_ci_lo": float(vd.ratio_ci_lo),
            "ratio_ci_hi": float(vd.ratio_ci_hi),
        },
        "lopo": {
            "prrr_min": float(lopo.prrr_min),
            "prrr_max": float(lopo.prrr_max),
            "ratio_min": float(lopo.ratio_min),
            "ratio_max": float(lopo.ratio_max),
        },
        "auroc_seed_averaged": pd.DataFrame(auroc_avg, index=[m for m, _ in MODELS_LIST], columns=[p.id for p, _ in cohorts]).to_dict(),
    }
    task_dir = out_dir / task_name
    task_dir.mkdir(parents=True, exist_ok=True)
    with open(task_dir / "audit_size_matched.json", "w") as f:
        json.dump(summary, f, indent=2)
    pd.DataFrame(auroc_avg, index=[m for m, _ in MODELS_LIST], columns=[p.id for p, _ in cohorts]).to_csv(task_dir / "auroc_size_matched.csv")

    print(f"\n  AUROC seed-averaged (size-matched, rows=models, cols=perturbations):")
    print(pd.DataFrame(auroc_avg, index=[m for m, _ in MODELS_LIST], columns=[p.id for p, _ in cohorts]).round(4))
    print(f"  PRRR (size-matched) = {prrr_value:.4f}")
    print(f"  Var ratio (size-matched) = {vd.ratio:.3f}  [95% CI: {vd.ratio_ci_lo:.3f}, {vd.ratio_ci_hi:.3f}]")
    return {"summary": summary, "rows": rows}


def main():
    print("=" * 70)
    print("M3 size-matched — H3 simplicity check")
    print("=" * 70)
    print("\n[1/3] Loading MIMIC-IV...")
    stays = load_stays()
    lib = CohortLibrary.from_toml("conf/perturbations_v1.toml")
    out_dir = Path("results/m3_size_matched")
    out_dir.mkdir(parents=True, exist_ok=True)

    labels = {tname: lfn(stays) for tname, lfn in TASKS}
    all_rows = []
    for tname, _ in TASKS:
        perts = lib.for_task(tname, tier="minimal_plausible")
        result = run_task(stays, labels[tname], perts, tname, out_dir)
        all_rows.extend(result.get("rows", []))

    pd.DataFrame(all_rows).to_csv(out_dir / "auroc_long.csv", index=False)
    print(f"\nSaved: {out_dir}/")


if __name__ == "__main__":
    main()
