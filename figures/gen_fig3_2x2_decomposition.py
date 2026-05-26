"""Fig 3 — Train/Test 2x2 mechanism decomposition (P4, P7 × 2 tasks)."""
import sys
from pathlib import Path
import pandas as pd
import numpy as np
sys.path.insert(0, str(Path(__file__).parent))
from paper_plot_style import plt, save_fig, COLORS

df = pd.read_csv("results/train_test_2x2/auroc_long.csv")
agg = df.groupby(["task", "target_pert", "quadrant", "model"])["auroc"].mean().reset_index()

models = ["logreg", "xgb", "mlp"]
tasks = [("aki_24h", "AKI 24h"), ("vasopressor_24h", "Vasopressor 24h")]
perts = ["P4", "P7"]

fig, axes = plt.subplots(2, 2, figsize=(6.8, 4.8), sharey="row")
for row, (task_id, task_name) in enumerate(tasks):
    for col, pert in enumerate(perts):
        ax = axes[row, col]
        sub = agg[(agg.task == task_id) & (agg.target_pert == pert)]
        baselines = []
        d_eval = []
        d_train = []
        for m in models:
            mr = sub[sub.model == m]
            base = mr[mr.quadrant == "tr_default__te_default"]["auroc"].values
            te_only = mr[mr.quadrant == "tr_default__te_target"]["auroc"].values
            tr_only = mr[mr.quadrant == "tr_target__te_default"]["auroc"].values
            if len(base) and len(te_only) and len(tr_only):
                baselines.append(base[0])
                d_eval.append(te_only[0] - base[0])
                d_train.append(tr_only[0] - base[0])
            else:
                baselines.append(np.nan); d_eval.append(np.nan); d_train.append(np.nan)
        x = np.arange(len(models))
        w = 0.38
        ax.bar(x - w / 2, d_eval, w, color=COLORS["raw"], edgecolor="black",
               linewidth=0.4, label=r"$\Delta_{eval}$ (train default $\to$ test perturbed)")
        ax.bar(x + w / 2, d_train, w, color=COLORS["xgb"], edgecolor="black",
               linewidth=0.4, label=r"$\Delta_{train}$ (train perturbed $\to$ test default)")
        ax.axhline(0, color="black", linewidth=0.6)
        ax.set_xticks(x)
        ax.set_xticklabels(models, rotation=0)
        ax.set_title(f"{task_name} × {pert}", fontsize=9, pad=3)
        if col == 0:
            ax.set_ylabel(r"$\Delta$ AUROC vs baseline", fontsize=9)
        if row == 0 and col == 1:
            ax.legend(loc="lower left", frameon=False, fontsize=6.5,
                      bbox_to_anchor=(0.02, 0.02))
fig.suptitle("Mechanism decomposition: P4 has training-side dominance; P7 effects collapse to ~0 under patient-level split",
             fontsize=9, y=1.01)
fig.tight_layout()
save_fig(fig, "fig3_2x2_decomposition")
