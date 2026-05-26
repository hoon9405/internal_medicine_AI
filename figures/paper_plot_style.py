"""Shared matplotlib style for all paper figures (JAMIA target)."""
import matplotlib
import matplotlib.pyplot as plt

DPI = 300
FONT_SIZE = 9
FORMAT = "pdf"
FIG_DIR = "figures"

matplotlib.rcParams.update({
    "font.size": FONT_SIZE,
    "font.family": "serif",
    "font.serif": ["Times New Roman", "Times", "DejaVu Serif"],
    "axes.labelsize": FONT_SIZE,
    "axes.titlesize": FONT_SIZE + 1,
    "xtick.labelsize": FONT_SIZE - 1,
    "ytick.labelsize": FONT_SIZE - 1,
    "legend.fontsize": FONT_SIZE - 1,
    "figure.dpi": DPI,
    "savefig.dpi": DPI,
    "savefig.bbox": "tight",
    "savefig.pad_inches": 0.05,
    "axes.grid": False,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "text.usetex": False,
    "mathtext.fontset": "stix",
    "pdf.fonttype": 42,
    "ps.fonttype": 42,
})

# Color palette — colorblind-aware, distinct for 5 models.
COLORS = {
    "logreg": "#1f77b4",
    "xgb": "#d62728",
    "lgb": "#ff7f0e",
    "xgb_shallow": "#9467bd",
    "mlp": "#2ca02c",
    "aki": "#1f77b4",
    "vaso": "#d62728",
    "raw": "#1f77b4",
    "size_matched": "#ff7f0e",
    "neutral_gray": "#666666",
    "ci_band": "#cccccc",
}


def save_fig(fig, name, fmt: str = FORMAT) -> None:
    fig.savefig(f"{FIG_DIR}/{name}.{fmt}")
    print(f"  saved: {FIG_DIR}/{name}.{fmt}")
