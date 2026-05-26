"""M1 pilot — gate decision for M2.

Spec (EXPERIMENT_PLAN.md): 5k MIMIC stays × AKI × 3 perturbations × 3 models × 3 seeds.
Gate: Var_perturbation/Var_seed > 0.5 OR PRRR > 0.05 → proceed to M2.
Else: increase pilot N to 20k before committing to M2.

For M1 we use 2 models (LogReg, XGBoost) — GRU-D is added in M2 since it requires
hourly chartevents extraction (engineering deferred without changing M1 gate).
"""
from __future__ import annotations
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import train_test_split

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from cpl import CohortLibrary, apply_perturbation, cohort_hash
from rsap import variance_decomp, prrr
from tasks.data_loader import load_stays, featurize, feature_columns
from tasks.aki_24h import aki_24h_labels
from models import LogRegModel, XGBModel


SEEDS = (0, 1, 2)
MODELS = [("logreg", LogRegModel), ("xgb", XGBModel)]
TASK = "aki_24h"
PILOT_N = 5000
PERT_IDS = ["P1", "P2", "P5"]  # first_stay, min_los_24h, first24h_min10_labs


def fit_eval(model_cls, X_tr, y_tr, X_te, y_te, seed: int) -> float:
    m = model_cls(seed=seed)
    m.fit(X_tr, y_tr)
    return float(roc_auc_score(y_te, m.predict_proba(X_te)))


def main():
    print("=" * 70)
    print("M1 pilot — MIMIC-IV v2.2, AKI 24h, 5k subsample")
    print(f"Perturbations: {PERT_IDS}    Models: {[n for n, _ in MODELS]}    Seeds: {SEEDS}")
    print("=" * 70)

    print("\n[1/4] Loading MIMIC-IV...")
    t0 = time.time()
    stays = load_stays()
    y_aki = aki_24h_labels(stays)
    print(f"  {len(stays):,} stays, {y_aki.sum():,} AKI positives ({y_aki.mean():.3%}); {time.time() - t0:.1f}s")

    # Subsample 5k stays (deterministic).
    rng_sub = np.random.default_rng(42)
    sub_idx = rng_sub.choice(len(stays), size=PILOT_N, replace=False)
    stays_pilot = stays.iloc[sub_idx].reset_index(drop=True)

    print("\n[2/4] Loading CPL spec...")
    lib = CohortLibrary.from_toml("conf/perturbations_v1.toml")
    perts = [lib.by_id(pid) for pid in PERT_IDS]
    print(f"  loaded {len(perts)} perturbations: {[p.id for p in perts]}")

    print("\n[3/4] Running fits (M=2 models × P=3 perturbations × S=3 seeds = 18 fits)...")
    rows = []
    auroc = np.full((len(MODELS), len(perts), len(SEEDS)), np.nan)
    for p_idx, pert in enumerate(perts):
        cohort = apply_perturbation(stays_pilot, pert)
        if len(cohort) < 200:
            print(f"  [{pert.id}] cohort too small ({len(cohort)}), skipping")
            continue
        h = cohort_hash(cohort["stay_id"].tolist())
        y_pert = y_aki.loc[cohort["stay_id"].values].to_numpy()
        prevalence = y_pert.mean()
        X_pert, _ = featurize(cohort)
        print(f"  [{pert.id}] cohort={len(cohort):,} prev={prevalence:.3%} hash={h[:12]}...")

        for s_idx, seed in enumerate(SEEDS):
            try:
                X_tr, X_te, y_tr, y_te = train_test_split(X_pert, y_pert, test_size=0.2, random_state=seed, stratify=y_pert)
            except ValueError:
                continue
            for m_idx, (mname, mcls) in enumerate(MODELS):
                t = time.time()
                a = fit_eval(mcls, X_tr, y_tr, X_te, y_te, seed)
                auroc[m_idx, p_idx, s_idx] = a
                rows.append({"model": mname, "perturbation": pert.id, "seed": seed, "auroc": a, "time_s": time.time() - t})
                print(f"    {mname:>6s} seed={seed} AUROC={a:.4f} ({time.time() - t:.1f}s)")

    print("\n[4/4] Gate decision...")
    auroc_avg = auroc.mean(axis=2)
    print("\n  AUROC seed-averaged matrix (rows=models, cols=perturbations):")
    print(pd.DataFrame(auroc_avg, index=[m for m, _ in MODELS], columns=PERT_IDS).round(4))

    prrr_value = prrr(auroc_avg, epsilon=1e-3)
    vd = variance_decomp(auroc, default_pert_idx=0, n_bootstrap=200)
    print(f"\n  PRRR = {prrr_value:.4f}")
    print(f"  Var_perturbation = {vd.var_perturbation:.6f}")
    print(f"  Var_seed         = {vd.var_seed:.6f}")
    print(f"  Ratio            = {vd.ratio:.3f}  [95% CI: {vd.ratio_ci_lo:.3f}, {vd.ratio_ci_hi:.3f}]")

    gate_pass = vd.ratio > 0.5 or prrr_value > 0.05
    print("\n" + "=" * 70)
    if gate_pass:
        print(f"M1 PILOT PASS — Var ratio = {vd.ratio:.3f} > 0.5  OR  PRRR = {prrr_value:.4f} > 0.05")
        print("→ proceed to M2 (full cohort, all 7 perturbations, 2 tasks).")
    else:
        print(f"M1 PILOT BORDERLINE — neither gate cleared (ratio={vd.ratio:.3f}, PRRR={prrr_value:.4f})")
        print("→ consider increasing pilot N to 20k or adding more perturbations.")

    out_dir = Path("results/m1")
    out_dir.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(rows).to_csv(out_dir / "results.csv", index=False)
    pd.DataFrame(auroc_avg, index=[m for m, _ in MODELS], columns=PERT_IDS).to_csv(out_dir / "auroc_seed_averaged.csv")
    summary = {
        "prrr": float(prrr_value),
        "var_perturbation": float(vd.var_perturbation),
        "var_seed": float(vd.var_seed),
        "ratio": float(vd.ratio),
        "ratio_ci_lo": float(vd.ratio_ci_lo),
        "ratio_ci_hi": float(vd.ratio_ci_hi),
        "gate_pass": bool(gate_pass),
        "perturbations": PERT_IDS,
        "models": [m for m, _ in MODELS],
        "seeds": list(SEEDS),
        "task": TASK,
        "pilot_n": PILOT_N,
    }
    import json
    with open(out_dir / "summary.json", "w") as f:
        json.dump(summary, f, indent=2)
    print(f"\nSaved: {out_dir}/")


if __name__ == "__main__":
    main()
