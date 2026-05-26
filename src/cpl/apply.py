import hashlib
import pandas as pd

from cpl.spec import PerturbationSpec


def apply_perturbation(stays: pd.DataFrame, pert: PerturbationSpec) -> pd.DataFrame:
    """Apply one PerturbationSpec to a stays-level DataFrame.

    `stays` is expected to be a wide table with at least a `stay_id` column and any
    columns referenced by `pert.filter`. Filters use pandas.query semantics for safety
    (no arbitrary code execution).
    """
    if "stay_id" not in stays.columns:
        raise ValueError("stays DataFrame must have a 'stay_id' column")
    out = stays.query(pert.filter)
    return out.reset_index(drop=True)


def cohort_hash(stay_ids: pd.Series | list) -> str:
    """Deterministic SHA-256 over the sorted stay_id list — content-addresses a cohort."""
    if isinstance(stay_ids, pd.Series):
        stay_ids = stay_ids.tolist()
    canonical = ",".join(str(s) for s in sorted(stay_ids))
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()
