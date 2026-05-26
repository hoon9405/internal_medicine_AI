"""M4 lean — eICU AKI replication (P1 default + P4 positive control + P7 negative control).

Per advisor Round 3:
- P4 survives + P7 stays null → method story strengthened
- 둘 다 무너지면 → MIMIC-specific story로 다운스코프

Patient-grouped split. 1 task × 3 perturbations × 3 models × 3 seeds = 27 fits + 2x2 (P4 only) = 36 fits.
"""
from __future__ import annotations
import json
import sys
import time
from itertools import combinations
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import GroupShuffleSplit

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from cpl import CohortLibrary, apply_perturbation, cohort_hash
from rsap import variance_decomp, prrr, lopo_summary
from tasks.eicu_loader import load_eicu_stays, aki_24h_labels_eicu, featurize_eicu
from models import LogRegModel, XGBModel, MLPModel


SEEDS = (0, 1, 2)
MODELS_LIST = [("logreg", LogRegModel), ("xgb", XGBModel), ("mlp", MLPModel)]
EPSILON = 1e-3


def fit_eval(mcls, X_tr, y_tr, X_te, y_te, seed: int) -> float:
    if len(np.unique(y_tr)) < 2 or len(np.unique(y_te)) < 2:
        return float("nan")
    m = mcls(seed=seed)
    m.fit(X_tr, y_tr)
    return float(roc_auc_score(y_te, m.predict_proba(X_te)))


def strict_reversal_count(auroc_avg: np.ndarray, epsilon: float) -> tuple[int, int, int]:
    M, P = auroc_avg.shape
    pp = list(combinations(range(P), 2))
    mp = list(combinations(range(M), 2))
    strict = 0
    tie = 0
    for p, q in pp:
        for i, j in mp:
            d_p = auroc_avg[i, p] - auroc_avg[j, p]
            d_q = auroc_avg[i, q] - auroc_avg[j, q]
            ord_p = 1 if d_p > epsilon else (-1 if d_p < -epsilon else 0)
            ord_q = 1 if d_q > epsilon else (-1 if d_q < -epsilon else 0)
            if ord_p != ord_q:
                if ord_p == 0 or ord_q == 0:
                    tie += 1
                else:
                    strict += 1
    return strict, tie, len(pp) * len(mp)


