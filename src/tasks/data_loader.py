"""MIMIC-IV stays-level loader.

Reads icustays + icustay_detail + charlson + first_day_lab + first_day_vitalsign
and produces a single stays-level DataFrame with all columns needed for the P1–P7
cohort filters AND the feature matrix for LogReg/XGBoost.
"""
from __future__ import annotations
from pathlib import Path
import pandas as pd
import numpy as np


MIMIC_ROOT = Path("/root/medical_AI/raw_datasets/EHRs/MIMIC-IV/2.2")


def load_stays(mimic_root: Path | str = MIMIC_ROOT) -> pd.DataFrame:
    """Return a stays-level DataFrame with cohort filter columns and features.

    Columns added for cohort filters (P1–P7):
        stay_rank          P1: 1 = first ICU stay for the subject
        stay_los_hours     P2: ICU stay length-of-stay in hours
        age                P3: admission age (years)
        first_careunit     P4: 'Medical Intensive Care Unit (MICU)' etc.
        first24h_lab_count P5: number of non-null first-day-lab columns
        has_prior_ckd      P6: True/False from Charlson renal_disease
        encounter_rank     P7: 1 = first hospital admission for the subject

    Plus all first_day_lab + first_day_vitalsign + Charlson columns as features.
    """
    mimic_root = Path(mimic_root)

    icu = pd.read_csv(mimic_root / "icu/icustays.csv", low_memory=False)
    icustay_detail = pd.read_csv(
        mimic_root / "derived/icustay_detail.csv",
        low_memory=False,
        parse_dates=["icu_intime", "icu_outtime", "admittime", "dischtime"],
    )
    charlson = pd.read_csv(mimic_root / "derived/charlson.csv", low_memory=False)
    fd_lab = pd.read_csv(mimic_root / "derived/first_day_lab.csv", low_memory=False)
    fd_vital = pd.read_csv(mimic_root / "derived/first_day_vitalsign.csv", low_memory=False)

    # Stays-level base: take icustay_detail (already has age, first_icu_stay, los_icu).
    df = icustay_detail.copy()

    # Stay rank (P1): icustay_seq is per-subject ICU encounter rank.
    df["stay_rank"] = df["icustay_seq"]

    # LOS in hours (P2): los_icu is in days.
    df["stay_los_hours"] = df["los_icu"].astype(float) * 24.0

    # Age (P3): admission_age is a long-decimal float; round to int years.
    df["age"] = df["admission_age"].astype(float).round().astype(int)

    # First careunit (P4) from icustays.
    df = df.merge(icu[["stay_id", "first_careunit"]], on="stay_id", how="left")

    # Encounter rank (P7): hospstay_seq is per-subject hospital admission rank.
    df["encounter_rank"] = df["hospstay_seq"]

    # Charlson (P6: has_prior_ckd from renal_disease).
    df = df.merge(charlson, on=["subject_id", "hadm_id"], how="left")
    df["has_prior_ckd"] = df["renal_disease"].fillna(0).astype(int) == 1

    # First24h lab count for P5: compute BEFORE the merge, then merge.
    fd_lab_cols = [c for c in fd_lab.columns if c not in ("subject_id", "stay_id")]
    fd_lab["first24h_lab_count"] = fd_lab[fd_lab_cols].notna().sum(axis=1)

    # Resolve column collision between fd_lab and fd_vital (glucose_min/max are in both).
    # Vital signs are higher-frequency observations; prefer the vitalsign version for glucose.
    overlap = set(fd_lab.columns) & set(fd_vital.columns) - {"subject_id", "stay_id"}
    if overlap:
        fd_lab = fd_lab.drop(columns=list(overlap))

    df = df.merge(fd_lab, on=["subject_id", "stay_id"], how="left")
    df = df.merge(fd_vital, on=["subject_id", "stay_id"], how="left")

    # Drop rows missing critical filter columns.
    df = df.dropna(subset=["stay_id", "icu_intime", "los_icu", "admission_age"])
    df = df.reset_index(drop=True)

    return df


def feature_columns() -> list[str]:
    """Names of columns to use as model features (flat).

    Excludes any column used as a cohort filter primitive (stay_rank, stay_los_hours,
    age, first_careunit, etc.) — those are about cohort definition, not patient state.
    """
    fd_lab_cols = pd.read_csv(MIMIC_ROOT / "derived/first_day_lab.csv", nrows=1).columns.tolist()
    fd_vital_cols = pd.read_csv(MIMIC_ROOT / "derived/first_day_vitalsign.csv", nrows=1).columns.tolist()
    charlson_cols = pd.read_csv(MIMIC_ROOT / "derived/charlson.csv", nrows=1).columns.tolist()

    drop = {"subject_id", "stay_id", "hadm_id"}
    out = [c for c in fd_lab_cols if c not in drop]
    out += [c for c in fd_vital_cols if c not in drop]
    out += [c for c in charlson_cols if c not in drop and c not in out]
    out += ["age"]  # include age as a feature too (just not as filter primitive)
    return out


def featurize(df: pd.DataFrame, feature_cols: list[str] | None = None) -> tuple[np.ndarray, list[str]]:
    """Convert a stays DataFrame into a numeric feature matrix with median imputation."""
    if feature_cols is None:
        feature_cols = feature_columns()
    feature_cols = [c for c in feature_cols if c in df.columns]
    X = df[feature_cols].copy()
    # Median impute.
    medians = X.median(numeric_only=True)
    X = X.fillna(medians).fillna(0)
    return X.to_numpy(dtype=np.float32), feature_cols
