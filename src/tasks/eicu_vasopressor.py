"""eICU vasopressor onset 24h labeler.

Positive = any vasopressor infusion (norepi/epi/vaso/phenyl/dopa) starts in [0, 1440]
minutes from unit admit, with measurable rate > 0.
"""
from __future__ import annotations
from pathlib import Path
import re
import pandas as pd

from tasks.eicu_loader import EICU_ROOT


VASOPRESSOR_PATTERN = re.compile(
    r"\b(norepinephrine|epinephrine|vasopressin|phenylephrine|dopamine|levophed|neo[\s\-]?synephrine)\b",
    re.IGNORECASE,
)


def vasopressor_24h_labels_eicu(stays: pd.DataFrame, eicu_root: Path = EICU_ROOT) -> pd.Series:
    cols = ["patientunitstayid", "infusionoffset", "drugname", "drugrate"]
    inf = pd.read_csv(eicu_root / "infusionDrug.csv", low_memory=False, usecols=cols)
    inf = inf.dropna(subset=["drugname"])

    # Match vasopressor drug names.
    is_vp = inf["drugname"].apply(lambda s: bool(VASOPRESSOR_PATTERN.search(str(s))))
    inf = inf[is_vp]
    # Within first 24h of unit admit.
    inf = inf[(inf["infusionoffset"] >= 0) & (inf["infusionoffset"] <= 1440)]
    # Drop zero / non-numeric rates.
    inf["drugrate_num"] = pd.to_numeric(inf["drugrate"], errors="coerce")
    inf = inf[inf["drugrate_num"].fillna(0) > 0]

    pos = inf["patientunitstayid"].unique()
    y = pd.Series(0, index=stays["stay_id"].values, dtype=int, name="vasopressor_24h_eicu")
    y.loc[y.index.isin(pos)] = 1
    return y
