"""Unit tests for CPL spec loading + apply + cohort_hash."""
import pandas as pd
import pytest

from cpl import CohortLibrary, apply_perturbation, cohort_hash


def test_load_perturbation_spec(tmp_path):
    spec_path = tmp_path / "p.toml"
    spec_path.write_text("""
[task.aki_24h]
label = "AKI 24h"
horizon_h = 24

[perturbation.minimal_plausible.first_stay]
id = "P1"
description = "first stay"
provenance = "MIMIC default"
filter = "stay_rank == 1"

[perturbation.minimal_plausible.min_los]
id = "P2"
description = "min LOS 24h"
provenance = "Razavian 2025"
filter = "stay_los_hours >= 24"
applied_to = ["aki_24h"]
""")
    lib = CohortLibrary.from_toml(spec_path)
    assert len(lib.perturbations) == 2
    assert lib.by_id("P1").description == "first stay"
    assert lib.by_id("P2").applied_to == ("aki_24h",)
    # When applied_to is omitted, default = all tasks in spec.
    assert lib.by_id("P1").applied_to == ("aki_24h",)


def test_duplicate_ids_raise(tmp_path):
    spec_path = tmp_path / "p.toml"
    spec_path.write_text("""
[task.aki_24h]
label = "AKI"

[perturbation.minimal_plausible.a]
id = "P1"
description = "a"
provenance = "x"
filter = "x == 1"

[perturbation.stress.b]
id = "P1"
description = "b"
provenance = "x"
filter = "y == 1"
""")
    with pytest.raises(ValueError, match="Duplicate"):
        CohortLibrary.from_toml(spec_path)


def test_apply_filters_rows():
    stays = pd.DataFrame({
        "stay_id": [1, 2, 3, 4, 5],
        "stay_rank": [1, 1, 2, 1, 3],
        "age": [25, 17, 60, 19, 45],
    })
    lib = CohortLibrary()
    from cpl.spec import PerturbationSpec
    p = PerturbationSpec(id="P1", description="first stay", provenance="x", filter="stay_rank == 1", applied_to=())
    out = apply_perturbation(stays, p)
    assert list(out.stay_id) == [1, 2, 4]


def test_cohort_hash_deterministic_and_order_invariant():
    h1 = cohort_hash([3, 1, 2])
    h2 = cohort_hash([1, 2, 3])
    h3 = cohort_hash(pd.Series([2, 3, 1]))
    assert h1 == h2 == h3
    # Different cohort -> different hash.
    h4 = cohort_hash([1, 2, 4])
    assert h1 != h4


def test_for_task_filters_by_applied_to(tmp_path):
    spec_path = tmp_path / "p.toml"
    spec_path.write_text("""
[task.aki_24h]
label = "AKI"
[task.vasopressor_24h]
label = "vasopressor"

[perturbation.minimal_plausible.both]
id = "P1"
description = "both"
provenance = "x"
filter = "x == 1"

[perturbation.minimal_plausible.aki_only]
id = "P2"
description = "aki only"
provenance = "x"
filter = "x == 1"
applied_to = ["aki_24h"]
""")
    lib = CohortLibrary.from_toml(spec_path)
    aki_perts = lib.for_task("aki_24h")
    vaso_perts = lib.for_task("vasopressor_24h")
    assert {p.id for p in aki_perts} == {"P1", "P2"}
    assert {p.id for p in vaso_perts} == {"P1"}
