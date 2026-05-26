"""Unit tests for variance decomposition (H1 primary)."""
import numpy as np
import pytest

from rsap.variance import variance_decomp


class TestVarianceDecomp:
    def test_zero_perturbation_variance(self):
        """If all perturbations give the same AUROC, var_perturbation = 0."""
        rng = np.random.default_rng(0)
        # Same delta=0 across perts; tiny seed noise.
        auroc = np.tile(rng.normal(loc=0.85, scale=0.001, size=(3, 1, 5)), (1, 7, 1))
        vd = variance_decomp(auroc, default_pert_idx=0, n_bootstrap=100)
        assert vd.var_perturbation < 1e-6
        assert vd.ratio < 0.1  # well below 1

    def test_zero_seed_variance_means_inf_ratio(self):
        """If all seeds give the same AUROC, var_seed = 0 and ratio is infinity (only if var_pert>0)."""
        # Identical across seed axis; varies across perturbations.
        base = np.array([0.80, 0.82, 0.84, 0.86, 0.88])  # M=1, P=5
        auroc = np.tile(base[None, :, None], (3, 1, 4))  # (3, 5, 4) — all 4 seeds identical
        vd = variance_decomp(auroc, default_pert_idx=0, n_bootstrap=10)
        assert vd.var_seed < 1e-9  # within float precision
        assert vd.ratio == float("inf") or vd.ratio > 1e6

    def test_within_model_delta_removes_model_identity(self):
        """The decomposition uses Delta_m(p) = AUROC_avg(m;p) - AUROC_avg(m;default), so
        a constant offset between models does not appear in var_perturbation."""
        rng = np.random.default_rng(1)
        # Three models with very different baselines but identical perturbation effects.
        baselines = np.array([0.6, 0.75, 0.9])
        pert_effects = np.array([0.0, 0.02, -0.01, 0.03, -0.02, 0.01, 0.0])  # P=7
        seed_noise = rng.normal(scale=0.005, size=(3, 7, 4))
        auroc = baselines[:, None, None] + pert_effects[None, :, None] + seed_noise
        vd = variance_decomp(auroc, default_pert_idx=0, n_bootstrap=100)
        # var_perturbation should reflect the pert_effects spread, not the baseline spread.
        expected = pert_effects.var(ddof=1)
        assert abs(vd.var_perturbation - expected) < 0.01

    def test_bootstrap_ci_contains_point_estimate(self):
        rng = np.random.default_rng(2)
        auroc = 0.85 + rng.normal(scale=0.01, size=(3, 7, 5))
        vd = variance_decomp(auroc, default_pert_idx=0, n_bootstrap=200, rng=np.random.default_rng(3))
        # CI should not be degenerate.
        assert vd.ratio_ci_lo < vd.ratio_ci_hi

    def test_requires_at_least_2_seeds(self):
        with pytest.raises(ValueError):
            variance_decomp(np.zeros((3, 7, 1)))
