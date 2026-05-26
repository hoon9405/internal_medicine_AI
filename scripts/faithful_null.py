"""Faithful Null-A — persisted-prediction null on the default cohort (P1).

For each (model, seed):
    1. Fit on 80% train of the P1 cohort (deterministic split).
    2. Persist held-out predictions + y arrays.
    3. Null draw: sample N row-IDs from the held-out set with replacement; compute AUROC.
    4. Group 7 draws → 1 synthetic perturbation set → compute PRRR.
    5. Repeat 1000 times → null PRRR distribution.

This null tests: "what PRRR would we see if synthetic 'perturbations' were random
row-ID subsets evaluated on cached predictions, holding the trained model fixed?"

Compared against the observed PRRR (which includes training-cohort effects), it
isolates the training-side contribution.

This is the cheapest faithful null. A "full" Null-A would refit on each random
cohort (1000 × 7 × M × S = 63k fits, infeasible for budget); reviewer must
understand the trade-off.
"""
from __future__ import annotations
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import GroupShuffleSplit

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from cpl import CohortLibrary, apply_perturbation
from rsap.prrr import prrr
from tasks.data_loader import load_stays, featurize
from tasks.aki_24h import aki_24h_labels
from tasks.vasopressor_24h import vasopressor_24h_labels
from models import LogRegModel, XGBModel, MLPModel


SEEDS = (0, 1, 2)
MODELS_LIST = [("logreg", LogRegModel), ("xgb", XGBModel), ("mlp", MLPModel)]
TASKS = [("aki_24h", aki_24h_labels), ("vasopressor_24h", vasopressor_24h_labels)]
EPSILON = 1e-3
N_NULL_SAMPLES = 1000
N_PERTS_PER_DRAW = 7
DEFAULT_PERT_ID = "P1"


def fit_and_predict(mcls, X_tr, y_tr, X_te, seed: int) -> np.ndarray:
    m = mcls(seed=seed)
    m.fit(X_tr, y_tr)
    return m.predict_proba(X_te)


def persist_default_predictions(stays: pd.DataFrame, y: pd.Series, default_pert) -> dict:
    """Fit each (model, seed) on default cohort and persist test-set predictions + y."""
    cohort = apply_perturbation(stays, default_pert)
    y_pert = y.loc[cohort["stay_id"].values].to_numpy()
    X, _ = featurize(cohort)
    groups = cohort["subject_id"].to_numpy()
    out = {"y_test_per_seed": [], "predictions_per_seed_model": []}
    for s_idx, seed in enumerate(SEEDS):
        gss = GroupShuffleSplit(n_splits=1, test_size=0.2, random_state=seed)
        tr_idx, te_idx = next(gss.split(X, y_pert, groups=groups))
        X_tr, X_te = X[tr_idx], X[te_idx]
        y_tr, y_te = y_pert[tr_idx], y_pert[te_idx]
        assert len(set(groups[tr_idx]) & set(groups[te_idx])) == 0, "patient leakage detected"
        out["y_test_per_seed"].append(y_te)
        seed_preds = {}
        for mname, mcls in MODELS_LIST:
            p = fit_and_predict(mcls, X_tr, y_tr, X_te, seed)
            seed_preds[mname] = p
        out["predictions_per_seed_model"].append(seed_preds)
    return out


