"""eICU vasopressor 24h replication (P1 + P4 + P7, patient-grouped, 5 models).

Companion to m4_eicu_lean (AKI). Adds the second task to the eICU lean replication.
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
from tasks.eicu_loader import load_eicu_stays, featurize_eicu
from tasks.eicu_vasopressor import vasopressor_24h_labels_eicu
from models import LogRegModel, XGBModel, LGBModel, XGBShallowModel, MLPModel


SEEDS = (0, 1, 2, 3, 4)
MODELS_LIST = [
    ("logreg", LogRegModel),
    ("xgb", XGBModel),
    ("lgb", LGBModel),
    ("xgb_shallow", XGBShallowModel),
    ("mlp", MLPModel),
]
EPSILON = 1e-3


def fit_eval(mcls, X_tr, y_tr, X_te, y_te, seed: int):
    if len(np.unique(y_tr)) < 2 or len(np.unique(y_te)) < 2:
        return None
    m = mcls(seed=seed)
    m.fit(X_tr, y_tr)
    p_te = m.predict_proba(X_te)
    return (
        float(roc_auc_score(y_te, p_te)),
        float(average_precision_score(y_te, p_te)),
        float(brier_score_loss(y_te, p_te)),
    )


def main():
    print("=" * 70)
    print("M4 eICU vasopressor 24h replication (P1 + P4 + P7, 5 models × 5 seeds)")
    print("=" * 70)

    out_dir = Path("results/m4_eicu_vaso")
    out_dir.mkdir(parents=True, exist_ok=True)

    t0 = time.time()
    print("\n[1/4] Loading eICU stays...")
    stays = load_eicu_stays()
    print(f"  {len(stays):,} stays, {stays['subject_id'].nunique():,} subjects")

    print("\n[2/4] Computing vasopressor 24h labels...")
    t = time.time()
    y = vasopressor_24h_labels_eicu(stays)
    print(f"  prevalence = {y.mean():.3%} ({y.sum():,}/{len(y):,}); {time.time() - t:.1f}s")

    print("\n[3/4] Loading eICU spec (P1, P4, P7)...")
    lib = CohortLibrary.from_toml("conf/perturbations_eicu.toml")
    perts = lib.for_task("aki_24h", tier="minimal_plausible")  # spec defines aki_24h but applies_to is empty so all included
    print(f"  perturbations: {[p.id for p in perts]}")

    print("\n[4/4] Running fits...")
    n_models = len(MODELS_LIST)
    n_perts = len(perts)
    n_seeds = len(SEEDS)
    auroc = np.full((n_models, n_perts, n_seeds), np.nan)
    auprc = np.full_like(auroc, np.nan)
    brier = np.full_like(auroc, np.nan)
    rows = []

    for p_idx, pert in enumerate(perts):
        cohort = apply_perturbation(stays, pert)
        if len(cohort) < 200:
            print(f"  [{pert.id}] cohort too small; SKIP")
            continue
        h = cohort_hash(cohort["stay_id"].tolist())
        y_pert = y.loc[cohort["stay_id"].values].to_numpy()
        if y_pert.sum() < 10 or (y_pert == 0).sum() < 10:
            continue
        X_pert, _ = featurize_eicu(cohort)
        groups = cohort["subject_id"].to_numpy()
        prev = y_pert.mean()
        print(f"  [{pert.id}] cohort={len(cohort):,} subjects={len(np.unique(groups)):,} prev={prev:.3%}")
        for s_idx, seed in enumerate(SEEDS):
            gss = GroupShuffleSplit(n_splits=1, test_size=0.2, random_state=seed)
            tr_idx, te_idx = next(gss.split(X_pert, y_pert, groups=groups))
            X_tr, X_te = X_pert[tr_idx], X_pert[te_idx]
            y_tr, y_te = y_pert[tr_idx], y_pert[te_idx]
            assert len(set(groups[tr_idx]) & set(groups[te_idx])) == 0
            for m_idx, (mname, mcls) in enumerate(MODELS_LIST):
                t = time.time()
                res = fit_eval(mcls, X_tr, y_tr, X_te, y_te, seed)
                if res is None:
                    continue
                a, ap, br = res
                auroc[m_idx, p_idx, s_idx] = a
                auprc[m_idx, p_idx, s_idx] = ap
                brier[m_idx, p_idx, s_idx] = br
                rows.append({"task": "vasopressor_24h_eicu", "model": mname, "perturbation": pert.id, "seed": seed, "auroc": a, "auprc": ap, "brier": br, "time_s": time.time() - t})

    pd.DataFrame(rows).to_csv(out_dir / "auroc_long.csv", index=False)
    auroc_avg = np.nanmean(auroc, axis=2)
    pert_ids = [p.id for p in perts]
    print(f"\nAUROC matrix (rows=models, cols=perts):")
    print(pd.DataFrame(auroc_avg, index=[m for m, _ in MODELS_LIST], columns=pert_ids).round(4))

    prrr_v = prrr(auroc_avg, epsilon=EPSILON)
    pp = list(combinations(range(n_perts), 2))
    mp = list(combinations(range(n_models), 2))
    strict = tie = 0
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
    vd = variance_decomp(auroc, default_pert_idx=0, n_bootstrap=300)

    summary = {
        "task": "vasopressor_24h_eicu",
        "perturbations": pert_ids,
        "models": [m for m, _ in MODELS_LIST],
        "seeds": list(SEEDS),
        "n_seeds": len(SEEDS),
        "epsilon": EPSILON,
        "prrr_with_ties": float(prrr_v),
        "strict_reversals": int(strict),
        "tie_emergence": int(tie),
        "total_opportunities": len(pp) * len(mp),
        "var_ratio": float(vd.ratio),
        "var_ratio_ci_lo": float(vd.ratio_ci_lo),
        "auroc_avg": pd.DataFrame(auroc_avg, index=[m for m, _ in MODELS_LIST], columns=pert_ids).to_dict(),
        "auprc_avg": pd.DataFrame(np.nanmean(auprc, axis=2), index=[m for m, _ in MODELS_LIST], columns=pert_ids).to_dict(),
        "brier_avg": pd.DataFrame(np.nanmean(brier, axis=2), index=[m for m, _ in MODELS_LIST], columns=pert_ids).to_dict(),
    }
    with open(out_dir / "audit.json", "w") as f:
        json.dump(summary, f, indent=2)

    print(f"\n=== eICU vasopressor 24h ===")
    print(f"  PRRR (with ties)  = {prrr_v:.4f}")
    print(f"  Strict reversals  = {strict} / {len(pp) * len(mp)}")
    print(f"  Tie emergence     = {tie} / {len(pp) * len(mp)}")
    print(f"  Var ratio         = {vd.ratio:.3f}  [CI lower {vd.ratio_ci_lo:.3f}]")
    print(f"\nTotal wall: {time.time() - t0:.1f}s")


if __name__ == "__main__":
    main()
