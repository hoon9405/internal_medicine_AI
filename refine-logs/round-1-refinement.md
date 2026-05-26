# Round 1 Refinement

## Problem Anchor (verbatim from round 0)
- **Bottom-line problem**: Public-EHR ML benchmarks (MIMIC-IV / eICU-CRD families) report leaderboard rankings to defend architectural improvements, but no one has measured whether those rankings survive small, clinically reasonable perturbations to the cohort-definition step that comes before any model is trained.
- **Must-solve bottleneck**: There is no measurement instrument — taxonomy, perturbation library, evaluation protocol, rank-stability metric — for cohort-induced ranking instability.
- **Non-goals**: (a) building a new EHR foundation model, (b) improving any single model's AUROC, (c) inventing new architectures, (d) replacing existing benchmarks.
- **Constraints**: Public PhysioNet only (MIMIC-IV v2.2 + eICU-CRD v2.0). Single PhD student, 4-month timeline, ≤ 200 GPU-hours total, ≤ 2 GPU-hours per pilot, 8× RTX 3090 ceiling.
- **Success condition**: A frozen, reusable, public perturbation library + rank-stability evaluation protocol + an empirical primary finding (rank flips OR rank stability) publishable at MLHC/CHIL/ML4H/JAMIA-AI.

## Anchor Check
- Original bottleneck: cohort-definition sensitivity *before training*.
- Why the revised method still addresses it: the revisions all sharpen this exact question; nothing weakens the anchor.
- Reviewer suggestions rejected as drift: NONE. All three Important/Critical items pull *back toward* the anchor; we accept them in full.

## Simplicity Check
- Dominant contribution after revision: declarative **Cohort Perturbation Library (CPL)** + **Rank Stability Audit Protocol (RSAP)** with **one primary fragility statistic** (Pairwise Rank-Reversal Rate, PRRR), instrumented on MIMIC-IV (primary) + 1 eICU replication task.
- Components removed or merged:
  - 4 tasks → **2 main tasks** (24h AKI stage 2+, 24h vasopressor onset). 24h transfusion proxy and 48h ICU mortality moved to **appendix only**.
  - 4 model families → **3** (LogReg, XGBoost, GRU-D). The small TimeTransformer is dropped from main; *optional appendix demo*.
  - Stress tier → **appendix only** (kept in CPL spec but not in main results).
  - H4 (architecture-gain comparison) → **deleted from main claims**, mentioned descriptively.
  - 4 metrics (AUROC, AUPRC, ECE, Brier) → **AUROC is the single primary ranking metric**; AUPRC reported as descriptive secondary; calibration metrics (ECE, Brier) reported as descriptive only, not used to define rankings.
  - 12 perturbations → **6–8 Minimal Plausible perturbations** with frozen parameter ranges and provenance citations.
- Reviewer suggestions rejected as unnecessary complexity: NONE.
- Why the remaining mechanism is still the smallest adequate route: we retain the *minimum* needed to test the central claim — perturbations + ranks + variance comparison — and have removed everything that diluted it.

## Changes Made

### 1. Primary fragility statistic (Method Specificity, CRITICAL)
- Reviewer said: AUROC/AUPRC/ECE/Brier produce different orderings; Kendall τ over 4 models is too discrete.
- Action: Pre-register **AUROC** as the single primary ranking metric per task. Define **Pairwise Rank-Reversal Rate (PRRR)** as the primary fragility statistic: PRRR_t = 1/|P|² × Σ_{p,p'} 1{rank_t,p(m_i, m_j) ≠ rank_t,p'(m_i, m_j)} averaged over all model pairs. Kendall τ becomes a secondary descriptive metric. CFI is recomputed from PRRR (not from τ).
- Reasoning: PRRR is well-defined for any number of models, has a clear null distribution, and is invariant under monotone transforms of the underlying metric.
- Impact: the central object of the paper is now a *single scalar per task* with frozen definition, not a metric soup.

### 2. Scope cut to single-student-feasible (Feasibility, IMPORTANT)
- Reviewer said: 4 tasks × 4 models × 2 datasets × nulls × size-matching too large.
- Action: Main paper = **2 tasks × 3 models × 6–8 Minimal Plausible perturbations on MIMIC-IV**, with **1 task replicated on eICU-CRD**. Stress tier, extra tasks, extra models, and the TimeTransformer demo move to appendix. Compute drops from ~170 → **~70 GPU-hours**.
- Reasoning: every cut targets either the appendix (preserves the artifact) or non-load-bearing items (transfusion/mortality were redundant for the central instability claim).
- Impact: 16-week timeline becomes comfortable; pilot remains ≤ 2 GPU-h.

