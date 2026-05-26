# Research Proposal: Cohort Perturbation Audits for Public EHR Benchmarks

## Problem Anchor
- **Bottom-line problem**: Public-EHR ML benchmarks (MIMIC-IV / eICU-CRD families) report leaderboard rankings to defend architectural improvements, but no one has measured whether those rankings survive small, clinically reasonable perturbations to the cohort-definition step that comes *before* any model is trained.
- **Must-solve bottleneck**: There is no measurement instrument — taxonomy, perturbation library, evaluation protocol, rank-stability metric — for cohort-induced ranking instability. Tadigotla 2026 verbally itemizes this gap; nobody has formalized it as a benchmark object.
- **Non-goals**: (a) Building a new EHR foundation model. (b) Improving any single model's AUROC. (c) Inventing new architectures. (d) Replacing existing benchmarks.
- **Constraints**: Public PhysioNet data only (MIMIC-IV v2.2 + eICU-CRD v2.0). Single PhD student, 4-month timeline, ≤ 200 GPU-hours total, ≤ 2 GPU-hours per pilot, 8× RTX 3090 ceiling.
- **Success condition**: A frozen, reusable, public perturbation library + rank-stability evaluation protocol that the community can cite to qualify leaderboard claims, accompanied by an empirical primary finding (rank flips OR rank stability) that is publishable as a benchmark/audit paper at MLHC, CHIL, ML4H, JAMIA-AI, or NPJ Digital Medicine.

## Technical Gap

**Current pipeline failure point**. Public-EHR ML papers fix one cohort definition (typically: first ICU stay only, ≥ 24h LOS, age ≥ 18, primary outcome label set by some inclusion rule), train multiple architectures, and compare AUROC on a held-out split. They do not report whether *small, clinically defensible variations* of that cohort definition would have produced a different leaderboard. Tadigotla 2026 (`paper:tadigotla2026_translational_gaps_graph`) lists "cohort-construction transparency" and "sensitivity analysis" as *missing axes* in the entire EHR-FM literature.

**Why naive fixes are insufficient**. (a) Adding more architectures doesn't reveal cohort sensitivity. (b) Doing one ad-hoc sensitivity check (e.g., "we also tried excluding renal patients") is anecdotal, not a measurement. (c) "External validation" on eICU is *one perturbation*; it does not characterize the rank-stability surface. (d) TableShift (NeurIPS 2023) measures *distribution* shift, not cohort-definition shift, and is not clinically motivated.

**Smallest adequate intervention**. A declarative perturbation library (cohort filter as code) + a frozen evaluation harness + a rank-stability metric set (Kendall τ, rank-flip rate, between-perturbation variance vs between-seed variance). No new models, no new tasks, no new datasets — only a measurement layer over existing public data.

**Frontier-native alternative**. None: this is intentionally a *pre-modeling-era* problem. Foundation-model primitives (LLMs/VLMs/diffusion/RL) do not naturally apply to "what is the cohort?" The intervention belongs at the **evaluation layer**, not the model layer. Frontier-leverage in this paper means *raising the eval bar that current foundation-model papers must pass*, not deploying a frontier model.

**Core technical claim**. Cohort-definition variance, on plausible perturbations within published clinical-inclusion conventions, induces between-perturbation rank variance that **exceeds between-seed rank variance** for at least one major public EHR task — meaning architecture comparisons in the literature are partially confounded with cohort choice.

**Required evidence**. Direct measurement on ≥ 1 task with ≥ 4 model families × ≥ 12 perturbations × ≥ 3 seeds, plus replication on eICU-CRD.

## Method Thesis

- **One-sentence thesis**: A reusable, declarative perturbation library plus a rank-stability evaluation protocol turns "cohort-definition sensitivity" from a folkloric concern into a measurable benchmark object on public EHR.
- **Why this is the smallest adequate intervention**: We add nothing to the model layer; the intervention is purely at the evaluation layer (cohort taxonomy + rank-stability metric + harness). Architectures, tasks, and datasets are all already public.
- **Why this route is timely in the foundation-model era**: Foundation-model papers (BEHRT lineage → DT-BEHRT 2026, Razavian 2025, Tadigotla 2026 critique) compete on AUROC deltas of 0.5–2.0 points; we will quantify whether the cohort-induced rank standard deviation is itself larger than those deltas, providing a direct answer to "is your architecture comparison scientifically meaningful?"

