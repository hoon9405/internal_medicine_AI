"""Fig 6 — PRRR observed vs Null-A 1000-draw distribution."""
import json
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).parent))
from paper_plot_style import plt, save_fig, COLORS

null_aki = np.load("results/faithful_null/aki_24h_null_prrr.npy")
null_vaso = np.load("results/faithful_null/vasopressor_24h_null_prrr.npy")
sum_aki = json.load(open("results/faithful_null/aki_24h_summary.json"))
sum_vaso = json.load(open("results/faithful_null/vasopressor_24h_summary.json"))

fig, axes = plt.subplots(1, 2, figsize=(6.8, 2.6), sharey=False)
for ax, null, summ, color, name in [
    (axes[0], null_aki, sum_aki, COLORS["aki"], "AKI 24h"),
    (axes[1], null_vaso, sum_vaso, COLORS["vaso"], "Vasopressor 24h"),
]:
    bins = np.linspace(0, max(null.max(), summ["observed_prrr"]) * 1.1 + 0.01, 30)
    ax.hist(null, bins=bins, color=COLORS["ci_band"], edgecolor="black",
            linewidth=0.3, label="Null-A (size-matched, 1000 draws)")
    ax.axvline(summ["observed_prrr"], color=color, linewidth=2,
               label=f"Observed PRRR = {summ['observed_prrr']:.4f}")
    ax.axvline(summ["null_95th"], color=COLORS["neutral_gray"], linestyle="--",
               linewidth=0.9, label=f"Null 95th = {summ['null_95th']:.4f}")
    ax.set_xlabel("PRRR")
    if ax is axes[0]:
        ax.set_ylabel("Null-draw count")
    ax.set_title(f"{name}  (empirical p = {summ['empirical_p_value']:.3f})", fontsize=9, pad=3)
    ax.legend(frameon=False, fontsize=6, loc="upper right")

fig.suptitle("Observed PRRR exceeds size-matched evaluation-side null on both tasks",
             fontsize=9, y=1.02)
fig.tight_layout()
save_fig(fig, "fig6_null_a")
