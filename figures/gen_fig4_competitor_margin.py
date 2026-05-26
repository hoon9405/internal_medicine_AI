"""Fig 4 — Strict reversal: 3-model vs 5-model demonstrating competitor-margin-dependence.
Plus eICU vasopressor (5-model) for external corroboration."""
import json
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).parent))
from paper_plot_style import plt, save_fig, COLORS

# 3-model values (from earlier audit, recorded in narrative):
# AKI raw: 6/63; Vaso raw: 0/45 (all ties).
# 5-model values (from m2_v5_max audit):
v5_aki = json.load(open("results/m2_v5_max/aki_24h/audit.json"))
v5_vaso = json.load(open("results/m2_v5_max/vasopressor_24h/audit.json"))
eicu_vaso = json.load(open("results/m4_eicu_vaso/audit.json"))

# Strict reversal RATES (per opportunity).
data = {
    "MIMIC AKI": {
        "3-model": (6, 63),
        "5-model": (v5_aki["strict_reversals"], v5_aki["total_opportunities"]),
    },
    "MIMIC Vaso": {
        "3-model": (0, 45),
        "5-model": (v5_vaso["strict_reversals"], v5_vaso["total_opportunities"]),
    },
    "eICU Vaso": {
        "3-model": None,
        "5-model": (eicu_vaso["strict_reversals"], eicu_vaso["total_opportunities"]),
    },
}

fig, ax = plt.subplots(1, 1, figsize=(6.0, 2.8))
labels = list(data.keys())
x = np.arange(len(labels))
w = 0.35

three_rates = [data[L]["3-model"][0] / data[L]["3-model"][1] if data[L]["3-model"] else None for L in labels]
five_rates = [data[L]["5-model"][0] / data[L]["5-model"][1] for L in labels]

three_x = [xi - w / 2 for xi, r in zip(x, three_rates) if r is not None]
three_y = [r for r in three_rates if r is not None]
ax.bar(three_x, three_y, w, color=COLORS["raw"], edgecolor="black", linewidth=0.4,
       label="3 model families (LogReg, XGB, MLP)")
ax.bar(x + w / 2, five_rates, w, color=COLORS["xgb"], edgecolor="black", linewidth=0.4,
       label="5 model families (+ LightGBM near-tied to XGB, + XGB-shallow)")
ax.set_xticks(x)
ax.set_xticklabels(labels, fontsize=9)
ax.set_ylabel("Strict rank-reversal rate", fontsize=9)
ax.set_ylim(0, max(max(three_y), max(five_rates)) * 1.5 + 0.005)

# Annotate counts.
for xi, r, raw_pair in zip([xi - w / 2 for xi in x], three_rates,
                            [data[L]["3-model"] for L in labels]):
    if r is not None:
        ax.text(xi, r + 0.001, f"{raw_pair[0]}/{raw_pair[1]}", ha="center",
                va="bottom", fontsize=7)
for xi, r, pair in zip(x + w / 2, five_rates, [data[L]["5-model"] for L in labels]):
    ax.text(xi, r + 0.001, f"{pair[0]}/{pair[1]}", ha="center",
            va="bottom", fontsize=7, fontweight="bold")
ax.legend(loc="upper left", frameon=False, fontsize=7.5)
fig.suptitle("Competitor-margin-dependence: adding LightGBM (within 0.005 AUROC of XGB) reveals hidden rank fragility",
             fontsize=9, y=1.01)
fig.tight_layout()
save_fig(fig, "fig4_competitor_margin")