### 3. Validation focus (Validation Focus, IMPORTANT)
- Reviewer said: H1–H4 redundant; H4 drifts toward architecture critique.
- Action: Reduce to **3 pre-registered hypotheses**:
  - **H1 (PRIMARY)**: Var_perturbation / Var_seed > 1 on at least 1 of the 2 main tasks (MIMIC-IV). Statistical test: bootstrap CI with α = 0.05.
  - **H2**: PRRR > null-PRRR-95th-percentile (size-matched random perturbations) on at least 1 task.
  - **H3 (SIMPLICITY CHECK)**: Size-matching the cohorts does not eliminate the H1 effect (i.e., the gap > 0 after downsampling all cohorts to common N).
- Reasoning: H4 deleted (drift). H5 (eICU replication) merged into the natural cross-site replication structure of the paper, not a separate hypothesis.
- Impact: a single primary claim with a clean variance-decomposition headline figure.

### 4. Common preprocessing pipeline (Simplification)
- Reviewer said: don't let model-specific pipelines become a second contribution.
- Action: One MEDS-format preprocessing pipeline → one feature spec → all 3 models consume the same feature matrix (with model-appropriate handling of time-series structure for GRU-D). LogReg/XGBoost see hand-crafted summary stats; GRU-D sees the time-series tensor. No model-specific feature engineering.
- Reasoning: keeps the audit honest (the only thing varying across models is the model itself).

### 5. Locked perturbation set (Method Specificity)
- Action: Freeze **7 Minimal Plausible perturbations** before any full run, each with citation and exact parameter:
  - P1: first-stay-only vs all-stays
  - P2: min-LOS 12h vs 24h
  - P3: age threshold ≥18 vs ≥16
  - P4: AKI baseline window 7-day vs 48-hour (AKI task)
  - P5: vasopressor definition norepi-equivalent ≥ 0.05 µg/kg/min vs any norepi (vasopressor task)
  - P6: include vs exclude pre-existing CKD (AKI task)
  - P7: include vs exclude readmissions
- Reasoning: each perturbation has a published source where the alternative was used; reviewer cannot dismiss any single one as arbitrary.

## Revised Proposal

# Research Proposal: Cohort Perturbation Audits for Public EHR Benchmarks (Round 1 — revised)

## Problem Anchor
*(verbatim from round 0 — see top of this file)*

## Technical Gap
Public-EHR ML papers fix one cohort definition, train architectures, compare AUROC. They do not measure rank-stability under small, clinically defensible cohort variations. Tadigotla 2026 verbally identifies this gap; no instrument exists. TableShift (NeurIPS 2023) addresses distribution shift, not cohort definition. EHRSHOT (2023) fixes a single cohort. The smallest adequate intervention is a measurement layer (perturbation DSL + rank-stability statistic), not a new model.

## Method Thesis
**A reusable declarative perturbation library (CPL) plus a single primary fragility statistic (PRRR) turns "cohort-definition sensitivity" from a folkloric concern into a measurable benchmark object on public EHR.**

- Smallest adequate intervention: an evaluation-layer artifact, no new training.
- FM-era timely: provides the missing rigor for FM-era leaderboard claims.

## Contribution Focus
- **Dominant**: Cohort Perturbation Library (CPL) + Pairwise Rank-Reversal Rate (PRRR) as a single primary fragility statistic, instrumented on MIMIC-IV across 2 internal-medicine tasks (24h AKI stage 2+, 24h vasopressor onset) with 1 eICU replication task.
- **Optional supporting**: a single empirical headline result on those tasks — PRRR > null OR PRRR ≤ null.
- **Non-contributions**: no architectures, no tasks (we use existing definitions), no pretraining, no datasets, no theory.

## Proposed Method

