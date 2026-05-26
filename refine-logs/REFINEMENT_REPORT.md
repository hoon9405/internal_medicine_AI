# Refinement Report

**Problem**: Cohort Perturbation Audits for EHR Benchmarks — turn cohort-definition sensitivity into a measurable benchmark object on public EHR (MIMIC-IV + eICU-CRD), with rank stability as the endpoint.
**Initial Approach**: declarative perturbation library + rank-stability evaluation protocol on public PhysioNet data.
**Date**: 2026-04-27
**Rounds**: 4 / 5
**Final Score**: 9.1 / 10
**Final Verdict**: READY

## Problem Anchor (verbatim across all rounds)
- Bottom-line problem: Public-EHR ML benchmarks rank models without measuring whether rankings survive small clinically reasonable cohort-definition perturbations before training.
- Must-solve bottleneck: no measurement instrument exists.
- Non-goals: no new architectures, no AUROC chasing, no new datasets.
- Constraints: PhysioNet only, single PhD student, 4 months, ≤ 200 GPU-h, 8× RTX 3090, ≤ 2 GPU-h pilot.
- Success: public CPL+RSAP artifact + empirical primary finding (rank flips OR rank stability).

## Output Files
- Final clean proposal: `refine-logs/FINAL_PROPOSAL.md`
- Review summary: `refine-logs/REVIEW_SUMMARY.md`
- Per-round logs: `refine-logs/round-{0..4}-{review,refinement,initial-proposal}.md`
- Score history: `refine-logs/score-history.md`
- Reviewer thread (Codex MCP): `019dceea-1c66-7e90-8fd9-a026169452b4`

## Score Evolution

| Round | PF | MS | CQ | FL | F | VF | VR | Overall | Verdict |
|-------|----|----|----|----|----|----|----|---------|---------|
| 1     | 9  | 6  | 7  | 8  | 6 | 6  | 7  | 7.1     | REVISE  |
| 2     | 8  | 6  | 8  | 9  | 8 | 8  | 8  | 7.7     | REVISE  |
| 3     | 9  | 8  | 9  | 9  | 9 | 8  | 8  | 8.7     | REVISE  |
| 4     | 10 | 9  | 9  | 9  | 9 | 9  | 9  | **9.1** | **READY** |

## Round-by-Round Review Record

| Round | Main reviewer concerns | What was changed | Result |
|-------|------------------------|------------------|--------|
| 1 | metric soup, Kendall τ too discrete; 4×4×2 too large; H1–H4 redundant | locked AUROC as primary; PRRR introduced; scope cut to 2×3×7+1; H4 deleted | partial — formula bug + drift exposed |
| 2 | PRRR formula bug; H1 model-identity confound; P4/P5 task-spec drift | PRRR formula locked [0,1] with random baseline 0.5; H1 redefined on Δ_m; P4/P5 swapped to ICU-type + data-density | partial — statistical hardening missing |
| 3 | weak null; tie tolerance; one-perturbation domination | added Null-B stratum-matched; ε=1e-3 with sensitivity sweep; LOPO summary | resolved |
| 4 | none | — | **READY** |

## Final Proposal Snapshot

- **Method thesis**: A reusable declarative CPL plus PRRR (locked formula, ε tolerance, dual nulls, LOPO robustness) turns cohort-definition sensitivity into a measurable benchmark object on public EHR.
- **Dominant contribution**: CPL + PRRR + RSAP harness, instrumented on MIMIC-IV across 24h AKI stage 2+ and 24h vasopressor onset, with eICU AKI replication.
- **Empirical headline**: PRRR > both nulls (rank flips) OR PRRR ≤ nulls (rank stability) — both publishable.
- **Compute**: ~70 GPU-h. Timeline: 16 weeks. Single PhD student.
- **Modernity**: zero FM components by design (confirmed across 4 rounds).

## Method Evolution Highlights

1. **Most important focusing move**: locking PRRR (single primary statistic) with frozen formula, ε, dual nulls, and LOPO robustness — replaced an open metric set + several adjacent claims with one scientific instrument.
2. **Most important mechanism upgrade**: H1 redefinition on within-model AUROC deltas Δ_m(p) — removed the model-identity confound that would have made the variance decomposition meaningless.
3. **Most important justification for staying simple**: GPT-5.4 reviewer confirmed across 4 rounds that no FM/LLM/Diffusion/RL component is appropriate; the audit must remain at the layer the FM literature has not addressed.

## Pushback / Drift Log

| Round | Reviewer said | Author response | Outcome |
|-------|---------------|-----------------|---------|
| 2 | "Move P4/P5 out of cohort set, OR relabel paper as broader 'dataset-construction audit'." | We chose the *narrower* anchor-pure framing (replace P4/P5 with true cohort filters), explicitly rejecting the relabel. | Anchor preserved, accepted by reviewer in Round 3. |

## Remaining Weaknesses

- **Executional risk only** (per Round 4 reviewer): perturbation provenance citations must hold up under scrutiny; implementation must exactly match the frozen spec.
- Cross-site replication is on AKI only; vasopressor onset on eICU is feasible but appendix-only in current scope.

## Raw Reviewer Responses

Stored verbatim in:
- `refine-logs/round-1-review.md`, `refine-logs/round-2-review.md`, `refine-logs/round-3-review.md`, `refine-logs/round-4-review.md`
- All Codex MCP responses use threadId `019dceea-1c66-7e90-8fd9-a026169452b4`.

## Next Steps

- READY → proceed to **`/experiment-plan`** (next phase of `/research-refine-pipeline`).
- After experiment-plan: **`/run-experiment`** (gated on PhysioNet credentialed access).
- After initial results: **`/auto-review-loop`** for paper-readiness iteration.
