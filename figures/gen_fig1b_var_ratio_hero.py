"""Fig 1 panel (b) — hero: Var ratio bar chart with 95% CI per task (MIMIC, raw)."""
import json
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from paper_plot_style import plt, save_fig, COLORS

aki = json.load(open("results/m2_v5_max/aki_24h/audit.json"))
vaso = json.load(open("results/m2_v5_max/vasopressor_24h/audit.json"))

tasks = ["AKI 24h", "Vasopressor 24h"]
ratios = [aki["variance_decomp"]["ratio"], vaso["variance_decomp"]["ratio"]]
ci_lo = [aki["variance_decomp"]["ratio_ci_lo"], vaso["variance_decomp"]["ratio_ci_lo"]]
ci_hi = [aki["variance_decomp"]["ratio_ci_hi"], vaso["variance_decomp"]["ratio_ci_hi"]]
err_lo = [r - lo for r, lo in zip(ratios, ci_lo)]
err_hi = [hi - r for r, hi in zip(ratios, ci_hi)]

fig, ax = plt.subplots(1, 1, figsize=(3.4, 2.4))
bar_colors = [COLORS["aki"], COLORS["vaso"]]
bars = ax.bar(tasks, ratios, color=bar_colors, edgecolor="black", linewidth=0.5, width=0.55)
ax.errorbar(range(len(tasks)), ratios, yerr=[err_lo, err_hi], fmt="none",
            color="black", capsize=4, linewidth=1)
ax.axhline(1.0, color=COLORS["neutral_gray"], linestyle="--", linewidth=0.8, label="seed-noise baseline")
ax.set_ylabel(r"Var$_\mathrm{perturbation}$ / Var$_\mathrm{seed}$", fontsize=9)
ax.set_ylim(0, max(ci_hi) * 1.15)
for bar, r in zip(bars, ratios):
    ax.text(bar.get_x() + bar.get_width() / 2, r + max(ci_hi) * 0.03,
            f"{r:.2f}", ha="center", va="bottom", fontsize=8, fontweight="bold")
ax.legend(loc="upper left", frameon=False, fontsize=7)
fig.tight_layout()
save_fig(fig, "fig1b_var_ratio_hero")