### Complexity Budget
- **Frozen / reused**: MIMIC-IV v2.2, eICU-CRD v2.0, MEDS conversion tooling, scikit-learn LogReg, XGBoost, public GRU-D reference implementation. KDIGO AKI definition (public). Vasopressor onset definition (norepi-equivalent threshold from `2502.17978` and others).
- **New trainable components**: ZERO.
- **New non-trainable components**: (1) **CPL** declarative DSL (TOML/YAML); (2) **RSAP** harness; (3) **PRRR** statistic + null distribution + bootstrap CI implementation.
- **Tempting additions intentionally not used**: no new architectures, no FM pretraining, no LLM agent, no causal framework, no synthetic data, no calibration as a primary metric, no Stress tier in main, no extra tasks in main.

### System Overview

```
MIMIC-IV v2.2 (primary) + eICU-CRD v2.0 (1 replication task)
    │ MEDS-format harmonization (one pipeline)
    ▼
CPL: 7 frozen Minimal Plausible perturbations × 2 tasks
    │ each cohort SHA-256-addressed for reproducibility
    ▼
3 frozen public model families × 3 seeds
    LogReg / XGBoost / GRU-D — all share one feature spec
    ▼
RSAP harness:
    AUROC (primary) + AUPRC (secondary, descriptive)
    Calibration metrics (ECE, Brier) — descriptive only, NOT ranking-defining
    Per-(task,perturbation) leaderboard L_{t,p}
    Pairwise Rank-Reversal Rate (PRRR) — PRIMARY fragility statistic
    Variance decomposition: Var_seed vs Var_perturbation
    Null PRRR via size-matched random perturbations (1000 samples)
    ▼
Audit report + public CPL spec + RSAP code + frozen results
```

### Core Mechanism — CPL + PRRR

**CPL** (declarative DSL):
```toml
[task.aki_24h]
label = "first KDIGO AKI stage 2+ within 24h of stay-T+0"
horizon_h = 24
positive_def = "creatinine ≥ 2× baseline OR urine output < 0.5 mL/kg/h × 12h"

[perturbation.minimal_plausible.first_stay_only]
id = "P1"
provenance = "MIMIC code repository default; Wornow et al. 2023 EHRSHOT also uses first-stay"
filter = "stay_rank == 1"
applied_to = ["aki_24h", "vasopressor_24h"]

[perturbation.minimal_plausible.min_los_24h]
id = "P2"
provenance = "Common alternative to 12h; Razavian et al. 2025 uses 24h"
filter = "stay_los_hours >= 24"
applied_to = ["aki_24h", "vasopressor_24h"]

# (P3-P7 similarly specified)
```

Each perturbation produces a deterministic cohort whose row-IDs are content-hashed. The cohort hash is the unit of reproducibility.

