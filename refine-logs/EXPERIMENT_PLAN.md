# Experiment Plan

**Problem**: Public-EHR ML benchmarks rank models without measuring whether rankings survive small clinically reasonable cohort-definition perturbations before training.
**Method Thesis**: A reusable declarative Cohort Perturbation Library (CPL) plus the Pairwise Rank-Reversal Rate (PRRR) — with locked formula, ε tolerance, dual nulls, and LOPO robustness — turns cohort-definition sensitivity into a measurable benchmark object on public EHR.
**Date**: 2026-04-27

## Claim Map

| Claim | Why It Matters | Minimum Convincing Evidence | Linked Blocks |
|-------|-----------------|-----------------------------|---------------|
| **C1 (PRIMARY, H1)**: Cohort-induced AUROC variance can exceed seed variance on public EHR tasks. | If true: many published architecture comparisons are partially confounded with cohort choice. If false: public EHR benchmarks are unusually stable — also publishable as audit. | Var_perturbation(Δ_m) / Var_seed(AUROC) > 1 with bootstrap 95% CI excluding 1 on ≥ 1 of 2 main tasks (MIMIC-IV). | B1 |
| **C2 (SUPPORTING, H2)**: Observed PRRR exceeds 95th-percentile of *both* size-matched (Null-A) and stratum-matched (Null-B) random nulls on ≥ 1 task. | Demonstrates rank instability is implausible under cohort-size-matched random selection AND under "structurally cohort-like" random selection. Defends against "you cherry-picked" objection. | PRRR_obs > max(Null-A_95, Null-B_95) on ≥ 1 task; reported per task. | B2 |
| **C3 (SIMPLICITY, H3)**: Effect persists after cohort size-matching. | Rules out "rank instability is just sample-size variance" — the obvious null explanation. | Var_perturbation / Var_seed ratio after downsampling all cohorts to common N is similar to the un-matched ratio. | B3 |
| **Anti-claim ruled out**: rank instability is driven by one dominant perturbation (cherry-pick risk). | If the H1/H2 finding hinges on a single P_i, the audit is fragile. | LOPO_min PRRR still > Null-A_95 across all 7 leave-one-out subsets. | B5 |

## Paper Storyline

- **Main paper must prove**: C1 (variance ratio with bootstrap CI) and C2 (PRRR vs dual nulls), with C3 (size-matched) as the necessary simplicity check.
- **Appendix can support**: ε sensitivity sweep at {1e-4, 1e-3, 1e-2}, eICU cross-site replication on AKI, Stress-tier perturbations, transfusion / mortality demos, TimeTransformer demo.
- **Experiments intentionally cut**: 4-task × 4-model × Stress-tier full grid (Round-1 reviewer cut); calibration-as-ranking metric; FM-era components (would invite circular criticism for an FM-era audit paper); causal/counterfactual analysis (orthogonal); synthetic data augmentation (orthogonal).

## Experiment Blocks

### Block B1 — Main Anchor: Variance Decomposition on Within-Model Deltas (PRIMARY)
- **Claim tested**: C1 (H1) — cohort variance > seed variance.
- **Why this block exists**: directly answers the central scientific question with the cleanest possible decomposition (within-model deltas remove model-identity confound).
- **Dataset / split / task**: MIMIC-IV v2.2; default subject-level 70/15/15 split (validation used only for hyperparameter selection — no peek); 24h AKI stage 2+ AND 24h vasopressor onset.
- **Compared systems**: 3 frozen public model families on common feature spec — LogReg (sklearn), XGBoost (`xgboost` ≥ 2.0), GRU-D (public reference impl). Each fit with 3 seeds × 7 perturbations × 2 tasks. **No new architectures.**
- **Metrics**: primary AUROC; descriptive AUPRC, ECE, Brier in appendix tables only. Decomposition unit: Δ_m(p) = AUROC_avg(m; p) − AUROC_avg(m; default).
- **Setup details**:
  - Common MEDS-format feature spec (one pipeline, no model-specific feature engineering).
  - 3 seeds: 0, 1, 2 (pre-registered).
  - Hyperparameters fixed per model family before any perturbation runs (selected once on default cohort, validation split).
  - Bootstrap: 1000 resamples over (seed, eval-fold) for variance ratio CI.
- **Success criterion**: Var_perturbation / Var_seed > 1 with bootstrap 95% CI excluding 1 on ≥ 1 of 2 tasks. Both tasks reported separately; positive H1 needs only one.
- **Failure interpretation**: ratio CI overlaps 1 on both tasks → publish as **stability audit** (rare positive evidence that public EHR benchmarks are robust to plausible cohort variation). Still publishable as MLHC/CHIL/ML4H audit paper.
- **Table / figure target**: **headline figure** — bar chart of variance-ratio with 95% CI per task. Main Table 1: Var_perturbation, Var_seed, ratio per (task, model).
- **Priority**: **MUST-RUN.**

