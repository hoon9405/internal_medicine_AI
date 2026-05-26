"""Unit tests for PRRR — the locked primary fragility statistic.

These tests verify the formula matches the paper definition (range, baselines, edge cases).
Failure of any of these means the implementation has drifted from FINAL_PROPOSAL.md.
"""
import numpy as np
import pytest

from rsap.prrr import prrr, ord_sign


class TestOrdSign:
    def test_above_epsilon(self):
        assert ord_sign(0.01, epsilon=1e-3) == 1
        assert ord_sign(-0.01, epsilon=1e-3) == -1

    def test_within_epsilon(self):
        assert ord_sign(0.0, epsilon=1e-3) == 0
        assert ord_sign(1e-4, epsilon=1e-3) == 0
        assert ord_sign(-5e-4, epsilon=1e-3) == 0

    def test_at_epsilon_boundary(self):
        # Strictly greater-than/less-than: at exactly epsilon, return 0.
        assert ord_sign(1e-3, epsilon=1e-3) == 0
        assert ord_sign(-1e-3, epsilon=1e-3) == 0


class TestPRRR:
    def test_perfect_stability(self):
        """If every model has the same rank across all perturbations, PRRR = 0."""
        scores = np.array([
            [0.90, 0.91, 0.89],   # model 0 always best
            [0.80, 0.81, 0.79],   # model 1 always second
            [0.70, 0.71, 0.69],   # model 2 always last
        ])
        assert prrr(scores) == 0.0

    def test_complete_reversal(self):
        """Two perturbations that completely reverse the rank order should give PRRR = 2/3 with 3 perturbations.

        With perturbations p0=[0.9,0.8,0.7] and p1=[0.7,0.8,0.9] and p2 same as p0,
        only the (p0, p1) and (p1, p2) pairs flip, the (p0, p2) pair does not.
        Pert pairs: (p0,p1), (p0,p2), (p1,p2) -> 3 pairs.
        Pair (p0,p1): all 3 model pairs flip (3/3).
        Pair (p0,p2): 0 model pairs flip (0/3).
        Pair (p1,p2): all 3 model pairs flip (3/3).
        PRRR = (3/3 + 0/3 + 3/3) / 3 = 6/9 = 2/3.
        """
        scores = np.array([
            [0.9, 0.7, 0.9],
            [0.8, 0.8, 0.8],
            [0.7, 0.9, 0.7],
        ])
        result = prrr(scores)
        assert abs(result - 2/3) < 1e-9, f"expected 2/3, got {result}"

    def test_two_perturbations_full_reversal(self):
        """With only 2 perturbations and full reversal, PRRR = 1."""
        scores = np.array([
            [0.9, 0.7],
            [0.8, 0.8],
            [0.7, 0.9],
        ])
        # Only 1 pert pair, all 3 model pairs flip -> PRRR = 1.0.
        assert prrr(scores) == 1.0

    def test_random_baseline(self):
        """Random rank orderings should give PRRR ~ 0.5 in expectation."""
        rng = np.random.default_rng(42)
        # Many models, many perturbations; randomize ranks per perturbation.
        M, P = 5, 20
        prrrs = []
        for trial in range(50):
            scores = rng.normal(size=(M, P))
            prrrs.append(prrr(scores, epsilon=1e-3))
        mean = np.mean(prrrs)
        # Permissive: 0.4 < mean < 0.6 over 50 trials.
        assert 0.4 < mean < 0.6, f"random baseline PRRR mean={mean}, expected ~0.5"

    def test_range_bounds(self):
        """PRRR is bounded in [0, 1]."""
        rng = np.random.default_rng(0)
        for _ in range(20):
            scores = rng.normal(size=(rng.integers(2, 8), rng.integers(2, 10)))
            r = prrr(scores)
            assert 0.0 <= r <= 1.0

    def test_epsilon_creates_ties(self):
        """A large epsilon should make tiny differences register as ties (ord=0)."""
        scores = np.array([
            [0.9000, 0.9001],
            [0.8000, 0.8001],
            [0.7000, 0.7001],
        ])
        # Without ties (eps=1e-9) all rankings are stable -> PRRR = 0.
        assert prrr(scores, epsilon=1e-9) == 0.0
        # With eps=1e-2, all pairwise differences become ties; ord=0 for all -> ord(p0)==ord(p1) -> PRRR = 0.
        assert prrr(scores, epsilon=1e-2) == 0.0

    def test_ties_increase_under_perturbation(self):
        """When some pairs go from ordered to tied across perturbations, PRRR increases.
        E.g., p0 has clear ranks, p1 has all ties -> ord differs -> contributes flips."""
        scores = np.array([
            [0.90, 0.5],
            [0.80, 0.5],
            [0.70, 0.5],
        ])
        # eps small: in p0 ord = +1 for all (i<j); in p1 ord = 0 for all -> all 3 model pairs differ.
        r = prrr(scores, epsilon=1e-3)
        # 1 pert pair (p0,p1), 3 model pairs all differ -> PRRR = 3/3 = 1.0.
        assert r == 1.0

    def test_invalid_shape_raises(self):
        with pytest.raises(ValueError):
            prrr(np.array([1.0, 2.0, 3.0]))  # 1D should raise
        with pytest.raises(ValueError):
            prrr(np.zeros((2, 2, 2)))  # 3D should raise

    def test_too_few_models_or_perts(self):
        # With M=1 or P=1 there are no pairs -> defined as 0.
        assert prrr(np.array([[0.9, 0.8, 0.7]])) == 0.0
        assert prrr(np.array([[0.9], [0.8], [0.7]])) == 0.0
