"""24h vasopressor onset label from MIMIC-IV `derived/norepinephrine_equivalent_dose.csv`.

Definition:
    Positive = at least one row in norepinephrine_equivalent_dose.csv with
               norepinephrine_equivalent_dose > 0 AND
               starttime within [icu_intime, icu_intime + 24h].
    Negative = no such row.

The derived norepinephrine_equivalent_dose.csv aggregates norepinephrine + epinephrine +
vasopressin + phenylephrine + dopamine into a single norepi-equivalent stream, so this
is the canonical 'any vasopressor onset' label.
"""
from __future__ import annotations
from pathlib import Path
import pandas as pd

from tasks.data_loader import MIMIC_ROOT


def vasopressor_24h_labels(stays: pd.DataFrame, mimic_root: Path | str = MIMIC_ROOT) -> pd.Series:
    """Return Series of 0/1 indexed by stay_id."""
    mimic_root = Path(mimic_root)
    vp = pd.read_csv(
        mimic_root / "derived/norepinephrine_equivalent_dose.csv",
        low_memory=False,
        parse_dates=["starttime", "endtime"],
    )

    intimes = stays[["stay_id", "icu_intime"]].copy()
    intimes["icu_intime"] = pd.to_datetime(intimes["icu_intime"])
    vp = vp.merge(intimes, on="stay_id", how="inner")
    vp["hours_from_intime"] = (vp["starttime"] - vp["icu_intime"]).dt.total_seconds() / 3600.0

    in_window = (vp["hours_from_intime"] >= 0) & (vp["hours_from_intime"] <= 24)
    nonzero = vp["norepinephrine_equivalent_dose"].fillna(0) > 0
    pos = vp[in_window & nonzero]["stay_id"].unique()

    y = pd.Series(0, index=stays["stay_id"].values, dtype=int, name="vasopressor_24h")
    y.loc[y.index.isin(pos)] = 1
    return y
