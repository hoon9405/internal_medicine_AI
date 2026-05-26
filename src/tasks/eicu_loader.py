"""eICU-CRD v2.0 loader for the lean P4 + P7 replication.

Produces a stays-level DataFrame with:
- subject_id (= uniquepid)
- stay_id (= patientunitstayid)
- stay_rank (= unitvisitnumber)
- encounter_rank (= per-uniquepid running count of patienthealthsystemstayid)
- first_careunit (= unittype)
- stay_los_hours (= unitdischargeoffset / 60)
- age (parsed; '> 89' → 90)

Plus a simple feature matrix from selected lab values + first-day vitals
(mean, min, max, count of measurements in first 24h per variable).

AKI 24h labels derived from creatinine in lab.csv.
"""
from __future__ import annotations
from pathlib import Path
import pandas as pd
import numpy as np


EICU_ROOT = Path("/root/medical_AI/raw_datasets/EHRs/eicu")

# Common labs we'll featurize from lab.csv (matched roughly to MIMIC first_day_lab columns).
COMMON_LABS = [
    "creatinine", "BUN", "sodium", "potassium", "chloride", "bicarbonate",
    "glucose", "calcium", "anion gap", "WBC x 1000", "Hgb", "platelets x 1000",
    "ALT (SGPT)", "AST (SGOT)", "alkaline phos.", "total bilirubin",
    "albumin", "PT - INR", "PTT", "lactate",
]


def parse_age(a) -> int:
    if pd.isna(a):
        return -1
    s = str(a).strip()
    if s == "> 89":
        return 90
    try:
        return int(float(s))
    except (ValueError, TypeError):
        return -1


def load_eicu_stays() -> pd.DataFrame:
    p = pd.read_csv(EICU_ROOT / "patient.csv", low_memory=False)
    # Map to MIMIC-compatible column names.
    p = p.rename(columns={
        "patientunitstayid": "stay_id",
        "uniquepid": "subject_id",
        "unitvisitnumber": "stay_rank",
        "unittype": "first_careunit",
    })
    p["age"] = p["age"].apply(parse_age)
    p["stay_los_hours"] = p["unitdischargeoffset"].astype(float) / 60.0
    # encounter rank: per-subject ordering by hospitaladmitoffset (negative = earlier admission).
    p = p.sort_values(["subject_id", "hospitaladmitoffset"]).reset_index(drop=True)
    p["encounter_rank"] = p.groupby("subject_id").cumcount() + 1
    # Drop unhelpful rows.
    p = p[p["age"] >= 0].reset_index(drop=True)
    return p[
        [
            "stay_id", "subject_id", "stay_rank", "encounter_rank",
            "first_careunit", "stay_los_hours", "age", "gender", "ethnicity",
        ]
    ]


def aki_24h_labels_eicu(stays: pd.DataFrame, eicu_root: Path = EICU_ROOT) -> pd.Series:
    """KDIGO stage 2+ AKI within 24h, derived from creatinine alone.

    Definition: max creatinine in first 24h (offset 0–1440 min) ≥ 2 × baseline.
    Baseline: lowest creatinine before unit admit (offset < 0); fall back to lowest in first 24h
    if no prior measurement available.
    """
    lab = pd.read_csv(eicu_root / "lab.csv", low_memory=False, usecols=["patientunitstayid", "labresultoffset", "labname", "labresult"])
    creat = lab[lab["labname"] == "creatinine"].copy()
    creat = creat.dropna(subset=["labresult"])
    creat["labresult"] = creat["labresult"].astype(float)

    # First 24h max.
    in_24h = creat[(creat["labresultoffset"] >= 0) & (creat["labresultoffset"] <= 1440)]
    max_24h = in_24h.groupby("patientunitstayid")["labresult"].max()

    # Baseline: lowest creat with offset < 0.
    pre = creat[creat["labresultoffset"] < 0]
    baseline_pre = pre.groupby("patientunitstayid")["labresult"].min()

    # Fallback baseline: lowest in first 24h.
    baseline_first24h = in_24h.groupby("patientunitstayid")["labresult"].min()

    # Combine: prefer pre-admit baseline, else first-24h baseline.
    baseline = baseline_pre.combine_first(baseline_first24h)

    # AKI stage 2+: max >= 2 * baseline (KDIGO conservative; full KDIGO also has urine criteria not used here).
    df = pd.DataFrame({"max_24h": max_24h, "baseline": baseline}).dropna()
    df["aki_stage_2plus"] = (df["max_24h"] >= 2 * df["baseline"]).astype(int)

    # Build label Series indexed by stay_id, default 0 if no creat measurement.
    y = pd.Series(0, index=stays["stay_id"].values, dtype=int, name="aki_24h_eicu")
    pos = df[df["aki_stage_2plus"] == 1].index.tolist()
    y.loc[y.index.isin(pos)] = 1
    return y


def featurize_eicu(stays: pd.DataFrame, eicu_root: Path = EICU_ROOT) -> tuple[np.ndarray, list[str]]:
    """Build a flat feature matrix using first-24h labs (mean per labname per stay).

    For each lab in COMMON_LABS, compute (mean, min, max, count) of measurements in
    [0, 1440] min from unit admit. Missing → filled with global median.
    """
    lab = pd.read_csv(eicu_root / "lab.csv", low_memory=False, usecols=["patientunitstayid", "labresultoffset", "labname", "labresult"])
    lab = lab.dropna(subset=["labresult"])
    lab["labresult"] = lab["labresult"].astype(float)
    lab = lab[(lab["labresultoffset"] >= 0) & (lab["labresultoffset"] <= 1440)]
    lab = lab[lab["labname"].isin(COMMON_LABS)]

    pivots = []
    feature_cols = []
    for ln in COMMON_LABS:
        sub = lab[lab["labname"] == ln]
        if len(sub) == 0:
            continue
        agg = sub.groupby("patientunitstayid")["labresult"].agg(["mean", "min", "max", "count"])
        agg.columns = [f"{ln}_{c}" for c in agg.columns]
        feature_cols.extend(agg.columns)
        pivots.append(agg)
    if not pivots:
        return np.zeros((len(stays), 0), dtype=np.float32), []

    X_df = pd.concat(pivots, axis=1)
    # Add age + LOS.
    X_df = X_df.reindex(stays["stay_id"].values)
    X_df["age"] = stays["age"].values
    X_df["stay_los_hours"] = stays["stay_los_hours"].values
    feature_cols += ["age", "stay_los_hours"]

    medians = X_df.median(numeric_only=True)
    X_df = X_df.fillna(medians).fillna(0)
    return X_df.to_numpy(dtype=np.float32), feature_cols
