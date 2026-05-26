"""Fig 1 panel (a) — audit instrument flowchart (matplotlib box-and-arrow diagram).

Self-contained, no external figure-spec dependency. Renders 4 stages:
  PhysioNet data → CPL declarative spec → patient-grouped split → 5 models × 15 samples → RSAP analyses
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from paper_plot_style import plt, save_fig, COLORS
import matplotlib.patches as mpatches

fig, ax = plt.subplots(figsize=(4.6, 3.6))
ax.set_xlim(0, 10)
ax.set_ylim(0, 10)
ax.axis("off")

box_style = dict(boxstyle="round,pad=0.4", linewidth=0.8, edgecolor="black")
text_kw = dict(ha="center", va="center", fontsize=8)

# Stage 1: data sources.
ax.add_patch(mpatches.FancyBboxPatch((0.3, 8.0), 9.4, 1.5, facecolor="#e3f2fd", **box_style))
ax.text(5.0, 8.75, "PhysioNet credentialed data\nMIMIC-IV v2.2 (73k stays / 51k patients)  +  eICU-CRD v2.0 (200k / 139k)",
        **text_kw)

# Arrow down
ax.annotate("", xy=(5.0, 7.5), xytext=(5.0, 8.0),
            arrowprops=dict(arrowstyle="->", lw=0.9))

# Stage 2: CPL.
ax.add_patch(mpatches.FancyBboxPatch((0.3, 5.8), 9.4, 1.7, facecolor="#fff8e1", **box_style))
ax.text(5.0, 6.65, "Cohort Perturbation Library (CPL) — declarative TOML\n7 frozen Minimal Plausible perturbations P1–P7  +  provenance citations  +  SHA-256 cohort hashing",
        **text_kw)

ax.annotate("", xy=(5.0, 5.3), xytext=(5.0, 5.8),
            arrowprops=dict(arrowstyle="->", lw=0.9))

# Stage 3: split + models.
ax.add_patch(mpatches.FancyBboxPatch((0.3, 3.6), 9.4, 1.7, facecolor="#f3e5f5", **box_style))
ax.text(5.0, 4.45, "Patient-grouped GroupShuffleSplit (test 0.2)  +  explicit leakage assertion\n5 frozen public model families × 5 seeds × 3 eval folds = 15 effective bootstrap samples",
        **text_kw)

ax.annotate("", xy=(5.0, 3.1), xytext=(5.0, 3.6),
            arrowprops=dict(arrowstyle="->", lw=0.9))

# Stage 4: RSAP analyses (4 sub-boxes).
sub_y = 1.0
sub_h = 2.0
for i, (label, color) in enumerate([
    ("PRRR (decomposed:\nstrict + tie-emergence)", "#ffe0b2"),
    ("Var ratio decomposition\n(within-model deltas)", "#c8e6c9"),
    ("Faithful Null-A\n(persisted predictions)", "#ffcdd2"),
    ("LOPO + 2x2 + repeated\nsize-matching", "#d1c4e9"),
]):
    x0 = 0.3 + i * 2.45
    ax.add_patch(mpatches.FancyBboxPatch((x0, sub_y), 2.25, sub_h, facecolor=color, **box_style))
    ax.text(x0 + 1.125, sub_y + sub_h / 2, label, ha="center", va="center", fontsize=7)

fig.tight_layout(pad=0.2)
save_fig(fig, "fig1a_audit_flow")
