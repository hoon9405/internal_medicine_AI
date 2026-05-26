"""Build paper-ready tables from M2 + M3 results.

Produces:
    paper/table1_variance_decomp.md   — Var_perturbation/Var_seed per (task, model)
    paper/table2_prrr_summary.md      — PRRR + LOPO + ε sensitivity per task
    paper/table3_size_matched.md      — B1 vs B3 (size-matched) comparison
    paper/figure1_data.csv            — variance ratio bar chart data
    paper/figure3_data.csv            — rank spaghetti plot data
"""
from __future__ import annotations
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))


def load_audit(path: Path) -> dict:
    if not path.exists():
        return None
    with open(path) as f:
        return json.load(f)


def main():
    out_dir = Path("paper")
    out_dir.mkdir(parents=True, exist_ok=True)

    m2_dir = Path("results/m2")
    m3_dir = Path("results/m3_size_matched")
    tasks = ["aki_24h", "vasopressor_24h"]

    # Table 1: variance decomposition (M2 main).
    rows = []
    for t in tasks:
        a = load_audit(m2_dir / t / "audit.json")
        if a is None:
            continue
        vd = a["variance_decomp"]
        rows.append({
            "task": t,
            "var_perturbation": vd["var_perturbation"],
            "var_seed": vd["var_seed"],
            "ratio": vd["ratio"],
            "ratio_ci_lo": vd["ratio_ci_lo"],
            "ratio_ci_hi": vd["ratio_ci_hi"],
            "h1_supported": vd["ratio_ci_lo"] > 1.0,
        })
    if rows:
        df1 = pd.DataFrame(rows)
        df1.to_csv(out_dir / "table1_variance_decomp.csv", index=False)
        with open(out_dir / "table1_variance_decomp.md", "w") as f:
            f.write("# Table 1 — Within-model AUROC delta variance decomposition (M2 main MIMIC-IV)\n\n")
            f.write("| Task | Var_perturbation | Var_seed | Ratio | 95% CI | H1 supported? |\n")
            f.write("|------|------------------|----------|-------|--------|---------------|\n")
            for r in rows:
                supp = "✅ YES" if r["h1_supported"] else "❌ NO"
                f.write(f"| {r['task']} | {r['var_perturbation']:.6f} | {r['var_seed']:.6f} | {r['ratio']:.2f} | [{r['ratio_ci_lo']:.2f}, {r['ratio_ci_hi']:.2f}] | {supp} |\n")
        df1.to_csv(out_dir / "figure1_data.csv", index=False)
        print("✅ Table 1 + Figure 1 data written")

    # Table 2: PRRR + LOPO + epsilon sensitivity (M2 main).
    rows = []
    for t in tasks:
        a = load_audit(m2_dir / t / "audit.json")
        if a is None:
            continue
        rows.append({
            "task": t,
            "prrr": a["prrr"],
            "prrr_eps_1e-4": a["prrr_eps_sensitivity"]["eps_1e-04"],
            "prrr_eps_1e-3": a["prrr_eps_sensitivity"]["eps_1e-03"],
            "prrr_eps_1e-2": a["prrr_eps_sensitivity"]["eps_1e-02"],
            "lopo_min": a["lopo"]["prrr_min"],
            "lopo_median": a["lopo"]["prrr_median"],
            "lopo_max": a["lopo"]["prrr_max"],
            "lopo_ratio_min": a["lopo"]["ratio_min"],
            "lopo_ratio_max": a["lopo"]["ratio_max"],
        })
    if rows:
        df2 = pd.DataFrame(rows)
        df2.to_csv(out_dir / "table2_prrr_summary.csv", index=False)
        with open(out_dir / "table2_prrr_summary.md", "w") as f:
            f.write("# Table 2 — PRRR summary + LOPO robustness + ε sensitivity (M2 main MIMIC-IV)\n\n")
            f.write("| Task | PRRR (ε=1e-3) | ε=1e-4 | ε=1e-2 | LOPO PRRR range | LOPO ratio range |\n")
            f.write("|------|---------------|--------|--------|-----------------|------------------|\n")
            for r in rows:
                f.write(f"| {r['task']} | {r['prrr']:.4f} | {r['prrr_eps_1e-4']:.4f} | {r['prrr_eps_1e-2']:.4f} | [{r['lopo_min']:.4f}, {r['lopo_max']:.4f}] | [{r['lopo_ratio_min']:.2f}, {r['lopo_ratio_max']:.2f}] |\n")
        print("✅ Table 2 written")

    # Table 3: B1 vs B3 (size-matched).
    rows = []
    for t in tasks:
        a2 = load_audit(m2_dir / t / "audit.json")
        a3 = load_audit(m3_dir / t / "audit_size_matched.json")
        if a2 is None or a3 is None:
            continue
        if "common_n" not in a3:
            try:
                df = pd.read_csv(m3_dir / "auroc_long.csv")
                a3["common_n"] = int(df[df.task == t]["cohort_size"].iloc[0])
            except Exception:
                a3["common_n"] = -1
        rows.append({
            "task": t,
            "raw_ratio": a2["variance_decomp"]["ratio"],
            "raw_ratio_ci": [a2["variance_decomp"]["ratio_ci_lo"], a2["variance_decomp"]["ratio_ci_hi"]],
            "raw_prrr": a2["prrr"],
            "size_matched_n": a3["common_n"],
            "size_matched_ratio": a3["variance_decomp"]["ratio"],
            "size_matched_ratio_ci": [a3["variance_decomp"]["ratio_ci_lo"], a3["variance_decomp"]["ratio_ci_hi"]],
            "size_matched_prrr": a3["prrr"],
            "h3_supported": a3["variance_decomp"]["ratio_ci_lo"] > 1.0,
        })
    if rows:
        df3 = pd.DataFrame(rows)
        df3.to_csv(out_dir / "table3_size_matched.csv", index=False)
        with open(out_dir / "table3_size_matched.md", "w") as f:
            f.write("# Table 3 — B1 (raw) vs B3 (size-matched) — H3 simplicity check\n\n")
            f.write("| Task | Raw Var ratio (95% CI) | Raw PRRR | Size-matched N | Size-matched ratio (95% CI) | Size-matched PRRR | H3 (effect persists)? |\n")
            f.write("|------|-----------------------|----------|----------------|------------------------------|--------------------|----------------------|\n")
            for r in rows:
                supp = "✅ YES" if r["h3_supported"] else "❌ NO"
                f.write(f"| {r['task']} | {r['raw_ratio']:.2f} [{r['raw_ratio_ci'][0]:.2f}, {r['raw_ratio_ci'][1]:.2f}] | {r['raw_prrr']:.4f} | {r['size_matched_n']:,} | {r['size_matched_ratio']:.2f} [{r['size_matched_ratio_ci'][0]:.2f}, {r['size_matched_ratio_ci'][1]:.2f}] | {r['size_matched_prrr']:.4f} | {supp} |\n")
        print("✅ Table 3 written")

    # Figure 3 data: rank spaghetti.
    if (m2_dir / "auroc_long.csv").exists():
        long_df = pd.read_csv(m2_dir / "auroc_long.csv")
        # For each (task, perturbation, model): seed-avg AUROC, then rank within (task, perturbation) over models.
        long_df["auroc_seed_avg"] = long_df.groupby(["task", "perturbation", "model"])["auroc"].transform("mean")
        ranking_input = long_df.drop_duplicates(["task", "perturbation", "model"])[["task", "perturbation", "model", "auroc_seed_avg"]]
        ranking_input["rank"] = ranking_input.groupby(["task", "perturbation"])["auroc_seed_avg"].rank(ascending=False, method="min")
        ranking_input.to_csv(out_dir / "figure3_data.csv", index=False)
        print("✅ Figure 3 (rank spaghetti) data written")

    print(f"\nAll paper-ready artifacts in: {out_dir}/")


if __name__ == "__main__":
    main()
