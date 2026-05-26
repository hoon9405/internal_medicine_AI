"""Fig 2 — Var ratio: raw vs 5-replicate repeated-size-matched distribution per task.
This figure makes C6 (falsified H3) visible as a positive figure."""
import json
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from paper_plot_style import plt, save_fig, COLORS

aki = json.load(open("results/m2_v5_max/aki_24h/audit.json"))
vaso = json.load(open("results/m2_v5_max/vasopressor_24h/audit.json"))
rep = json.load(open("results/m3_repeated/distribution_summary.json"))

raw_aki = aki["variance_decomp"]["ratio"]
raw_vaso = vaso["variance_decomp"]["ratio"]
sm_aki = rep["aki_24h"]["var_ratio"]["values"]
sm_vaso = rep["vasopressor_24h"]["var_ratio"]["values"]

fig, axes = plt.subplots(1, 2, figsize=(6.8, 2.8), sharey=False)
for ax, task_name, raw, sm, color in [
    (axes[0], "AKI 24h", raw_aki, sm_aki, COLORS["aki"]),
    (axes[1], "Vasopressor 24h", raw_vaso, sm_vaso, COLORS["vaso"]),
]:
    ax.bar([0], [raw], color=COLORS["raw"], edgecolor="black", linewidth=0.5,
           width=0.5, label="Raw cohort")
    ax.scatter([1] * len(sm), sm, color=color, s=42, edgecolor="black",
               linewidth=0.5, zorder=3, label="Size-matched (5 replicates)")
    ax.boxplot(sm, positions=[1], widths=0.45, showfliers=False,
               patch_artist=True, boxprops=dict(facecolor="none", edgecolor="black"))
    ax.axhline(1.0, color=COLORS["neutral_gray"], linestyle="--", linewidth=0.8)
    ax.set_xticks([0, 1])
    ax.set_xticklabels(["Raw", "Size-matched ×5"])
    ax.set_ylabel(r"Var$_\mathrm{perturbation}$ / Var$_\mathrm{seed}$" if ax is axes[0] else "")
    ax.set_title(task_name, fontsize=10, pad=4)
    ax.set_xlim(-0.6, 1.6)
    ax.text(0, raw + max([raw] + sm) * 0.04, f"{raw:.2f}",
            ha="center", va="bottom", fontsize=8, fontweight="bold")
    if ax is axes[0]:
        ax.legend(loc="upper right", frameon=False, fontsize=7)
fig.suptitle("Cohort variance dominates raw, but H3 (size-matched persistence) is falsified under repetition",
             fontsize=9, y=1.05)
fig.tight_layout()
save_fig(fig, "fig2_repeated_size_match")
