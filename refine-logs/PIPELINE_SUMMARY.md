# Pipeline Summary

**Problem**: Public-EHR ML benchmarks rank models without measuring whether rankings survive small clinically reasonable cohort-definition perturbations before training.
**Final Method Thesis**: A reusable declarative Cohort Perturbation Library (CPL) plus the Pairwise Rank-Reversal Rate (PRRR) — with locked formula, ε tolerance, dual nulls, and LOPO robustness — turns cohort-definition sensitivity into a measurable benchmark object on public EHR.
**Final Verdict**: READY (9.1 / 10 after 4 review rounds).
**Date**: 2026-04-27

## Final Deliverables
- Proposal: `refine-logs/FINAL_PROPOSAL.md`
- Review summary: `refine-logs/REVIEW_SUMMARY.md`
- Refinement report: `refine-logs/REFINEMENT_REPORT.md`
- Experiment plan: `refine-logs/EXPERIMENT_PLAN.md`
- Experiment tracker: `refine-logs/EXPERIMENT_TRACKER.md`
- Score history: `refine-logs/score-history.md`

## Contribution Snapshot
- **Dominant contribution**: declarative Cohort Perturbation Library (CPL) + Pairwise Rank-Reversal Rate (PRRR) primary fragility statistic + Rank Stability Audit Protocol (RSAP) harness, instrumented on MIMIC-IV v2.2 across 24h AKI stage 2+ and 24h vasopressor onset, with 1 eICU-CRD AKI replication.
- **Optional supporting contribution**: a single empirical headline result (rank flips OR rank stability — both publishable).
- **Explicitly rejected complexity**: no new architectures, no new tasks, no new datasets, no new pretraining, no theoretical results, no FM/LLM/Diffusion/RL components, no Stress tier in main results, no calibration metrics as ranking-defining metrics, no extra tasks/models in main.

## Must-Prove Claims
- **C1 (PRIMARY, H1)**: Cohort-induced AUROC variance can exceed seed variance on public EHR tasks. Var_perturbation(Δ_m) / Var_seed(AUROC) > 1 with bootstrap 95% CI excluding 1 on ≥ 1 of 2 main tasks (MIMIC-IV).
- **C2 (SUPPORTING, H2)**: Observed PRRR exceeds 95th percentile of *both* size-matched (Null-A) and stratum-matched (Null-B) random nulls on ≥ 1 task.
- **C3 (SIMPLICITY, H3)**: Effect persists after cohort size-matching to common N (rules out sample-size artifact).
- **Anti-claim ruled out**: rank instability is driven by one dominant perturbation (LOPO_min still beats Null-A_95).

## First Runs to Launch
1. **R000 (M0 sanity)** — 1 GPU-h pipeline / metric / hash check on 5k MIMIC stays × AKI × default cohort.
2. **R001–R009 (M1 pilot)** — 2 GPU-h pilot grid (3 models × 3 perturbations × 3 seeds, 5k stays). Gate decision: ratio > 0.5 OR PRRR > 0.05 → proceed to M2; else increase pilot N to 20k.
3. **R010–R135 (M2 main MIMIC)** — 25 GPU-h full grid (2 tasks × 7 perturbations × 3 models × 3 seeds = 126 fits).

## Main Risks
- **PhysioNet credentialed access turnaround (1–2 weeks)**: blocks M0 onwards.
  - **Mitigation**: apply on Day 1 in parallel to method engineering; CPL and RSAP code can be written and unit-tested against synthetic schema first.
- **MEDS harmonization potentially injecting cross-site shift**: threatens B5 eICU replication interpretation.
  - **Mitigation**: appendix MEDS-roundtrip sanity check; per-site honest reporting.
- **LOPO_min ≤ Null-A_95 (one perturbation dominates)**: weakens C1 strength.
  - **Mitigation**: pre-registered honest reporting; paper still publishable as "single filter is load-bearing" finding.
- **H1 fails on both tasks AND H2 fails**: requires pivot.
  - **Mitigation**: stability-audit framing pre-registered as a publication path (rare positive evidence of benchmark robustness).

## Next Action
- Apply for **PhysioNet credentialed access** to MIMIC-IV v2.2 + eICU-CRD v2.0 (CITI training + DUA review, 1–2 week turnaround).
- Begin **CPL DSL + RSAP harness implementation** against MEDS schema (no data needed for code-only work).
- Once data lands: proceed to **`/run-experiment`** for M0 → M1 → M2.
- After M2 results: invoke **`/auto-review-loop`** for paper-readiness iteration.
