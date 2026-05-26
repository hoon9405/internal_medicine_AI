"""Fig 5 — eICU mechanism replication: AUROC delta per (perturbation, model)."""
import json
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).parent))
from paper_plot_style import plt, save_fig, COLORS

eicu_aki = json.load(open("results/m4_eicu/audit.json"))
eicu_vaso = json.load(open("results/m4_eicu_vaso/audit.json"))

def deltas_pert_first(auroc_dict, default_pert="P1"):
    """auroc_dict[pert][model] schema."""
    perts = sorted(auroc_dict.keys())
    models = list(auroc_dict[perts[0]].keys())
    out = {m: {p: auroc_dict[p][m] - auroc_dict[default_pert][m] for p in perts} for m in models}
    return out, perts, models


def deltas_model_first(auroc_dict, default_pert="P1"):
    """auroc_dict[model][pert] schema."""
    models = list(auroc_dict.keys())
    perts = sorted(auroc_dict[models[0]].keys())
    out = {m: {p: auroc_dict[m][p] - auroc_dict[m][default_pert] for p in perts} for m in models}
    return out, perts, models

# Both eICU audits use pert→model schema.
aki_d, aki_perts, aki_models = deltas_pert_first(eicu_aki["auroc_seed_averaged"])
vaso_d, vaso_perts, vaso_models = deltas_pert_first(eicu_vaso["auroc_avg"])

fig, axes = plt.subplots(1, 2, figsize=(6.8, 2.8), sharey=False)
for ax, deltas_d, perts, models, title in [
    (axes[0], aki_d, aki_perts, aki_models, "eICU AKI 24h (3 models)"),
    (axes[1], vaso_d, vaso_perts, vaso_models, "eICU Vasopressor 24h (5 models)"),
]:
    plot_perts = [p for p in perts if p != "P1"]
    x = np.arange(len(plot_perts))
    width = 0.8 / max(1, len(models))
    for i, m in enumerate(models):
        vals = [deltas_d[m].get(p, 0) for p in plot_perts]
        ax.bar(x + (i - (len(models) - 1) / 2) * width, vals, width,
               label=m, edgecolor="black", linewidth=0.3)
    ax.axhline(0, color="black", linewidth=0.6)
    ax.set_xticks(x)
    ax.set_xticklabels(plot_perts)
    ax.set_xlabel("Perturbation")
    if ax is axes[0]:
        ax.set_ylabel(r"$\Delta$ AUROC vs P1 (default)", fontsize=9)
    ax.set_title(title, fontsize=9, pad=3)
    ax.legend(frameon=False, fontsize=6, loc="best", ncol=2)

fig.suptitle("eICU mechanism replication: P4 (MICU only) is the dominant driver, P7 stays minor on absolute AUROC",
             fontsize=9, y=1.02)
fig.tight_layout()
save_fig(fig, "fig5_eicu_replication")
