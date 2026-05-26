"""Cohort Perturbation Library (CPL) — declarative cohort filter DSL with provenance.

Public API:
    PerturbationSpec    — frozen dataclass of one perturbation (id, filter, provenance, applied_to)
    CohortLibrary       — loads a TOML/YAML spec file into PerturbationSpec list
    apply_perturbation  — applies one PerturbationSpec to a stays DataFrame
    cohort_hash         — content-addressed SHA-256 of cohort row IDs
"""

from cpl.spec import PerturbationSpec, CohortLibrary
from cpl.apply import apply_perturbation, cohort_hash

__all__ = ["PerturbationSpec", "CohortLibrary", "apply_perturbation", "cohort_hash"]
