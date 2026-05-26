# Research Proposal: Cohort Perturbation Audits for Public EHR Benchmarks

**Status**: READY (9.1/10 after 4 review rounds with GPT-5.4 xhigh via Codex MCP)
**Date**: 2026-04-27
**Target venue**: MLHC / CHIL / ML4H (single-PhD-student, 4-month timeline)

## Problem Anchor
- **Bottom-line problem**: Public-EHR ML benchmarks (MIMIC-IV / eICU-CRD families) report leaderboard rankings to defend architectural improvements, but no one has measured whether those rankings survive small, clinically reasonable perturbations to the **cohort-definition step before training**.
- **Must-solve bottleneck**: There is no measurement instrument — taxonomy, perturbation library, evaluation protocol, primary fragility statistic — for cohort-induced ranking instability. Tadigotla 2026 verbally itemizes this gap; nobody has formalized it as a benchmark object.
- **Non-goals**: (a) a new EHR foundation model, (b) improving any single model's AUROC, (c) inventing new architectures, (d) replacing existing benchmarks.
- **Constraints**: Public PhysioNet only (MIMIC-IV v2.2 + eICU-CRD v2.0). Single PhD student, 4-month timeline, ≤ 200 GPU-hours total, ≤ 2 GPU-hours per pilot, 8× RTX 3090 ceiling.
- **Success condition**: A frozen, reusable, public **Cohort Perturbation Library (CPL)** + **Rank Stability Audit Protocol (RSAP)** with a single primary fragility statistic (**Pairwise Rank-Reversal Rate, PRRR**), accompanied by an empirical primary finding (rank flips OR rank stability) publishable at MLHC/CHIL/ML4H/JAMIA-AI.

## Technical Gap

Public-EHR ML papers fix one cohort definition (e.g., first ICU stay only, ≥ 24h LOS, age ≥ 18) and compare AUROC across architectures. They do *not* report whether *small, clinically defensible variations* of that cohort definition would have produced a different leaderboard. Tadigotla 2026 (`paper:tadigotla2026_translational_gaps_graph`) explicitly lists "cohort-construction transparency" and "sensitivity analysis" as missing axes of EHR-FM evaluation; no instrument exists.

Naive fixes are insufficient: more architectures don't reveal cohort sensitivity; ad-hoc one-off sensitivity checks are anecdotal; "external validation" on eICU is *one* perturbation, not a measurement of the rank-stability surface; TableShift (NeurIPS 2023) addresses distribution shift, not cohort definition.

The smallest adequate intervention is a **measurement layer over existing public data**: a declarative perturbation DSL + a frozen rank-stability statistic + a reproducible harness — no new model, no new task, no new dataset.

## Method Thesis

**A reusable declarative Cohort Perturbation Library (CPL) plus the Pairwise Rank-Reversal Rate (PRRR), with locked formula, two nulls, and leave-one-perturbation-out robustness, turns "cohort-definition sensitivity" from a folkloric concern into a measurable benchmark object on public EHR.**

- Smallest adequate intervention: an evaluation-layer artifact, no new training.
- FM-era timely: provides the missing rigor for FM-era leaderboard claims; we explicitly use no FM components, since the audit must remain at the layer the FM literature has not addressed.

## Contribution Focus

- **Dominant contribution**: CPL + PRRR + RSAP, instrumented on MIMIC-IV v2.2 across 2 internal-medicine tasks (24h AKI stage 2+, 24h vasopressor onset) with 1 eICU-CRD AKI replication.
- **Optional supporting**: a single empirical headline result on those tasks — PRRR > null OR PRRR ≤ null. Both outcomes are publishable.
- **Explicit non-contributions**: no new architectures, no new tasks, no new pretraining, no new datasets, no theoretical results.

## Proposed Method

### Complexity Budget
- **Frozen / reused**: MIMIC-IV v2.2 raw tables, eICU-CRD v2.0 raw tables, MEDS-format conversion (existing public tooling), scikit-learn LogReg, XGBoost / LightGBM, public GRU-D reference implementation. KDIGO AKI definition (public). Vasopressor onset definition (norepi-equivalent, public).
- **New trainable components**: ZERO.
- **New non-trainable components**:
  1. **CPL** declarative DSL (TOML/YAML) for cohort filters with provenance citations.
  2. **RSAP** evaluation harness.
  3. **PRRR** primary fragility statistic with locked formula, ε tolerance, two-null comparison, LOPO robustness summary.
- **Tempting additions intentionally not used**: no architectures, no FM pretraining, no LLM agents, no causal inference framework, no synthetic data, no calibration metrics as ranking-defining metrics, no Stress-tier perturbations in main, no extra tasks in main, no extra model families in main.

### System Overview

