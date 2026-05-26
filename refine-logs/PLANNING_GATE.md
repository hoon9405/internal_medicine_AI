# Planning Gate Check

Before running `/experiment-plan`, confirm:

- **Final method thesis**: A reusable declarative Cohort Perturbation Library (CPL) plus the Pairwise Rank-Reversal Rate (PRRR) — with locked formula, ε = 1e-3 tie tolerance, dual nulls (Null-A size-matched + Null-B stratum-matched), and leave-one-perturbation-out robustness — turns cohort-definition sensitivity into a measurable benchmark object on public EHR.
- **Dominant contribution**: CPL + PRRR + RSAP harness, instrumented on MIMIC-IV v2.2 across 24h AKI stage 2+ and 24h vasopressor onset, with 1 eICU-CRD AKI replication.
- **Complexity intentionally rejected**: no new architectures, no new tasks, no new datasets, no new pretraining, no theoretical results, no FM/LLM/Diffusion/RL components, no Stress tier in main, no calibration metrics as ranking-defining metrics, no extra tasks/models in main.
- **Reviewer concerns still matter for validation**:
  1. Perturbation provenance citations must hold up under scrutiny (P1–P7 each cite a published cohort definition where the alternative is used).
  2. Implementation must exactly match frozen spec (PRRR formula, ε, dual nulls, seed-averaged ranking).
  3. eICU replication is on AKI only; vasopressor onset on eICU is appendix-only in current scope.
- **Frontier primitive**: ABSENT (intentionally, confirmed across 4 review rounds — using one would be circular criticism for an FM-era audit paper).

Gate cleared. Proceed to `/experiment-plan`.