### Block B2 — Novelty Isolation: PRRR vs Dual Nulls
- **Claim tested**: C2 (H2) — observed PRRR > Null-A_95 AND Null-B_95.
- **Why this block exists**: PRRR is the paper's primary instrument. We must show it produces a signal that cannot be explained by cohort-size variation or stratum-matched random subsetting.
- **Dataset / split / task**: same as B1.
- **Compared systems**: PRRR computed on the 7 Minimal Plausible perturbations vs:
  - **Null-A (size-matched)**: 1000 random row-ID subsets of |cohort_default|.
  - **Null-B (stratum-matched)**: 1000 random subsets stratified to preserve outcome prevalence + ICU-type proportion of default cohort.
- **Metrics**: PRRR observed; PRRR Null-A 95th percentile; PRRR Null-B 95th percentile.
- **Setup details**:
  - Both nulls use the **already-cached predictions** from B1 (no extra training).
  - PRRR ε = 1e-3 pre-registered. Sensitivity sweep at {1e-4, 1e-3, 1e-2} reported in appendix.
  - Tie-handling: ord = 0 when |ΔAUROC_avg| < ε.
- **Success criterion**: PRRR_obs > max(Null-A_95, Null-B_95) on ≥ 1 of 2 tasks. (H2 sharpened from R3 review — must beat *both* nulls.)
- **Failure interpretation**: if PRRR_obs ≤ Null-B_95 but > Null-A_95, the instability may be size- but not structure-driven; report honestly. If neither null is exceeded, joins B1 in the stability-audit framing.
- **Table / figure target**: PRRR-vs-null comparison plot per task (overlaid Null-A and Null-B curves with PRRR_obs marker). Main Table 2.
- **Priority**: **MUST-RUN.**

### Block B3 — Simplicity Check: Size-Matched Cohorts
- **Claim tested**: C3 (H3) — H1 effect persists after size-matching.
- **Why this block exists**: rules out the most obvious "boring" explanation that rank instability is a sample-size artifact. A reviewer who isn't convinced by B1+B2 will ask this question first.
- **Dataset / split / task**: same as B1, but each cohort downsampled to common N = min over the 7 perturbed cohort sizes.
- **Compared systems**: same 3 model families, refit on size-matched cohorts.
- **Metrics**: Var_perturbation / Var_seed on size-matched cohorts; PRRR on size-matched cohorts.
- **Setup details**:
  - Random seed for downsampling fixed (seed 42); also report ratio/PRRR for 3 different downsampling seeds in appendix.
  - Same 3 training seeds, 2 tasks, 7 perturbations, 3 models.
- **Success criterion**: variance ratio CI excludes 1 on the same task(s) where B1 succeeded.
- **Failure interpretation**: if size-matching collapses the variance ratio to ≈ 1, the H1 finding is sample-size driven — paper pivots to a *quantification* paper ("here's how much of the rank instability is attributable to cohort size vs cohort composition"), still publishable.
- **Table / figure target**: side-by-side bar chart B1 (raw) vs B3 (size-matched). Main Table 3.
- **Priority**: **MUST-RUN.**

### Block B4 — Frontier Necessity Check: SKIPPED
- **Reasoning**: the proposal *intentionally* uses no LLM / VLM / Diffusion / RL primitive. The audit paper is at the cohort-definition layer, before any model. Adding an FM component would invite circular criticism (using an FM to audit FM evaluations). This non-frontier choice was confirmed across all 4 review rounds.
- **What we say in the paper**: explicit one-paragraph "why we deliberately use no FM components" justification, citing reviewer concurrence.

### Block B5 — Robustness Battery: LOPO + ε Sensitivity + eICU Replication
- **Claim tested**: anti-cherry-pick claim + cross-site generalization.
- **Why this block exists**: every R3 reviewer concern was a robustness concern. This block packages all of them.
- **Dataset / split / task**: MIMIC-IV (LOPO + ε); eICU-CRD v2.0 24h AKI (cross-site).
- **Compared systems**: same 3 model families.
- **Metrics**:
  - **LOPO**: PRRR_LOPO range (min/median/max over 7 leave-one-out subsets), H1-ratio LOPO range. Robustness criterion: PRRR_LOPO_min > Null-A_95.
  - **ε sensitivity**: PRRR at ε ∈ {1e-4, 1e-3, 1e-2}.
  - **eICU**: 1 task (24h AKI) × 7 perturbations × 3 models × 3 seeds. Compute Var_perturbation / Var_seed and PRRR.
- **Setup details**:
  - LOPO and ε sweep use cached predictions from B1 (zero extra training).
  - eICU runs are independent fits (~13 GPU-h).
  - eICU MEDS conversion uses the same harmonization pipeline as MIMIC; sanity-check appendix shows MEDS roundtrip preserves predictions on MIMIC.
- **Success criterion**:
  - LOPO: PRRR_LOPO_min > Null-A_95 → no single perturbation drives the result.
  - ε: PRRR ranking conclusion stable across {1e-4, 1e-3, 1e-2}.
  - eICU: variance ratio sign matches MIMIC AKI (positive cross-site replication) OR sign disagrees (still publishable — "fragility is site-dependent" is itself a finding).