def faithful_null(persisted: dict, n_samples: int, n_perts_per_draw: int, target_size: int, rng: np.random.Generator) -> np.ndarray:
    """Build null PRRR distribution from persisted held-out predictions.

    Each null PRRR sample is computed from `n_perts_per_draw` synthetic
    perturbations. Each synthetic perturbation = a random row-ID subset of size
    `target_size` from the held-out test set (sampled with replacement).
    """
    null_prrrs = np.empty(n_samples)
    for k in range(n_samples):
        # Build (M, P_pert) seed-averaged AUROC matrix from synthetic perturbations.
        seed_aurocs_by_pert = []
        for q in range(n_perts_per_draw):
            seed_aurocs = {mname: [] for mname, _ in MODELS_LIST}
            for s_idx in range(len(SEEDS)):
                y_te = persisted["y_test_per_seed"][s_idx]
                preds = persisted["predictions_per_seed_model"][s_idx]
                idx = rng.choice(len(y_te), size=target_size, replace=True)
                y_sub = y_te[idx]
                if len(np.unique(y_sub)) < 2:
                    continue  # degenerate — skip
                for mname, _ in MODELS_LIST:
                    a = roc_auc_score(y_sub, preds[mname][idx])
                    seed_aurocs[mname].append(a)
            seed_aurocs_by_pert.append({m: float(np.nanmean(vs)) if vs else float("nan") for m, vs in seed_aurocs.items()})

        M = len(MODELS_LIST)
        scores = np.full((M, n_perts_per_draw), np.nan)
        for q in range(n_perts_per_draw):
            for i, (mname, _) in enumerate(MODELS_LIST):
                scores[i, q] = seed_aurocs_by_pert[q][mname]
        null_prrrs[k] = prrr(scores, epsilon=EPSILON)
    return null_prrrs


def main():
    out_dir = Path("results/faithful_null")
    out_dir.mkdir(parents=True, exist_ok=True)

    stays = load_stays()
    lib = CohortLibrary.from_toml("conf/perturbations_v1.toml")
    default_pert = lib.by_id(DEFAULT_PERT_ID)

    for tname, lfn in TASKS:
        print(f"\n=== {tname} ===")
        y = lfn(stays)
        print(f"  Persisting default-cohort predictions ({len(MODELS_LIST)} models × {len(SEEDS)} seeds)...")
        persisted = persist_default_predictions(stays, y, default_pert)
        target_size = int(np.median([len(yt) for yt in persisted["y_test_per_seed"]]))
        print(f"  Held-out test size: {target_size}")

        rng = np.random.default_rng(seed=0)
        print(f"  Computing null PRRR distribution ({N_NULL_SAMPLES} draws × {N_PERTS_PER_DRAW} synthetic perts)...")
        null = faithful_null(persisted, N_NULL_SAMPLES, N_PERTS_PER_DRAW, target_size, rng)

        m2_audit = json.load(open(f"results/m2/{tname}/audit.json"))
        observed_prrr = m2_audit["prrr"]

        null_95 = float(np.percentile(null, 95))
        null_99 = float(np.percentile(null, 99))
        empirical_p = float((null >= observed_prrr).mean())
        h2 = observed_prrr > null_95

        result = {
            "task": tname,
            "n_null_samples": N_NULL_SAMPLES,
            "n_perts_per_draw": N_PERTS_PER_DRAW,
            "default_perturbation": DEFAULT_PERT_ID,
            "target_test_size": target_size,
            "observed_prrr": float(observed_prrr),
            "null_mean": float(null.mean()),
            "null_std": float(null.std()),
            "null_5th": float(np.percentile(null, 5)),
            "null_50th": float(np.percentile(null, 50)),
            "null_95th": null_95,
            "null_99th": null_99,
            "empirical_p_value": empirical_p,
            "h2_supported": bool(h2),
        }
        np.save(out_dir / f"{tname}_null_prrr.npy", null)
        with open(out_dir / f"{tname}_summary.json", "w") as f:
            json.dump(result, f, indent=2)

        print(f"\n  Observed PRRR    = {observed_prrr:.4f}")
        print(f"  Null mean ± std  = {null.mean():.4f} ± {null.std():.4f}")
        print(f"  Null [5th, 95th] = [{np.percentile(null, 5):.4f}, {null_95:.4f}]")
        print(f"  Empirical p      = {empirical_p:.4f}")
        print(f"  H2 (PRRR > Null-95): {'✅ YES' if h2 else '❌ NO'}")
        if not h2 and empirical_p > 0.95:
            print(f"  → Observed PRRR is in the LOW tail of null (more stable than random)")
            print(f"  → Reframing: 'rank stability under cohort perturbation', not 'rank fragility'")


if __name__ == "__main__":
    main()
