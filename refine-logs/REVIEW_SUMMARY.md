# Review Summary

**Problem**: Cohort Perturbation Audits for EHR Benchmarks — turn cohort-definition sensitivity into a measurable benchmark object on public EHR.
**Initial Approach**: declarative perturbation library + rank-stability evaluation protocol on MIMIC-IV + eICU-CRD.
**Date**: 2026-04-27
**Rounds**: 4 / 5
**Final Score**: 9.1 / 10
**Final Verdict**: READY

## Problem Anchor (preserved verbatim across all rounds)
- Bottom-line problem: Public-EHR ML benchmarks rank models without measuring whether rankings survive small clinically reasonable cohort-definition perturbations before training.
- Must-solve bottleneck: no measurement instrument exists.
- Non-goals: no new architectures, no AUROC chasing, no new datasets.
- Constraints: PhysioNet only, single PhD student, 4 months, ≤ 200 GPU-h, 8× RTX 3090, ≤ 2 GPU-h pilot.
- Success: public CPL+RSAP artifact + empirical primary finding (rank flips OR rank stability).

## Round-by-Round Resolution Log

| Round | Main reviewer concerns | What this round simplified / modernized | Solved? | Remaining risk |
|-------|------------------------|------------------------------------------|---------|----------------|
| 1 | Method specificity (metric soup, Kendall τ over 4 models too discrete); feasibility (4×4×2×nulls too big for 4 months); validation focus (H1–H4 redundant, H4 drift). | Locked AUROC as single primary metric; introduced PRRR as primary fragility statistic; cut to 2 tasks × 3 models × 7 perturbations + 1 eICU replication; deleted H4; appendix-only Stress tier and TimeTransformer. | Yes (mostly) | PRRR formula bug, model-identity confound in H1, anchor drift on P4/P5. |
| 2 | PRRR formula range/denominator bug; H1 variance decomposition unit (model identity dominates raw AUROC); seed integration unclear; P4/P5 task-spec drift. | Locked PRRR formula (range [0,1], baseline 0.5); H1 redefined on within-model AUROC deltas Δ_m(p); seed-averaged AUROC ranking; swapped P4 → ICU-type, P5 → first-24h data-density to restore anchor. | Yes | Statistical hardening (null preservation, tie tolerance, perturbation-set robustness). |
| 3 | Null too weak; tie tolerance unspecified; one perturbation could drive H1/H2. | Added Null-B (stratum-matched) alongside Null-A; pre-registered ε = 1e-3 with sensitivity sweep at {1e-4, 1e-3, 1e-2}; added LOPO robustness summary. | Yes | None conceptual; only execution discipline. |
| 4 | None | Verdict: READY. | — | Executional risk only. |

## Overall Evolution
- **Method became more concrete**: from "rank stability metric set" → single locked-formula PRRR with ε, dual nulls, LOPO summary.
- **Dominant contribution focused**: from CPL+RSAP+CFI+empirical headline → CPL + PRRR + RSAP, with empirical headline as single supporting result.
- **Unnecessary complexity removed**: 4→2 main tasks, 4→3 model families, 12→7 perturbations, calibration metrics moved to appendix, Stress tier appendix-only, H4 deleted.
- **Modernization**: confirmed across 4 rounds that NO foundation-model component belongs in this paper; trying to inject one would be drift.
- **Drift**: detected once (P4/P5 task-spec) and corrected at Round 2 by swapping to true cohort filters (ICU-type, data-density) without expanding the paper's scope.

## Final Status
- Anchor status: **preserved**.
- Focus status: **tight** (single primary statistic, single primary hypothesis, single dominant contribution).
- Modernity status: **appropriately conservative** (no FM components by design).
- Strongest parts of final method:
  1. PRRR with locked formula, ε tolerance, and dual nulls is a reusable scientific instrument.
  2. P1–P7 perturbation set has named provenance citations for each — defensible against "arbitrary" objection.
  3. LOPO robustness summary directly answers cherry-picking concerns without extra fits.
  4. ~70 GPU-h fits comfortably in single-PhD-student / 4-month / 8× RTX 3090 envelope.
- Remaining weaknesses:
  - Executional discipline: implementation must exactly match frozen spec; perturbation provenance citations must hold up.
  - Cross-site (eICU) generalization tested on only 1 task — appendix-extendable to vasopressor onset if eICU has the data.