**PRRR** (primary fragility statistic):
For task t with M models {m₁..m_M} and P perturbations, let r_{t,p}(m_i) be model i's rank under perturbation p. Define
$$
\text{PRRR}_t = \frac{1}{|\mathcal{P}|^2} \sum_{p \neq p'} \frac{2}{M(M-1)} \sum_{i<j} \mathbb{1}\{\text{sign}(r_{t,p}(m_i) - r_{t,p}(m_j)) \neq \text{sign}(r_{t,p'}(m_i) - r_{t,p'}(m_j))\}
$$
i.e., the fraction of (perturbation-pair, model-pair) pairs that flip rank. PRRR ∈ [0, 0.5] (0 = perfect stability, 0.5 = chance under random ranks).

**Null distribution**: 1000 random permutations of cohort row-IDs that preserve cohort size; gives an empirical null PRRR distribution. We report PRRR observed and PRRR null-95th-percentile per task.

### Optional Supporting Component
None. The headline result emerges from the same harness.

### Modern Primitive Usage
**NONE — intentionally**. Confirmed by reviewer: an FM-era audit paper should not use FMs as part of its measurement layer.

### Integration into Base Generator / Downstream Pipeline
Stand-alone artifact. Other papers integrate by importing CPL+RSAP, declaring a cohort spec, and reporting PRRR alongside AUROC. Single CLI: `cpl audit --task aki_24h --model my_model.pkl --tier minimal`.

### Training Plan
No training of new models. Frozen public model families fit (not pretrained) on each cohort × task × seed combo. Per-fit budget: ≤ 8 min on RTX 3090 for LogReg/XGBoost; ≤ 25 min for GRU-D. Total: 2 tasks × 7 perturbations × 3 models × 3 seeds = 126 fits at avg ~12 min ≈ 25 GPU-h primary; eICU replication 1 task × 7 perturbations × 3 models × 3 seeds = 63 fits ≈ 13 GPU-h; null distribution + size-matching ablation ≈ 25 GPU-h. **Total ≈ 65 GPU-h** (well within budget).

### Failure Modes and Diagnostics
| Failure mode | Detection | Mitigation |
|--------------|-----------|------------|
| H1 fails on both tasks | bootstrap CI for variance ratio | publish as stability audit (still publishable) |
| MIMIC and eICU disagree | per-site reporting | report both; cross-site disagreement is itself a finding |
| MEDS harmonization injects shift | sanity check vs raw MIMIC | documented in appendix |
| Reviewer dismisses perturbations as "arbitrary" | per-perturbation provenance citation | every Minimal Plausible perturbation cites a published cohort definition that already differs |
| PRRR low only because M=3 too small | null distribution accounts for M | reported with null comparison |

### Novelty and Elegance Argument
- **Closest work**: Tadigotla 2026 (verbal critique, no instrument), EHRSHOT 2023 (single cohort), MIMIC-Sepsis 2025 (single curated cohort), TableShift 2023 (predefined distribution shift, not clinical cohort).
- **Concrete differentiation**: declarative perturbation DSL with provenance, PRRR as a frozen-definition primary statistic, variance decomposition isolating cohort vs seed, content-addressed cohort IDs for reproducibility.
- **Why focused**: central object is the *measurement instrument*; everything else demonstrates measurements with that instrument.

## Claim-Driven Validation Sketch

### Claim 1 (DOMINANT) — H1: Cohort variance can exceed seed variance.
- **Minimal experiment** (≤ 2 GPU-h pilot): 5k MIMIC stays × 1 task (AKI) × 3 perturbations × 3 models × 3 seeds. Compute Var_seed and Var_perturbation in AUROC. Pilot decision: if Var_perturbation/Var_seed > 0.5 on the 5k subset, the full run will likely show > 1.
- **Full**: 2 tasks × 7 perturbations × 3 models × 3 seeds on full MIMIC-IV. Bootstrap CI on the variance ratio.
- **Metric**: Var_perturbation / Var_seed ratio with 95% bootstrap CI.
- **Expected evidence**: bar chart showing the ratio per task with CIs.

### Claim 2 — H2: PRRR exceeds size-matched null on ≥ 1 task.
- **Minimal experiment**: PRRR vs 1000-sample size-matched null.
- **Metric**: PRRR observed vs 95th-percentile of null distribution.
- **Expected evidence**: PRRR-vs-null comparison plot per task.

### Claim 3 (SIMPLICITY CHECK) — H3: Effect persists after size-matching.
- **Minimal experiment**: downsample all cohorts to common N = min(|cohort_p|), recompute PRRR.
- **Metric**: PRRR_size-matched vs PRRR_raw.
- **Expected evidence**: similar PRRR before/after size-matching ⇒ instability is not a sample-size artifact.

## Experiment Handoff Inputs
- **Must-prove claims**: H1 (variance ratio), H2 (PRRR vs null), H3 (size-matched).
- **Must-run ablations**: variance decomposition with size-matching, eICU cross-site replication on AKI task.
- **Critical datasets / metrics**: MIMIC-IV v2.2 + eICU-CRD v2.0. Primary metric AUROC. Primary statistic PRRR.
- **Highest-risk assumptions**: (a) Minimal Plausible perturbations are clinically defensible — mitigated by provenance citations. (b) eICU comparable after MEDS harmonization — reported per-site separately.

## Compute & Timeline Estimate
- **GPU-hours**: ~65 GPU-h total (well within 200 GPU-h budget).
- **Data / annotation cost**: zero.
- **Timeline (16 weeks, 1 student)**:
  - W1–2: PhysioNet credential + MIMIC-IV download + MEDS conversion.
  - W3: CPL DSL + 7 frozen perturbations + 2 task definitions + 3 model wrappers.
  - W4: RSAP harness + PRRR + null + bootstrap CI implementation.
  - W5: Pilot (5k stays × AKI × 3 perturbations × 3 models × 3 seeds, ≤ 2 GPU-h).
  - W6–9: Full main runs on MIMIC-IV (2 tasks × 7 perturbations × 3 models × 3 seeds).
  - W10–11: eICU AKI replication.
  - W12: Size-matching + null-distribution ablations.
  - W13–14: Appendix demos (Stress tier, transfusion, mortality, TimeTransformer).
  - W15–16: Paper writeup + open-source release.
