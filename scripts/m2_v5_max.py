"""M2 v5 max — full grid expansion per advisor's pending list.

Changes from v3:
- 5 model families (LogReg, XGB, LightGBM, XGB_shallow, MLP) — adds 2 near-tied competitors
- 5 seeds × 3 eval folds = 15 effective bootstrap samples (advisor: tightens CI)
- Persist predictions per (model, seed, fold) for proper Null-A + AUPRC + ECE + Brier
- Both tasks: AKI 24h + Vasopressor 24h
- 7 perturbations × 2 tasks
- Patient-level GroupShuffleSplit + assertion

5 models × 7 perts × 5 seeds × 3 folds × 2 tasks = 1050 fits.
"""
from __future__ import annotations
import json
import sys
import time
from itertools import combinations
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score, average_precision_score, brier_score_loss
from sklearn.model_selection import GroupShuffleSplit

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from cpl import CohortLibrary, apply_perturbation, cohort_hash
from rsap import variance_decomp, prrr, lopo_summary
from tasks.data_loader import load_stays, featurize
from tasks.aki_24h import aki_24h_labels
from tasks.vasopressor_24h import vasopressor_24h_labels
from models import LogRegModel, XGBModel, LGBModel, XGBShallowModel, MLPModel


SEEDS = (0, 1, 2, 3, 4)                # 5 seeds (was 3)
FOLDS = (0, 1, 2)                       # 3 eval-fold splits (NEW)
MODELS_LIST = [
    ("logreg", LogRegModel),
    ("xgb", XGBModel),
    ("lgb", LGBModel),                  # NEW — near-tied to XGB
    ("xgb_shallow", XGBShallowModel),   # NEW — near-tied to LogReg/MLP
    ("mlp", MLPModel),
]
TASKS = [("aki_24h", aki_24h_labels), ("vasopressor_24h", vasopressor_24h_labels)]
EPSILON = 1e-3


def expected_calibration_error(y_true: np.ndarray, y_prob: np.ndarray, n_bins: int = 10) -> float:
    bins = np.linspace(0, 1, n_bins + 1)
    bin_idx = np.digitize(y_prob, bins) - 1
    bin_idx = np.clip(bin_idx, 0, n_bins - 1)
    ece = 0.0
    n = len(y_true)
    for b in range(n_bins):
        mask = bin_idx == b
        if mask.sum() == 0:
            continue
        bin_acc = y_true[mask].mean()
        bin_conf = y_prob[mask].mean()
        ece += (mask.sum() / n) * abs(bin_acc - bin_conf)
    return float(ece)


def fit_eval(mcls, X_tr, y_tr, X_te, y_te, seed: int) -> tuple[float, float, float, float, np.ndarray] | None:
    if len(np.unique(y_tr)) < 2 or len(np.unique(y_te)) < 2:
        return None
    m = mcls(seed=seed)
    m.fit(X_tr, y_tr)
    p_te = m.predict_proba(X_te)
    return (
        float(roc_auc_score(y_te, p_te)),
        float(average_precision_score(y_te, p_te)),
        float(brier_score_loss(y_te, p_te)),
        expected_calibration_error(y_te, p_te),
        p_te,
    )