```
MIMIC-IV v2.2 (primary) + eICU-CRD v2.0 (1 AKI replication)
    │  one MEDS-format harmonization pipeline (frozen)
    ▼
CPL: 7 frozen Minimal Plausible perturbations × 2 tasks
    │  each cohort SHA-256-addressed for reproducibility
    ▼
3 frozen public model families × 3 seeds — common feature spec
    LogReg / XGBoost / GRU-D
    ▼
RSAP harness:
    AUROC (primary metric) · AUPRC (descriptive) · ECE/Brier (appendix only)
    Per-(task, perturbation) leaderboard L_{t,p}, seed-averaged AUROC
    Pairwise Rank-Reversal Rate (PRRR) — primary fragility statistic
    Variance decomposition on within-model AUROC deltas Δ_m(p)
    Two nulls: Null-A (size-matched), Null-B (stratum-matched)
    Leave-one-perturbation-out robustness summary
    ▼
Audit report + public CPL spec + RSAP code + frozen results
```

### Core Mechanism — CPL + PRRR

**CPL** (declarative perturbation DSL): each perturbation has a stable ID, a clinical/provenance citation, an applied-to-task list, and a deterministic SQL/pandas filter. Cohort row-IDs are content-addressed (SHA-256), so any downstream result is reproducible from the spec alone.

**Locked perturbation set (P1–P7)**:
| ID | Description | Provenance |
|----|-------------|------------|
| P1 | first-stay-only vs all-stays | MIMIC code repository default vs alternative |
| P2 | min-LOS 12h vs 24h | EHRSHOT/general default 12h vs Razavian 2025 24h |
| P3 | age threshold ≥ 18 vs ≥ 16 | adult-only standard vs pediatric-adjacent papers |
| P4 | medical-ICU only vs all ICU types | sepsis-MIMIC papers (MICU only) vs EHRSHOT (all) |
| P5 | first-24h ≥ 10 lab measurements vs no requirement | BEHRT / EHRSHOT / Razavian 2025 (min-obs) vs many MIMIC papers (none) |
| P6 | exclude vs include pre-existing CKD (AKI task only) | published AKI cohorts split on this |
| P7 | exclude vs include readmission encounters | index-only vs all-encounter papers |

All 7 are **cohort-membership filters that operate before any task label is computed**. Task definitions (KDIGO AKI stage 2+, vasopressor onset) remain *fixed* across all perturbations.

**PRRR (frozen primary fragility statistic)**:
$$
\text{PRRR}_t \;=\; \frac{2}{|\mathcal{P}|(|\mathcal{P}|-1)} \sum_{p < p'} \frac{2}{M(M-1)} \sum_{i<j} \mathbb{1}\!\left\{\text{ord}_{t,p}(i,j) \neq \text{ord}_{t,p'}(i,j)\right\}
$$
with
$$
\text{ord}_{t,p}(i,j) =
\begin{cases}
+1 & \text{if } \text{AUROC}_{\text{avg}}(m_i; t,p) - \text{AUROC}_{\text{avg}}(m_j; t,p) > \varepsilon \\
-1 & \text{if } \text{AUROC}_{\text{avg}}(m_i; t,p) - \text{AUROC}_{\text{avg}}(m_j; t,p) < -\varepsilon \\
0 & \text{otherwise}
\end{cases}
$$

- ε pre-registered at **1e-3** (sensitivity reported at {1e-4, 1e-3, 1e-2}).
- AUROC_avg(m; t, p) = mean over 3 seeds of model m's held-out AUROC on cohort(p) for task t.
- Range PRRR ∈ [0, 1]; random-rank baseline = 0.5.

**Two nulls**:
- **Null-A (size-matched)**: 1000 random row-ID subsets of |cohort_default|.
- **Null-B (stratum-matched)**: 1000 random subsets stratified to preserve (i) outcome prevalence and (ii) ICU-type proportion of the default cohort.

**Leave-one-perturbation-out (LOPO)** robustness summary: report PRRR_LOPO range (min / median / max) over the 7 leave-one-out subsets, plus H1-ratio LOPO range.

### Modern Primitive Usage
**NONE — intentionally**. The bottleneck is at the cohort-definition step, *before* any model. Foundation-model primitives don't apply; using one to perform the audit invites circular criticism. Frontier-leverage in this paper means *raising the eval bar that current foundation-model papers must pass*.

### Integration into Downstream Pipeline
Stand-alone artifact. Other papers integrate by importing CPL+RSAP, declaring their own cohort spec, and reporting PRRR alongside their AUROC table. Single CLI: `cpl audit --task aki_24h --model my_model.pkl --tier minimal`.

### Training Plan
No training of new models. Frozen public model families *fit* (not pretrained) on each cohort × task × seed combo using a common MEDS-format feature spec. Per-fit budget: ≤ 8 min on RTX 3090 for LogReg/XGBoost; ≤ 25 min for GRU-D. Total: 2 tasks × 7 perturbations × 3 models × 3 seeds = **126 fits on MIMIC-IV** (~25 GPU-h); **63 fits on eICU AKI** (~13 GPU-h); null distributions (already-cached predictions, evaluation only) ~5 GPU-h; size-matching ablation ~25 GPU-h. **Total ≈ 70 GPU-h** (within 200 GPU-h budget).

