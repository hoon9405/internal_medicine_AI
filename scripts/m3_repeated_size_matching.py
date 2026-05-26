"""Repeated size-matching (Round 2 ed-review TOP PRIORITY).

Run M3-style size-matched grid with 5 different downsample seeds.
For each replicate report:
  - Var ratio (CI lower)
  - PRRR (with-ties) AND strict reversal count
  - Tie-emergence count
  - LOPO ratio_min

Output a *distribution* of these metrics, not a point estimate.

Decision rule (per advisor):
  - If Var ratio swings substantially across seeds → H3 must be downgraded.
  - If Var ratio is stable AND > 1 across all seeds → H3 holds; proceed to eICU.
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
from tasks.data_loader import load_stays, featurize
from tasks.aki_24h import aki_24h_labels
from tasks.vasopressor_24h import vasopressor_24h_labels
from models import LogRegModel, XGBModel, MLPModel


SEEDS = (0, 1, 2)
MODELS_LIST = [("logreg", LogRegModel), ("xgb", XGBModel), ("mlp", MLPModel)]
TASKS = [("aki_24h", aki_24h_labels), ("vasopressor_24h", vasopressor_24h_labels)]
EPSILON = 1e-3
DOWNSAMPLE_SEEDS = (42, 43, 44, 45, 46)  # 5 replicates


def fit_eval(mcls, X_tr, y_tr, X_te, y_te, seed: int) -> float:
    if len(np.unique(y_tr)) < 2 or len(np.unique(y_te)) < 2:
        return float("nan")
    m = mcls(seed=seed)
    m.fit(X_tr, y_tr)
    return float(roc_auc_score(y_te, m.predict_proba(X_te)))


def strict_reversal_count(auroc_avg: np.ndarray, epsilon: float) -> tuple[int, int, int]:
    """Returns (strict_reversals, tie_emergence, total_opportunities)."""
    M, P = auroc_avg.shape
    pert_pairs = list(combinations(range(P), 2))
    model_pairs = list(combinations(range(M), 2))
    total = len(pert_pairs) * len(model_pairs)
    strict = 0
    tie_emerge = 0
    for p, q in pert_pairs:
        for i, j in model_pairs:
            d_p = auroc_avg[i, p] - auroc_avg[j, p]
            d_q = auroc_avg[i, q] - auroc_avg[j, q]
            ord_p = 1 if d_p > epsilon else (-1 if d_p < -epsilon else 0)
            ord_q = 1 if d_q > epsilon else (-1 if d_q < -epsilon else 0)
            if ord_p != ord_q:
                if ord_p == 0 or ord_q == 0:
                    tie_emerge += 1
                else:
                    strict += 1
    return strict, tie_emerge, total


def patient_grouped_downsample(cohort: pd.DataFrame, target_n: int, rng: np.random.Generator) -> pd.DataFrame:
    """Patient-grouped downsample: pick subjects until cumulative stay count ≥ target_n."""
    subjects = cohort["subject_id"].unique()
    rng.shuffle(subjects)
    counts = cohort.groupby("subject_id").size()
    cumulative = 0
    chosen_subjects = []
    for s in subjects:
        chosen_subjects.append(s)
        cumulative += counts[s]
        if cumulative >= target_n:
            break
    sub = cohort[cohort["subject_id"].isin(chosen_subjects)].reset_index(drop=True)
    if len(sub) > target_n:
        sub = sub.iloc[:target_n].reset_index(drop=True)  # keep first target_n stays
    return sub


def run_replicate(stays: pd.DataFrame, y_by_task: dict, perts_by_task: dict, common_n_by_task: dict, ds_seed: int) -> dict:
    rng = np.random.default_rng(ds_seed)
    out = {"downsample_seed": ds_seed, "by_task": {}}

    for tname in y_by_task:
        y = y_by_task[tname]
        perts = perts_by_task[tname]
        common_n = common_n_by_task[tname]

        auroc = np.full((len(MODELS_LIST), len(perts), len(SEEDS)), np.nan)
        for p_idx, pert in enumerate(perts):
            full_cohort = apply_perturbation(stays, pert)
            cohort = patient_grouped_downsample(full_cohort, common_n, rng)
            y_pert = y.loc[cohort["stay_id"].values].to_numpy()
            if y_pert.sum() < 5 or (y_pert == 0).sum() < 5:
                continue
            X_pert, _ = featurize(cohort)
            groups = cohort["subject_id"].to_numpy()
            for s_idx, seed in enumerate(SEEDS):
                gss = GroupShuffleSplit(n_splits=1, test_size=0.2, random_state=seed)
                tr_idx, te_idx = next(gss.split(X_pert, y_pert, groups=groups))
                X_tr, X_te = X_pert[tr_idx], X_pert[te_idx]
                y_tr, y_te = y_pert[tr_idx], y_pert[te_idx]
                for m_idx, (mname, mcls) in enumerate(MODELS_LIST):
                    auroc[m_idx, p_idx, s_idx] = fit_eval(mcls, X_tr, y_tr, X_te, y_te, seed)

        auroc_avg = np.nanmean(auroc, axis=2)
        prrr_value = prrr(auroc_avg, epsilon=EPSILON)
        strict, tie_em, total_opp = strict_reversal_count(auroc_avg, epsilon=EPSILON)
        vd = variance_decomp(auroc, default_pert_idx=0, n_bootstrap=300)
        lopo = lopo_summary(auroc, default_pert_idx=0, epsilon=EPSILON)
        out["by_task"][tname] = {
            "prrr_with_ties": float(prrr_value),
            "strict_reversals": int(strict),
            "tie_emergence": int(tie_em),
            "total_opportunities": int(total_opp),
            "var_ratio": float(vd.ratio),
            "var_ratio_ci_lo": float(vd.ratio_ci_lo),
            "lopo_ratio_min": float(lopo.ratio_min),
            "lopo_ratio_max": float(lopo.ratio_max),
            "lopo_prrr_min": float(lopo.prrr_min),
            "lopo_prrr_max": float(lopo.prrr_max),
        }
    return out


def main():
    out_dir = Path("results/m3_repeated")
    out_dir.mkdir(parents=True, exist_ok=True)

    print("=" * 70)
    print(f"Repeated size-matching — {len(DOWNSAMPLE_SEEDS)} replicates × {len(TASKS)} tasks")
    print("=" * 70)

    t0 = time.time()
    stays = load_stays()
    lib = CohortLibrary.from_toml("conf/perturbations_v1.toml")

    y_by_task = {tname: lfn(stays) for tname, lfn in TASKS}
    perts_by_task = {tname: lib.for_task(tname, tier="minimal_plausible") for tname, _ in TASKS}

    # Determine common N per task = min cohort size across perturbations.
    common_n_by_task = {}
    for tname in y_by_task:
        sizes = [len(apply_perturbation(stays, p)) for p in perts_by_task[tname]]
        common_n_by_task[tname] = min(s for s in sizes if s >= 200)
    for tname, n in common_n_by_task.items():
        print(f"  {tname}: common N = {n:,}")

    all_replicates = []
    for ds_seed in DOWNSAMPLE_SEEDS:
        print(f"\n--- Downsample seed = {ds_seed} ---")
        t = time.time()
        rep = run_replicate(stays, y_by_task, perts_by_task, common_n_by_task, ds_seed)
        for tname, info in rep["by_task"].items():
            print(f"  {tname:>20s}: ratio={info['var_ratio']:.3f} [CI lo {info['var_ratio_ci_lo']:.3f}], "
                  f"strict={info['strict_reversals']}/{info['total_opportunities']}, "
                  f"tie={info['tie_emergence']}, LOPO_min={info['lopo_ratio_min']:.3f}")
        all_replicates.append(rep)
        print(f"  ({time.time() - t:.1f}s)")

    with open(out_dir / "replicates.json", "w") as f:
        json.dump(all_replicates, f, indent=2)

    # Aggregate distribution per task.
    print("\n" + "=" * 70)
    print("DISTRIBUTION across downsample seeds")
    print("=" * 70)
    summary = {}
    for tname in y_by_task:
        ratios = [r["by_task"][tname]["var_ratio"] for r in all_replicates if tname in r["by_task"]]
        ci_los = [r["by_task"][tname]["var_ratio_ci_lo"] for r in all_replicates if tname in r["by_task"]]
        strict_counts = [r["by_task"][tname]["strict_reversals"] for r in all_replicates if tname in r["by_task"]]
        tie_counts = [r["by_task"][tname]["tie_emergence"] for r in all_replicates if tname in r["by_task"]]
        lopo_mins = [r["by_task"][tname]["lopo_ratio_min"] for r in all_replicates if tname in r["by_task"]]
        summary[tname] = {
            "var_ratio": {"mean": float(np.mean(ratios)), "std": float(np.std(ratios)), "min": float(np.min(ratios)), "max": float(np.max(ratios)), "values": ratios},
            "var_ratio_ci_lo": {"min": float(np.min(ci_los)), "max": float(np.max(ci_los)), "values": ci_los},
            "strict_reversals": {"mean": float(np.mean(strict_counts)), "std": float(np.std(strict_counts)), "values": strict_counts},
            "tie_emergence": {"mean": float(np.mean(tie_counts)), "std": float(np.std(tie_counts)), "values": tie_counts},
            "lopo_ratio_min": {"min": float(np.min(lopo_mins)), "max": float(np.max(lopo_mins)), "values": lopo_mins},
        }
        print(f"\n{tname}:")
        print(f"  Var ratio: {np.mean(ratios):.2f} ± {np.std(ratios):.2f}  [range {min(ratios):.2f}, {max(ratios):.2f}]")
        print(f"  Strict reversals: {np.mean(strict_counts):.1f} ± {np.std(strict_counts):.1f}  [values {strict_counts}]")
        print(f"  Tie emergence:    {np.mean(tie_counts):.1f} ± {np.std(tie_counts):.1f}  [values {tie_counts}]")
        print(f"  LOPO ratio_min:   range [{min(lopo_mins):.2f}, {max(lopo_mins):.2f}]")
        # Decision rule:
        all_ratios_above_1 = all(r > 1.0 for r in ratios)
        all_ci_lo_above_1 = all(c > 1.0 for c in ci_los)
        all_lopo_above_1 = all(l > 1.0 for l in lopo_mins)
        print(f"  Decision: ratio>1 always? {all_ratios_above_1}; CI lower>1 always? {all_ci_lo_above_1}; LOPO_min>1 always? {all_lopo_above_1}")
        if all_ratios_above_1 and all_ci_lo_above_1:
            print(f"  → H3 STABLE on {tname}")
        elif all_ratios_above_1:
            print(f"  → H3 partially supported on {tname} (point > 1 but CI varies)")
        else:
            print(f"  → H3 NOT robust on {tname}")

    with open(out_dir / "distribution_summary.json", "w") as f:
        json.dump(summary, f, indent=2)
    print(f"\nTotal wall: {time.time() - t0:.1f}s")
    print(f"Saved: {out_dir}/")


if __name__ == "__main__":
    main()
