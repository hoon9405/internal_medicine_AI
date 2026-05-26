"""24h AKI stage 2+ onset label from MIMIC-IV `derived/kdigo_stages.csv`.

Definition (KDIGO):
    Positive = at least one kdigo_stages row with aki_stage >= 2 AND
               charttime within [icu_intime, icu_intime + 24h].
    Negative = no such row.
"""
from __future__ import annotations
from pathlib import Path
import pandas as pd

from tasks.data_loader import MIMIC_ROOT


def aki_24h_labels(stays: pd.DataFrame, mimic_root: Path | str = MIMIC_ROOT) -> pd.Series:
    """Return Series of 0/1 indexed by stay_id."""
    mimic_root = Path(mimic_root)
    kdigo = pd.read_csv(
        mimic_root / "derived/kdigo_stages.csv",
        low_memory=False,
        parse_dates=["charttime"],
    )

    # Join to stay_id with icu_intime.
    intimes = stays[["stay_id", "icu_intime"]].copy()
    intimes["icu_intime"] = pd.to_datetime(intimes["icu_intime"])
    kdigo = kdigo.merge(intimes, on="stay_id", how="inner")
    kdigo["hours_from_intime"] = (kdigo["charttime"] - kdigo["icu_intime"]).dt.total_seconds() / 3600.0

    # Filter to first 24h of stay AND aki_stage >= 2.
    in_window = (kdigo["hours_from_intime"] >= 0) & (kdigo["hours_from_intime"] <= 24)
    is_aki = kdigo["aki_stage"].fillna(0).astype(int) >= 2
    pos = kdigo[in_window & is_aki]["stay_id"].unique()

    y = pd.Series(0, index=stays["stay_id"].values, dtype=int, name="aki_24h")
    y.loc[y.index.isin(pos)] = 1
    return y
