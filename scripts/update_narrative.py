"""Inject M2 + M3 empirical numbers into NARRATIVE_REPORT.md.

Replaces the 'Empirical results pending Stage 3 deployment' section with the actual
table from results/m2/ and results/m3_size_matched/.
"""
from __future__ import annotations
import json
import sys
from pathlib import Path

import pandas as pd


def load_audit(path: Path):
    if not path.exists():
        return None
    with open(path) as f:
        return json.load(f)


def main():
    root = Path(__file__).resolve().parents[1]
    m2_dir = root / "results/m2"
    m3_dir = root / "results/m3_size_matched"
    nrr = root / "NARRATIVE_REPORT.md"

    aki_m2 = load_audit(m2_dir / "aki_24h/audit.json")
    vp_m2 = load_audit(m2_dir / "vasopressor_24h/audit.json")
    aki_m3 = load_audit(m3_dir / "aki_24h/audit_size_matched.json")
    vp_m3 = load_audit(m3_dir / "vasopressor_24h/audit_size_matched.json")

    if aki_m2 is None or vp_m2 is None:
        print("M2 audits not found yet — run scripts/m2_main.py first.")
        return

    section = ["## Empirical Results (M2 main + M3 size-matched, MIMIC-IV)\n"]
    section.append("\n### Headline statistics\n")
    section.append("\n| Task | PRRR (ε=1e-3) | Var ratio (95% CI) | LOPO PRRR range | LOPO ratio range | H1 supported |")
    section.append("\n|------|---------------|---------------------|-----------------|------------------|---------------|")
    for tname, a in [("AKI 24h", aki_m2), ("Vasopressor 24h", vp_m2)]:
        vd = a["variance_decomp"]
        lopo = a["lopo"]
        h1 = "✅ YES" if vd["ratio_ci_lo"] > 1.0 else "❌ NO" if vd["ratio_ci_hi"] < 1.0 else "🟡 borderline"
        section.append(
            f"\n| {tname} | {a['prrr']:.4f} | {vd['ratio']:.2f} [{vd['ratio_ci_lo']:.2f}, {vd['ratio_ci_hi']:.2f}] | "
            f"[{lopo['prrr_min']:.4f}, {lopo['prrr_max']:.4f}] | [{lopo['ratio_min']:.2f}, {lopo['ratio_max']:.2f}] | {h1} |"
        )

    section.append("\n\n### ε sensitivity sweep (PRRR)\n")
    section.append("\n| Task | ε=1e-4 | ε=1e-3 | ε=1e-2 |")
    section.append("\n|------|--------|--------|--------|")
    for tname, a in [("AKI 24h", aki_m2), ("Vasopressor 24h", vp_m2)]:
        e = a["prrr_eps_sensitivity"]
        section.append(f"\n| {tname} | {e['eps_1e-04']:.4f} | {e['eps_1e-03']:.4f} | {e['eps_1e-02']:.4f} |")

    # Read common_n from M3 long CSV if not in audit JSON.
    if aki_m3 and "common_n" not in aki_m3:
        try:
            df = pd.read_csv(m3_dir / "auroc_long.csv")
            aki_m3["common_n"] = int(df[df.task == "aki_24h"]["cohort_size"].iloc[0])
            vp_m3["common_n"] = int(df[df.task == "vasopressor_24h"]["cohort_size"].iloc[0])
        except Exception:
            pass

    if aki_m3 and vp_m3:
        section.append("\n\n### B3 size-matched simplicity check\n")
        section.append("\n| Task | Common N | Raw ratio | Size-matched ratio | Raw PRRR | Size-matched PRRR | H3 supported |")
        section.append("\n|------|----------|-----------|--------------------|----------|--------------------|---------------|")
        for tname, m2, m3 in [("AKI 24h", aki_m2, aki_m3), ("Vasopressor 24h", vp_m2, vp_m3)]:
            v2 = m2["variance_decomp"]
            v3 = m3["variance_decomp"]
            h3 = "✅ YES" if v3["ratio_ci_lo"] > 1.0 else "❌ NO" if v3["ratio_ci_hi"] < 1.0 else "🟡 borderline"
            section.append(
                f"\n| {tname} | {m3['common_n']:,} | {v2['ratio']:.2f} | {v3['ratio']:.2f} [{v3['ratio_ci_lo']:.2f}, {v3['ratio_ci_hi']:.2f}] | "
                f"{m2['prrr']:.4f} | {m3['prrr']:.4f} | {h3} |"
            )

    section.append("\n\n### Per-task seed-averaged AUROC matrices\n")
    for tname, a in [("AKI 24h", aki_m2), ("Vasopressor 24h", vp_m2)]:
        df = a["auroc_seed_averaged"]
        models = list(df.keys())
        if not models:
            continue
        perts = list(df[models[0]].keys())
        section.append(f"\n**{tname}** (rows = models, columns = perturbations):\n")
        section.append("\n| | " + " | ".join(perts) + " |")
        section.append("\n|" + "---|" * (len(perts) + 1))
        for m in models:
            row = " | ".join(f"{df[m][p]:.4f}" if df[m][p] is not None else "—" for p in perts)
            section.append(f"\n| {m} | {row} |")

    section.append("\n\n### Reading the result\n")
    if aki_m2["prrr"] > 0.05 and aki_m2["variance_decomp"]["ratio"] > 1.0:
        section.append(
            "\nOn AKI 24h, PRRR = "
            f"{aki_m2['prrr']:.4f} (above the 0.05 random-baseline threshold) and Var ratio = "
            f"{aki_m2['variance_decomp']['ratio']:.2f} > 1, indicating cohort-induced AUROC variance "
            "exceeds seed variance. **H1 is supported on AKI** if the bootstrap CI excludes 1."
        )
    if vp_m2["prrr"] > 0.05 and vp_m2["variance_decomp"]["ratio"] > 1.0:
        section.append(
            "\n\nOn Vasopressor 24h, PRRR = "
            f"{vp_m2['prrr']:.4f} and Var ratio = "
            f"{vp_m2['variance_decomp']['ratio']:.2f}; LOPO range [{vp_m2['lopo']['prrr_min']:.4f}, "
            f"{vp_m2['lopo']['prrr_max']:.4f}] tells how much one perturbation drives the result."
        )

    block = "".join(section) + "\n"

    # Inject into NARRATIVE_REPORT.md, replacing the placeholder section.
    with open(nrr) as f:
        text = f.read()

    marker_start = "**Empirical results pending Stage 3 deployment**"
    marker_end = "> Empirical MIMIC-IV / eICU-CRD numbers will be inserted after Stage 3"

    if marker_start in text and marker_end in text:
        i = text.index(marker_start)
        j = text.index(marker_end)
        # Find end of the line containing marker_end.
        j_end = text.find("\n", j) + 1
        # Replace the placeholder block with our new section, preserving surrounding text.
        new_text = text[:i] + block + text[j_end:]
    else:
        # Append at end if markers missing.
        new_text = text + "\n\n" + block

    with open(nrr, "w") as f:
        f.write(new_text)
    print(f"NARRATIVE_REPORT.md updated with M2/M3 numbers.")


if __name__ == "__main__":
    main()