## Contribution Focus

- **Dominant contribution**: a public, declarative **Cohort Perturbation Library (CPL)** + frozen **Rank Stability Audit Protocol (RSAP)**, instrumented on MIMIC-IV v2.2 and eICU-CRD v2.0, that measures whether public-EHR leaderboard rankings survive small clinically reasonable cohort-definition edits.
- **Optional supporting contribution**: a *single* empirical headline result on 4 internal-medicine tasks (24h AKI stage 2+, 24h transfusion proxy, 24h vasopressor onset, 48h ICU mortality) — either "rankings flip" (fragility paper) or "rankings hold" (stability audit paper).
- **Explicit non-contributions**: no new architectures, no new tasks, no new datasets, no new pretraining objectives, no theoretical results.

## Proposed Method

### Complexity Budget
- **Frozen / reused**: MIMIC-IV v2.2 raw tables, eICU-CRD v2.0 raw tables, MEDS-format conversion (existing public tooling), scikit-learn LogReg, XGBoost / LightGBM, public GRU-D reference implementation, public small Transformer (e.g., a 4-layer time-series Transformer ≤ 5M params). All four model families are already public.
- **New trainable components**: zero. (We do not train a new architecture.)
- **New non-trainable components**: (1) the **Cohort Perturbation Library (CPL)** — a declarative DSL for cohort filters; (2) the **Rank Stability Audit Protocol (RSAP)** — an evaluation harness that runs all combinations and computes rank-stability metrics; (3) the **Cohort Fragility Index (CFI)** — a per-task, per-model-pair scalar summarizing rank instability under the perturbation set.
- **Tempting additions intentionally not used**: no new model architectures, no foundation-model pretraining, no LLM agent component (would inflate compute and dilute claim), no causal inference framework (orthogonal), no synthetic-data augmentation.

### System Overview

```
              ┌──────────────────────────────────────────────────┐
              │  MIMIC-IV v2.2  +  eICU-CRD v2.0 (PhysioNet)     │
              │  raw → MEDS-format common schema                  │
              └──────────────┬───────────────────────────────────┘
                             │
        ┌────────────────────┴────────────────────┐
        │  Cohort Perturbation Library (CPL)      │
        │  declarative DSL: filter spec → cohort  │
        │  P_default ∪ {P_minimal} ∪ {P_stress}   │
        └────────────────────┬────────────────────┘
                             │
                             ▼  (12–15 cohorts × 4 tasks)
        ┌────────────────────┴────────────────────┐
        │  4 model families × 3 seeds (frozen)    │
        │  LogReg / XGBoost / GRU-D / TimeTransformer │
        └────────────────────┬────────────────────┘
                             │
                             ▼  (per-task leaderboard × N perturbations)
        ┌────────────────────┴────────────────────┐
        │  Rank Stability Audit Protocol (RSAP)   │
        │  Kendall τ, rank-flip rate, variance     │
        │  decomposition, Cohort Fragility Index   │
        └────────────────────┬────────────────────┘
                             │
                             ▼
                Audit report + public artifacts
```

### Core Mechanism — Cohort Perturbation Library + Rank Stability Audit Protocol

**CPL (declarative cohort filter DSL).**

```python
# Example perturbation spec (TOML/YAML, version-controlled)
[perturbation.minimal_plausible.first_stay_only]
description = "Restrict to subject's first ICU stay (vs. all stays)"
provenance = "PMID:30580737, MIMIC code repository default"
filter = "stay_rank == 1"
applied_to = ["mimic-iv", "eicu-crd"]

[perturbation.minimal_plausible.min_los_24h_vs_12h]
description = "Increase minimum LOS from 12h to 24h"
filter = "stay_los_hours >= 24"
provenance = "Common in ICU benchmark papers; varies between 6h–48h"

[perturbation.stress.exclude_ckd]
description = "Exclude pre-existing CKD (ICD-10 N18.*) from AKI cohort"
provenance = "Some AKI papers exclude, others don't"
applied_to = ["aki_24h"]
```