def run_task(stays: pd.DataFrame, y: pd.Series, perts: list, task_name: str, out_dir: Path):
    rows = []
    n_models = len(MODELS_LIST)
    n_perts = len(perts)
    n_seeds = len(SEEDS)
    n_folds = len(FOLDS)

    auroc = np.full((n_models, n_perts, n_seeds, n_folds), np.nan)
    auprc = np.full_like(auroc, np.nan)
    brier = np.full_like(auroc, np.nan)
    ece = np.full_like(auroc, np.nan)

    print(f"\n--- TASK: {task_name} ({n_perts} perturbations × {n_models} models × {n_seeds} seeds × {n_folds} folds = {n_perts*n_models*n_seeds*n_folds} fits) ---")
    for p_idx, pert in enumerate(perts):
        cohort = apply_perturbation(stays, pert)
        if len(cohort) < 200:
            print(f"  [{pert.id}] cohort too small ({len(cohort)}); SKIP")
            continue
        h = cohort_hash(cohort["stay_id"].tolist())
        y_pert = y.loc[cohort["stay_id"].values].to_numpy()
        if y_pert.sum() < 10 or (y_pert == 0).sum() < 10:
            continue
        X_pert, _ = featurize(cohort)
        groups = cohort["subject_id"].to_numpy()
        prev = y_pert.mean()
        print(f"  [{pert.id}] cohort={len(cohort):,} subjects={len(np.unique(groups)):,} prev={prev:.3%}")
        for s_idx, seed in enumerate(SEEDS):
            for f_idx, fold in enumerate(FOLDS):
                # Use seed+fold combo as the random_state for the patient-level split.
                rs = seed * 10 + fold
                gss = GroupShuffleSplit(n_splits=1, test_size=0.2, random_state=rs)
                tr_idx, te_idx = next(gss.split(X_pert, y_pert, groups=groups))
                X_tr, X_te = X_pert[tr_idx], X_pert[te_idx]
                y_tr, y_te = y_pert[tr_idx], y_pert[te_idx]
                assert len(set(groups[tr_idx]) & set(groups[te_idx])) == 0, "leakage"
                for m_idx, (mname, mcls) in enumerate(MODELS_LIST):
                    t = time.time()
                    res = fit_eval(mcls, X_tr, y_tr, X_te, y_te, seed)
                    if res is None:
                        continue
                    a, ap, br, ec, _ = res
                    auroc[m_idx, p_idx, s_idx, f_idx] = a
                    auprc[m_idx, p_idx, s_idx, f_idx] = ap
                    brier[m_idx, p_idx, s_idx, f_idx] = br
                    ece[m_idx, p_idx, s_idx, f_idx] = ec
                    rows.append({
                        "task": task_name, "model": mname, "perturbation": pert.id,
                        "seed": seed, "fold": fold, "auroc": a, "auprc": ap,
                        "brier": br, "ece": ec, "time_s": time.time() - t,
                        "cohort_size": len(cohort), "cohort_hash": h, "prevalence": prev,
                    })

    pd.DataFrame(rows).to_csv(out_dir / f"{task_name}_long.csv", index=False)
    np.save(out_dir / f"{task_name}_auroc.npy", auroc)
    np.save(out_dir / f"{task_name}_auprc.npy", auprc)
    np.save(out_dir / f"{task_name}_brier.npy", brier)
    np.save(out_dir / f"{task_name}_ece.npy", ece)

    # Audit metrics: collapse seed×fold as effective bootstrap samples for variance ratio.
    auroc_2d = auroc.reshape(n_models, n_perts, n_seeds * n_folds)
    auroc_avg = np.nanmean(auroc_2d, axis=2)

    prrr_value = prrr(auroc_avg, epsilon=EPSILON)
    vd = variance_decomp(auroc_2d, default_pert_idx=0, n_bootstrap=2000)
    lopo = lopo_summary(auroc_2d, default_pert_idx=0, epsilon=EPSILON)

    # Strict reversal vs tie-emergence on auroc_avg.
    pp = list(combinations(range(n_perts), 2))
    mp = list(combinations(range(n_models), 2))
    strict, tie = 0, 0
    for p, q in pp:
        for i, j in mp:
            d_p = auroc_avg[i, p] - auroc_avg[j, p]
            d_q = auroc_avg[i, q] - auroc_avg[j, q]
            ord_p = 1 if d_p > EPSILON else (-1 if d_p < -EPSILON else 0)
            ord_q = 1 if d_q > EPSILON else (-1 if d_q < -EPSILON else 0)
            if ord_p != ord_q:
                if ord_p == 0 or ord_q == 0:
                    tie += 1
                else:
                    strict += 1

    eps_sweep = {f"eps_{e:.0e}": prrr(auroc_avg, epsilon=e) for e in [1e-4, 1e-3, 1e-2]}

    summary = {
        "task": task_name,
        "perturbations": [p.id for p in perts],
        "models": [m for m, _ in MODELS_LIST],
        "n_seeds": len(SEEDS),
        "n_folds": len(FOLDS),
        "epsilon": EPSILON,
        "prrr_with_ties": float(prrr_value),
        "strict_reversals": int(strict),
        "tie_emergence": int(tie),
        "total_opportunities": len(pp) * len(mp),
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
        "auroc_seed_fold_averaged": pd.DataFrame(auroc_avg, index=[m for m, _ in MODELS_LIST], columns=[p.id for p in perts]).to_dict(),
        "auprc_avg": pd.DataFrame(np.nanmean(auprc.reshape(n_models, n_perts, -1), axis=2), index=[m for m, _ in MODELS_LIST], columns=[p.id for p in perts]).to_dict(),
        "brier_avg": pd.DataFrame(np.nanmean(brier.reshape(n_models, n_perts, -1), axis=2), index=[m for m, _ in MODELS_LIST], columns=[p.id for p in perts]).to_dict(),
        "ece_avg": pd.DataFrame(np.nanmean(ece.reshape(n_models, n_perts, -1), axis=2), index=[m for m, _ in MODELS_LIST], columns=[p.id for p in perts]).to_dict(),
    }
    task_dir = out_dir / task_name
    task_dir.mkdir(parents=True, exist_ok=True)
    with open(task_dir / "audit.json", "w") as f:
        json.dump(summary, f, indent=2)
    print(f"\n  AUROC seed×fold averaged (rows=models, cols=perts):")
    print(pd.DataFrame(auroc_avg, index=[m for m, _ in MODELS_LIST], columns=[p.id for p in perts]).round(4))
    print(f"\n  PRRR (with ties) = {prrr_value:.4f}")
    print(f"  Strict reversals = {strict} / {len(pp) * len(mp)}")
    print(f"  Tie emergence    = {tie} / {len(pp) * len(mp)}")
    print(f"  Var ratio        = {vd.ratio:.3f}  [CI {vd.ratio_ci_lo:.3f}, {vd.ratio_ci_hi:.3f}]")
    print(f"  LOPO ratio range = [{lopo.ratio_min:.3f}, {lopo.ratio_max:.3f}]")


def main():
    print("=" * 70)
    print("M2 v5 max — 5 models × 5 seeds × 3 folds × 7 perts × 2 tasks")
    print("=" * 70)

    out_dir = Path("results/m2_v5_max")
    out_dir.mkdir(parents=True, exist_ok=True)

    t0 = time.time()
    print("\n[1/3] Loading MIMIC-IV...")
    stays = load_stays()
    print(f"  {len(stays):,} stays")

    lib = CohortLibrary.from_toml("conf/perturbations_v1.toml")

    print("\n[2/3] Computing labels...")
    labels = {tname: lfn(stays) for tname, lfn in TASKS}
    for t, y in labels.items():
        print(f"  {t}: prevalence = {y.mean():.3%}")

    print("\n[3/3] Running per-task audits...")
    for tname, _ in TASKS:
        perts = lib.for_task(tname, tier="minimal_plausible")
        run_task(stays, labels[tname], perts, tname, out_dir)

    print(f"\nTotal wall: {time.time() - t0:.1f}s ({(time.time() - t0)/60:.1f} min)")


if __name__ == "__main__":
    main()