- **Failure interpretation**: LOPO_min ≤ Null-A_95 → caveat that one perturbation is load-bearing (still publishable, just weaker claim). eICU disagreement → reported per-site honestly.
- **Table / figure target**: LOPO range plot, ε sensitivity table, eICU vs MIMIC comparison table. Main Table 4 (eICU).
- **Priority**: **MUST-RUN** for LOPO + ε (zero cost). **MUST-RUN** for eICU AKI replication.

## Run Order and Milestones

| Milestone | Goal | Runs | Decision Gate | Cost (GPU-h) | Risk |
|-----------|------|------|---------------|--------------|------|
| **M0 Sanity** | Data pipeline + metric correctness + tiny overfit | R000 (5k MIMIC stays × AKI × default cohort × 3 models × 1 seed) | All 3 models AUROC > 0.6 on 5k subset; deterministic; cohort hashes reproducible | ~1 | Pipeline bugs |
| **M1 Pilot** | Pipeline at full perturbation scope on small N (gate for M2) | R001–R009 (5k MIMIC stays × AKI × 3 perturbations × 3 models × 3 seeds = 27 fits) | Var_perturbation/Var_seed > 0.5 on subset → forecast full will exceed 1; PRRR > 0.05 on 3 perts → instrument is producing signal | ~2 | Effect size too small to detect on 5k |
| **M2 Main MIMIC** | Full grid for B1+B2 | R010–R135 (2 tasks × 7 perturbations × 3 models × 3 seeds = 126 fits) | Pre-register stop: complete all 126 fits regardless of intermediate results | ~25 | One model family OOM/divergence — mitigate by fixed hyperparams |
| **M3 Decisions** | B3 size-matching, B5 LOPO + ε sweep | R136–R261 (126 size-matched fits) + cached evaluations | All decision criteria computed and reported with bootstrap CIs | ~25 | Size-matching fails → pivot to quantification framing (still publishable) |
| **M4 Cross-site** | B5 eICU AKI replication | R262–R324 (1 task × 7 perturbations × 3 models × 3 seeds = 63 fits) | All 63 fits complete; per-site reporting honest | ~13 | eICU MEDS schema mismatch — pre-validate schema in W2 |
| **M5 Polish** | Appendix demos | R325+ (Stress tier, transfusion, mortality, TimeTransformer) | Optional — paper not blocked | ~10 | None — appendix only |

**Total**: ~76 GPU-h must-run + ~10 GPU-h appendix = **~86 GPU-h** (within 200 GPU-h budget; some headroom for re-runs).

## Compute and Data Budget
- **Total estimated GPU-hours**: ~86 (must-run) / 200 (budget).
- **Data preparation needs**: PhysioNet credentialed access for MIMIC-IV v2.2 + eICU-CRD v2.0; CITI training (1-2 weeks); MEDS-format conversion.
- **Human evaluation needs**: NONE.
- **Biggest bottleneck**: **PhysioNet credentialing turnaround** (1-2 weeks). Until that completes, M0/M1 cannot start. *Schedule W1–W2 specifically for credentialing + data download + MEDS conversion.*

## Risks and Mitigations

| Risk | Likelihood | Impact | Mitigation |
|------|-----------|--------|------------|
| PhysioNet credential delays past W2 | LOW-MED | Pushes timeline | Apply on Day 1; have CITI training ready; M0 work on synthetic schema in parallel |
| MEDS harmonization injects shift that confounds cross-site | LOW | Threatens B5 | MEDS roundtrip sanity check in appendix |
| Reviewer dismisses Minimal Plausible perturbations as arbitrary | LOW (mitigated by provenance) | Threatens B1/B2 acceptance | Each P_i cites a published source where the alternative is used |
| LOPO_min < Null-A_95 (one perturbation dominates) | MED | Weakens C1 strength | Honest reporting + paper still publishable as "one filter drives instability" |
| H1 fails on both tasks AND H2 fails | MED | Pivot needed | Stability-audit framing — still MLHC/CHIL/ML4H publishable; pre-registered alternative |
| GRU-D divergence on small cohorts | LOW | One model family unusable | Use early-stopping + min-LOS pre-filter; LightGBM as drop-in if needed |
| eICU AKI label distribution differs from MIMIC | MED | Cross-site sign disagreement | Report per-site honestly; per-Round-3 reviewer this is *itself* a finding |

## Final Checklist
- [x] Main paper tables are covered (Tables 1–4 mapped to B1, B2, B3, B5-eICU).
- [x] Novelty isolated (B2 — PRRR vs dual nulls).
- [x] Simplicity defended (B3 — size-matched).
- [x] Frontier contribution explicitly not claimed (B4 SKIPPED with paper justification).
- [x] Nice-to-have separated from must-run (M5 polish vs M0–M4 must-run).
- [x] Pre-registered hypotheses, ε, seeds, perturbation IDs frozen before any full run.
- [x] All cohort hashes content-addressed (SHA-256) for reproducibility.
- [x] Both positive (rank flips) and negative (rank stable) outcomes have publication paths.