Each perturbation has a stable ID, a clinical/provenance citation, an applied-to-task list, and a deterministic SQL/pandas transform. Two tiers: **Minimal Plausible** (changes that any reviewer would accept as defensible) and **Stress** (intentionally extreme to trace the failure curve). The library is versioned and content-addressed (SHA-256 of cohort row IDs after each filter, so any downstream result is reproducible from the filter spec alone).

**Task suite** (4 internal-medicine tasks, all public, all reproducible from MIMIC-IV / eICU):
1. **24h AKI stage 2+ onset** (KDIGO criteria from creatinine + urine output, public definition).
2. **24h vasopressor onset** (norepinephrine / vasopressin / phenylephrine / epinephrine starts).
3. **24h transfusion proxy** (any pRBC transfusion order).
4. **48h ICU mortality**.

**Model families** (4, all frozen public implementations):
1. LogReg with hand-crafted features (SOFA-style summary stats over labs/vitals).
2. XGBoost (same features + lab-trajectory summaries).
3. GRU-D (handles missingness natively).
4. Small TimeTransformer (4 layers, ≤ 5M params).

**RSAP (evaluation harness).** For each task t, perturbation p, model m, seed s, compute:
- AUROC, AUPRC, ECE, Brier on the held-out split of cohort(p).
- Per-(t, p) leaderboard L_{t,p} = rank of models {m₁..m₄}.
- Per-task cross-perturbation Kendall τ matrix τ_{t}(p, p').
- Rank-flip rate: fraction of {m_i, m_j} pairs whose rank order flips between any two perturbations in the Minimal Plausible tier.
- Variance decomposition: Var_total = Var_seed + Var_perturbation + Var_residual.
- **Cohort Fragility Index (CFI)** per task: CFI_t = 1 − median Kendall τ over Minimal Plausible perturbations. CFI ∈ [0, 2]; CFI = 0 means perfectly stable, CFI = 1 means random.

**Why this is the main novelty.** Cohort sensitivity has been *talked about* (Tadigotla 2026), but never operationalized into a public, declarative artifact + a metric. We make it *measurable* with frozen scripts and provenance.

### Optional Supporting Component
None. The empirical headline (rank flip vs hold) emerges from the same harness; it does not require new components.

### Modern Primitive Usage
- **Which LLM / VLM / Diffusion / RL primitive is used**: NONE.
- **Why**: the bottleneck is at the cohort-definition step, before any model. Foundation-model primitives don't apply to "is this cohort the same as that cohort?" Forcing one in would be decoration, not mechanism.
- **Why this is honest in 2026**: the paper *audits* foundation-model evaluations. Using one to perform the audit would invite circular criticism.

### Integration into Base Generator / Downstream Pipeline
This is a **stand-alone evaluation artifact**. Other papers integrate by importing CPL + RSAP, declaring a cohort spec, and reporting CFI alongside their AUROC table. We provide a one-line CLI: `cpl audit --task aki_24h --model my_model.pkl --tier minimal`.

### Training Plan
There is no training of *new* models. Frozen public model families are *fit* (not pretrained) on each cohort × task × seed combo. Per-fit budget: ≤ 8 min on a single RTX 3090 for LogReg/XGBoost; ≤ 25 min for GRU-D / TimeTransformer. Total compute: 4 tasks × ~12 cohorts × 4 models × 3 seeds = ~576 fits at avg ~12 min = ~115 GPU-hours.

### Failure Modes and Diagnostics
| Failure mode | Detection | Mitigation |
|--------------|-----------|------------|
| Only 1 task shows mild noisy flips, others stable | Pre-registered H1–H5; if H1 fails on 0 tasks, claim becomes the stability audit | Pre-register both alternatives; the "stability audit" framing is the safety net |
| MIMIC and eICU disagree on fragility direction | Per-site reporting | Report both honestly; cross-site disagreement is itself a finding |
| MEDS-format harmonization itself injects shift | Single-site internal sanity check (MIMIC default vs MIMIC-with-MEDS-roundtrip) | Documented in Appendix; orthogonal effect |
| Perturbations are dismissed as "arbitrary" | Provenance citations on each perturbation | Every Minimal Plausible perturbation cites a published cohort definition that already differs |
| Result interpreted as "your perturbations are wrong" | Released CPL spec is forkable | Any reviewer can fork the spec and re-run; we embrace the dialogue |

### Novelty and Elegance Argument

- **Closest work**: Tadigotla 2026 (verbal critique, 7-axis evaluation framework, no benchmark). EHRSHOT 2023 (fixes one cohort, no perturbation). MIMIC-Sepsis 2025-10 (single curated cohort). TableShift 2023 (predefined distribution shift, generic tabular, not clinically motivated).
- **Concrete differentiation**: We are the first to (i) publish a *declarative perturbation DSL* with provenance citations, (ii) define a quantitative *rank-stability metric* (CFI), (iii) report variance decomposition isolating cohort effect from seed effect, and (iv) instantiate this on multiple internal-medicine tasks with cross-site replication.
- **Why focused, not module-pile-up**: the paper's central object is the *measurement instrument*, not a model. Everything else is in service of demonstrating that instrument's measurements.

## Claim-Driven Validation Sketch

### Claim 1 (DOMINANT): Cohort-induced rank variance can exceed seed-induced rank variance on public EHR tasks.
- **Minimal experiment**: On MIMIC-IV / 24h AKI, run 4 models × 12 Minimal Plausible perturbations × 3 seeds. Compute Var_seed and Var_perturbation across the leaderboard ranks.
- **Baselines / ablations**: report each model's between-seed variance as the natural baseline.
- **Metric**: ratio Var_perturbation / Var_seed; expected ≥ 1 on at least 1 task.
- **Expected evidence**: a clean variance-decomposition bar chart per task.

### Claim 2 (SUPPORTING): The Cohort Fragility Index identifies tasks where architecture comparisons are scientifically unstable.
- **Minimal experiment**: Compute CFI for all 4 tasks on MIMIC-IV, replicate on eICU-CRD.
- **Baselines / ablations**: report null distribution of CFI under random perturbations of equal "size" (matched filter complexity).
- **Metric**: CFI value vs null; tasks with CFI > null-95% qualify as "rank-fragile."
- **Expected evidence**: per-task CFI table with null-comparison columns.

### Claim 3 (SUPPORTING / SIMPLICITY CHECK): Rank instability is not driven by trivial cohort-size differences.
- **Minimal experiment**: ablate by size-matching the cohorts after perturbation (downsample to common N).
- **Metric**: CFI before vs after size-matching.
- **Expected evidence**: similar CFI ⇒ instability is not a sample-size artifact.

## Experiment Handoff Inputs

- **Must-prove claims**: C1 (cohort > seed variance), C2 (CFI > null on ≥ 1 task), C3 (size-matching does not collapse instability).
- **Must-run ablations**: variance decomposition with size-matching, single-site vs cross-site CFI, Minimal vs Stress tier separation.
- **Critical datasets / metrics**: MIMIC-IV v2.2 (primary), eICU-CRD v2.0 (replication). Metrics: AUROC, AUPRC, Kendall τ, rank-flip rate, CFI.
- **Highest-risk assumptions**: (a) Minimal Plausible perturbations are clinically defensible — mitigated by per-perturbation provenance citations. (b) eICU is comparable enough to MIMIC after MEDS harmonization — mitigated by reporting both single-site and cross-site CFI separately.

## Compute & Timeline Estimate
- **Estimated GPU-hours**: ~115 GPU-h primary + ~25 GPU-h for size-matching ablation + ~30 GPU-h for stress-tier extension = **~170 GPU-h total** (within the 200 GPU-h budget).
- **Data / annotation cost**: zero (PhysioNet credentialed access only; no manual annotation).
- **Timeline (16 weeks)**:
  - W1–2: PhysioNet credential + MIMIC-IV download + MEDS conversion.
  - W3–4: CPL DSL + 4 task definitions + 4 model wrappers.
  - W5–6: Pilot (1 task × 3 perturbations × 4 models × 3 seeds, ≤ 2 GPU-h).
  - W7–10: Full main runs on MIMIC-IV.
  - W11–12: eICU replication.
  - W13: Size-matching + null-distribution ablations.
  - W14–16: Paper writeup + open-source release.