def main():
    print("=" * 70)
    print("M4 lean — eICU AKI replication (P1 + P4 + P7)")
    print("=" * 70)

    out_dir = Path("results/m4_eicu")
    out_dir.mkdir(parents=True, exist_ok=True)

    t0 = time.time()
    print("\n[1/4] Loading eICU stays...")
    stays = load_eicu_stays()
    print(f"  {len(stays):,} stays, {stays['subject_id'].nunique():,} subjects")

    print("\n[2/4] Computing AKI 24h labels (creatinine-based KDIGO stage 2+)...")
    t = time.time()
    y = aki_24h_labels_eicu(stays)
    print(f"  AKI prevalence: {y.mean():.3%} ({y.sum():,} positives / {len(y):,}); {time.time() - t:.1f}s")

    print("\n[3/4] Loading perturbation spec...")
    lib = CohortLibrary.from_toml("conf/perturbations_eicu.toml")
    perts = lib.for_task("aki_24h", tier="minimal_plausible")
    print(f"  {len(perts)} perturbations: {[p.id for p in perts]}")

    print("\n[4/4] Running fits (3 models × 3 perturbations × 3 seeds = 27 fits)...")
    auroc = np.full((len(MODELS_LIST), len(perts), len(SEEDS)), np.nan)
    rows = []
    for p_idx, pert in enumerate(perts):
        cohort = apply_perturbation(stays, pert)
        if len(cohort) < 200:
            print(f"  [{pert.id}] cohort too small ({len(cohort)}); SKIP")
            continue
        h = cohort_hash(cohort["stay_id"].tolist())
        y_pert = y.loc[cohort["stay_id"].values].to_numpy()
        if y_pert.sum() < 10 or (y_pert == 0).sum() < 10:
            print(f"  [{pert.id}] insufficient class balance; SKIP")
            continue
        X_pert, _ = featurize_eicu(cohort)
        groups = cohort["subject_id"].to_numpy()
        prev = y_pert.mean()
        print(f"  [{pert.id}] cohort={len(cohort):,} subjects={len(np.unique(groups)):,} prev={prev:.3%} hash={h[:12]}...")
        for s_idx, seed in enumerate(SEEDS):
            gss = GroupShuffleSplit(n_splits=1, test_size=0.2, random_state=seed)
            tr_idx, te_idx = next(gss.split(X_pert, y_pert, groups=groups))
            X_tr, X_te = X_pert[tr_idx], X_pert[te_idx]
            y_tr, y_te = y_pert[tr_idx], y_pert[te_idx]
            assert len(set(groups[tr_idx]) & set(groups[te_idx])) == 0, "leakage"
            for m_idx, (mname, mcls) in enumerate(MODELS_LIST):
                t = time.time()
                a = fit_eval(mcls, X_tr, y_tr, X_te, y_te, seed)
                auroc[m_idx, p_idx, s_idx] = a
                rows.append({"task": "aki_24h", "model": mname, "perturbation": pert.id, "seed": seed, "auroc": a, "time_s": time.time() - t})
                print(f"    {mname:>6s} seed={seed} AUROC={a:.4f} ({time.time() - t:.1f}s)")

    pd.DataFrame(rows).to_csv(out_dir / "auroc_long.csv", index=False)

    auroc_avg = np.nanmean(auroc, axis=2)
    pert_ids = [p.id for p in perts]
    print(f"\nAUROC seed-averaged matrix:")
    print(pd.DataFrame(auroc_avg, index=[m for m, _ in MODELS_LIST], columns=pert_ids).round(4))

    prrr_value = prrr(auroc_avg, epsilon=EPSILON)
    strict, tie_em, total = strict_reversal_count(auroc_avg, epsilon=EPSILON)
    vd = variance_decomp(auroc, default_pert_idx=0, n_bootstrap=300)

    print(f"\n=== eICU lean replication results ===")
    print(f"  PRRR (with ties)      = {prrr_value:.4f}")
    print(f"  Strict reversals      = {strict} / {total}")
    print(f"  Tie emergence         = {tie_em} / {total}")
    print(f"  Var ratio             = {vd.ratio:.3f}  [CI lower {vd.ratio_ci_lo:.3f}]")

    # Per-perturbation attribution: drop one P, recompute.
    perturbation_drops = {}
    for k, pid in enumerate(pert_ids):
        keep_idx = [j for j in range(len(pert_ids)) if j != k]
        if len(keep_idx) < 2:
            continue
        new_default = 0 if k == 0 else 0
        sub_auroc = auroc[:, keep_idx, :]
        sub_avg = np.nanmean(sub_auroc, axis=2)
        sub_prrr = prrr(sub_avg, epsilon=EPSILON)
        sub_strict, sub_tie, _ = strict_reversal_count(sub_avg, epsilon=EPSILON)
        sub_vd = variance_decomp(sub_auroc, default_pert_idx=new_default, n_bootstrap=200)
        perturbation_drops[pid] = {
            "var_ratio_without": float(sub_vd.ratio),
            "var_ratio_drop": float(vd.ratio - sub_vd.ratio),
            "strict_without": int(sub_strict),
            "tie_without": int(sub_tie),
        }
    print(f"\n=== Perturbation attribution (drop-one-out) ===")
    for pid, info in perturbation_drops.items():
        print(f"  Without {pid}: ratio={info['var_ratio_without']:.3f}  Δratio={info['var_ratio_drop']:+.3f}  strict={info['strict_without']}  tie={info['tie_without']}")

    # Decision rule.
    print(f"\n=== Decision (per advisor Round 3) ===")
    p4_drop = perturbation_drops.get("P4", {}).get("var_ratio_drop", 0)
    p7_drop = perturbation_drops.get("P7", {}).get("var_ratio_drop", 0)
    p4_survives = p4_drop > 0.5  # P4 is meaningful driver
    p7_null = abs(p7_drop) < 0.5  # P7 has minimal effect
    if p4_survives and p7_null:
        verdict = "✅ method story STRENGTHENED — P4 survives external (drop > 0.5) AND P7 stays null externally"
    elif p4_survives and not p7_null:
        verdict = "🟡 partial — P4 replicates but P7 also matters externally (unexpected; investigate)"
    elif p7_null and not p4_survives:
        verdict = "🟡 partial — P7 confirmed null but P4 doesn't replicate"
    else:
        verdict = "❌ MIMIC-specific story — neither P4 nor P7 behavior replicates"
    print(f"  P4 drop = {p4_drop:+.3f} ({'survives' if p4_survives else 'does not survive'})")
    print(f"  P7 drop = {p7_drop:+.3f} ({'stays null' if p7_null else 'does NOT stay null'})")
    print(f"  → {verdict}")

    summary = {
        "task": "aki_24h_eicu",
        "perturbations": pert_ids,
        "models": [m for m, _ in MODELS_LIST],
        "seeds": list(SEEDS),
        "epsilon": EPSILON,
        "prrr": float(prrr_value),
        "strict_reversals": int(strict),
        "tie_emergence": int(tie_em),
        "total_opportunities": int(total),
        "var_ratio": float(vd.ratio),
        "var_ratio_ci_lo": float(vd.ratio_ci_lo),
        "perturbation_drops": perturbation_drops,
        "verdict": verdict,
        "auroc_seed_averaged": pd.DataFrame(auroc_avg, index=[m for m, _ in MODELS_LIST], columns=pert_ids).to_dict(),
    }
    with open(out_dir / "audit.json", "w") as f:
        json.dump(summary, f, indent=2)
    print(f"\nSaved: {out_dir}/")
    print(f"Total wall: {time.time() - t0:.1f}s")


if __name__ == "__main__":
    main()
