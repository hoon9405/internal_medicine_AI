"""Unit tests for LOPO summary."""
import numpy as np
import pytest

from rsap.lopo import lopo_summary


def test_lopo_returns_proper_range():
    rng = np.random.default_rng(0)
    auroc = 0.85 + rng.normal(scale=0.02, size=(3, 7, 4))
    s = lopo_summary(auroc, default_pert_idx=0, epsilon=1e-3)
    assert s.n_perturbations == 7
    assert s.prrr_min <= s.prrr_median <= s.prrr_max
    assert s.ratio_min <= s.ratio_median <= s.ratio_max


def test_lopo_requires_at_least_3_perturbations():
    with pytest.raises(ValueError):
        lopo_summary(np.zeros((3, 2, 4)))


def test_one_strong_perturbation_drives_prrr():
    """If P0..P5 are stable and P6 flips ranks, removing P6 should drop PRRR_min."""
    M, S = 3, 4
    # 6 stable perturbations: same ordering 0 > 1 > 2.
    stable = np.tile(np.array([[0.90], [0.85], [0.80]]), (1, 6))  # (3, 6)
    # 1 disruptive perturbation: reverses ordering 2 > 1 > 0.
    disrupt = np.array([[0.70], [0.75], [0.80]])                   # (3, 1)
    auroc_avg = np.concatenate([stable, disrupt], axis=1)         # (3, 7)
    # Replicate across seed axis with tiny noise.
    rng = np.random.default_rng(0)
    auroc = auroc_avg[:, :, None] + rng.normal(scale=1e-4, size=(M, 7, S))

    s = lopo_summary(auroc, default_pert_idx=0, epsilon=1e-3)
    # PRRR over all 7 should be > 0 (some flips); LOPO_min when removing P6 should be ~ 0.
    assert s.prrr_min < 0.05, f"PRRR_min after removing the disrupting pert should drop near 0; got {s.prrr_min}"
    assert s.prrr_max > 0.1, f"PRRR_max (which keeps P6) should be larger; got {s.prrr_max}"
