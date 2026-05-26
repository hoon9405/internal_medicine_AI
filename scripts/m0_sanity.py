"""M0 sanity — pipeline + metric correctness on real MIMIC-IV data.

Gate: each model AUROC > 0.6 on default cohort × 5k stays subset for AKI 24h.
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

from cpl import cohort_hash
from tasks.data_loader import load_stays, featurize, feature_columns
from tasks.aki_24h import aki_24h_labels
from tasks.vasopressor_24h import vasopressor_24h_labels
from models import LogRegModel, XGBModel


def main():
    print("=" * 70)
    print("M0 sanity — MIMIC-IV v2.2, default cohort, 5k subsample")
    print("=" * 70)

    t0 = time.time()
    print("\n[1/5] Loading MIMIC-IV stays + derived...")
    stays = load_stays()
    print(f"  loaded {len(stays):,} stays in {time.time() - t0:.1f}s")

    print("\n[2/5] Computing labels...")
    t = time.time()
    y_aki = aki_24h_labels(stays)
    y_vp = vasopressor_24h_labels(stays)
    print(f"  AKI prevalence:        {y_aki.mean():.3%}  ({y_aki.sum():,} positives / {len(y_aki):,})")
    print(f"  Vasopressor prevalence: {y_vp.mean():.3%}  ({y_vp.sum():,} positives / {len(y_vp):,})")
    print(f"  in {time.time() - t:.1f}s")

    print("\n[3/5] Default cohort (no perturbation), subsample to 5k...")
    rng = np.random.default_rng(0)
    sample_idx = rng.choice(len(stays), size=min(5000, len(stays)), replace=False)
    sub = stays.iloc[sample_idx].reset_index(drop=True)
    sub_y = y_aki.loc[sub["stay_id"].values].to_numpy()
    print(f"  cohort size: {len(sub):,}")
    print(f"  AKI prevalence in sample: {sub_y.mean():.3%}")
    h = cohort_hash(sub["stay_id"].tolist())
    print(f"  cohort SHA-256: {h[:16]}...")

    print("\n[4/5] Featurizing...")
    t = time.time()
    X, fc = featurize(sub)
    print(f"  feature matrix: {X.shape}, {len(fc)} features, {time.time() - t:.1f}s")

    print("\n[5/5] Fitting LogReg + XGBoost (3-model M0; GRU-D added in M2)...")
    X_tr, X_te, y_tr, y_te = train_test_split(X, sub_y, test_size=0.2, random_state=0, stratify=sub_y)

    results = []
    for ModelCls in [LogRegModel, XGBModel]:
        t = time.time()
        m = ModelCls(seed=0)
        m.fit(X_tr, y_tr)
        p_te = m.predict_proba(X_te)
        auroc = roc_auc_score(y_te, p_te)
        dt = time.time() - t
        print(f"  {ModelCls.name:>10s}: AUROC = {auroc:.4f}   ({dt:.1f}s)")
        results.append({"model": ModelCls.name, "auroc": auroc, "time_s": dt})

    print("\n" + "=" * 70)
    aurocs = [r["auroc"] for r in results]
    if all(a > 0.6 for a in aurocs):
        print(f"M0 SANITY PASS — all 2/2 models AUROC > 0.6 (min={min(aurocs):.4f}, max={max(aurocs):.4f})")
    else:
        print(f"M0 SANITY FAIL — at least one model AUROC <= 0.6 (min={min(aurocs):.4f})")

    out_dir = Path("results/m0")
    out_dir.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(results).to_csv(out_dir / "results.csv", index=False)
    with open(out_dir / "cohort_hash.txt", "w") as f:
        f.write(h + "\n")
    print(f"\nSaved: {out_dir}/results.csv")


if __name__ == "__main__":
    main()