### Failure Modes and Diagnostics
| Failure mode | Detection | Mitigation |
|--------------|-----------|------------|
| H1 fails on both tasks | bootstrap CI for variance ratio | publish as stability audit (still publishable) |
| MIMIC and eICU disagree on fragility direction | per-site reporting | report both; cross-site disagreement is itself a finding |
| MEDS harmonization injects shift | sanity check vs raw MIMIC | documented in appendix |
| Reviewer dismisses perturbations as arbitrary | per-perturbation provenance citations | every Minimal Plausible perturbation cites a published cohort definition where the alternative is used |
| One dominant perturbation drives all of H1/H2 | leave-one-perturbation-out summary | LOPO_min still > Null-A 95th = robust |
| Null-A too weak | Null-B (stratum-matched) | both nulls must agree for H2 |
| Numerical-noise rank flips | pre-registered ε = 1e-3 with sensitivity sweep | sensitivity at {1e-4, 1e-3, 1e-2} reported |

### Novelty and Elegance Argument

- **Closest work**: Tadigotla 2026 (verbal critique, no instrument); EHRSHOT 2023 (single fixed cohort); MIMIC-Sepsis 2025 (single curated cohort); TableShift 2023 (predefined distribution shift, generic tabular).
- **Concrete differentiation**: declarative perturbation DSL with *provenance citations*, **PRRR as a single locked-formula primary statistic**, dual-null comparison (Null-A + Null-B), **LOPO robustness summary**, content-addressed cohort IDs.
- **Why focused**: central object is the *measurement instrument*; everything else demonstrates measurements with that instrument.

## Claim-Driven Validation Sketch

### Claim 1 (DOMINANT) — H1: Cohort variance can exceed seed variance.
- **Pilot** (≤ 2 GPU-h): 5k MIMIC stays × 1 task (AKI) × 3 perturbations × 3 models × 3 seeds. Compute Var_perturbation(Δ_m) and Var_seed(AUROC). Decision: if ratio > 0.5 on the 5k subset, full run will likely show > 1.
- **Full**: 2 tasks × 7 perturbations × 3 models × 3 seeds on full MIMIC-IV. Bootstrap 95% CI on the variance ratio.
- **Metric**: Var_perturbation(Δ_m) / Var_seed(AUROC), with bootstrap 95% CI.
- **Expected evidence**: bar chart per task with CI; **H1 supported iff CI excludes 1**.

### Claim 2 — H2: PRRR exceeds both Null-A AND Null-B 95th percentile.
- **Metric**: PRRR observed vs Null-A 95th percentile vs Null-B 95th percentile.
- **Expected evidence**: PRRR-vs-null comparison plot per task (two null curves overlaid).

### Claim 3 (SIMPLICITY) — H3: Effect persists after size-matching.
- **Minimal experiment**: downsample all cohorts to common N = min(|cohort_p|), recompute PRRR and H1 ratio.
- **Expected evidence**: ratio similar before/after ⇒ instability is not a sample-size artifact.

### Robustness summary (descriptive, not pre-registered)
- PRRR_LOPO range (min/median/max over 7 LOPO subsets); criterion: PRRR_LOPO_min > Null-A 95th.
- H1-ratio LOPO range.
- ε sensitivity at {1e-4, 1e-3, 1e-2}.

## Experiment Handoff Inputs
- **Must-prove claims**: H1 (variance ratio), H2 (PRRR vs both nulls), H3 (size-matched).
- **Must-run ablations**: variance decomposition with size-matching; eICU cross-site replication on AKI; LOPO summary; ε sensitivity sweep.
- **Critical datasets / metrics**: MIMIC-IV v2.2 (primary), eICU-CRD v2.0 (replication). Primary metric AUROC. Primary statistic PRRR.
- **Highest-risk assumptions**: (a) Minimal Plausible perturbations clinically defensible — mitigated by provenance citations. (b) eICU comparable after MEDS harmonization — reported per-site separately.

## Compute & Timeline

- **GPU-hours**: ~70 GPU-h total (within 200 GPU-h budget).
- **Data / annotation cost**: zero (PhysioNet credentialed access only).
- **Timeline (16 weeks, 1 student)**:
  - W1–2: PhysioNet credential + MIMIC-IV download + MEDS conversion.
  - W3: CPL DSL + 7 frozen perturbations + 2 task definitions + 3 model wrappers.
  - W4: RSAP harness + PRRR (with ε) + Null-A/Null-B + LOPO + bootstrap CI implementation.
  - W5: Pilot (5k stays × AKI × 3 perturbations × 3 models × 3 seeds, ≤ 2 GPU-h).
  - W6–9: Full main runs on MIMIC-IV (2 tasks × 7 perturbations × 3 models × 3 seeds).
  - W10–11: eICU AKI replication.
  - W12: Size-matching + null-distribution ablations + LOPO summary + ε sensitivity sweep.
  - W13–14: Appendix demos (Stress tier, transfusion, mortality, TimeTransformer).
  - W15–16: Paper writeup + open-source release of CPL + RSAP.
