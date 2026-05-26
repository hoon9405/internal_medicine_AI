# Round 2 Refinement

## Problem Anchor (verbatim from round 0)
- Bottom-line problem: Public-EHR ML benchmarks rank models without measuring whether rankings survive small clinically reasonable perturbations to the **cohort-definition step before training**.
- Must-solve bottleneck: no measurement instrument exists.
- Non-goals: no new architectures, no AUROC chasing, no new datasets.
- Constraints: PhysioNet only, single PhD student, 4 months, ≤ 200 GPU-h, 8× RTX 3090, ≤ 2 GPU-h pilot.
- Success: public artifact + empirical primary finding (rank flips OR rank stability).

## Anchor Check
- Original bottleneck: cohort-definition perturbations *before training*.
- Revisions in this round all push *toward* anchor purity (replace task-spec perturbations with true cohort filters).
- Reviewer suggestions rejected as drift: NONE. The "broader dataset-construction audit" relabel was offered as an alternative; we explicitly choose the narrower, anchor-pure framing instead.

## Simplicity Check
- Dominant contribution after revision: declarative **CPL** (cohort-definition only) + **PRRR** (with locked formula and tie-handling) + **RSAP** (within-model variance decomposition).
- Components removed/swapped:
  - **P4 swapped**: AKI baseline-window (label-spec) → **ICU-type filter** (medical/surgical/cardiac vs all). True cohort filter, published precedent (different MIMIC subgroups in literature).
  - **P5 swapped**: vasopressor threshold (label-spec) → **first-24h-data-density requirement** (≥ 10 lab measurements vs no requirement). Cohort observability filter, published precedent (BEHRT and EHRSHOT both impose minimum-observation requirements).
  - **PRRR formula bug fixed**: corrected to `PRRR_t = 2/(|P|(|P|-1)) · Σ_{p<p'} [1/C(M,2)] · Σ_{i<j} 1{ord_{t,p}(i,j) ≠ ord_{t,p'}(i,j)}` with explicit tie handling (ties → 0 contribution to flip). Range `[0,1]`, random baseline ~0.5.
  - **H1 redefined** on within-model AUROC deltas relative to default cohort (removes model-identity confound).
  - **Seed integration**: ranks computed from **seed-averaged AUROC per (model, perturbation)**, with seed CIs propagated by bootstrap.
- Why mechanism stays small: same 7 perturbations, same 3 models, same 2 tasks; only definitions tightened.

## Changes Made

### 1. PRRR formula bug fix (CRITICAL)
- Reviewer said: range `[0, 0.5]` inconsistent with `|P|²` denominator and `p ≠ p'` summation.
- Action: Lock formula as
  $$
  \text{PRRR}_t = \frac{2}{|\mathcal{P}|(|\mathcal{P}|-1)} \sum_{p < p'} \frac{2}{M(M-1)} \sum_{i<j} \mathbb{1}\{\text{ord}_{t,p}(i,j) \neq \text{ord}_{t,p'}(i,j)\}
  $$
  where `ord_{t,p}(i,j) ∈ {-1, 0, +1}` is the sign of `AUROC_avg(m_i; t,p) - AUROC_avg(m_j; t,p)`. Ties (`= 0`) contribute 0 to the indicator. Range `[0, 1]`. Random-rank baseline = 0.5.
- Reasoning: a single primary statistic with a frozen, well-defined formula is the entire point of the method.

### 2. P4/P5 swapped to true cohort filters (Drift)
- Reviewer said: P4/P5 are task/label-spec perturbations, drift from anchor.
- Action: Replace P4 and P5:
  - **P4 (new)**: ICU-type filter — restrict to medical ICU vs all ICU types. Provenance: many MIMIC papers restrict to medical ICU (e.g., to study sepsis populations); EHRSHOT and others use all ICU types.
  - **P5 (new)**: first-24h data-density requirement — require ≥ 10 lab measurements in first 24h vs no requirement. Provenance: BEHRT/EHRSHOT and Razavian 2025 impose minimum-observation requirements; many MIMIC papers do not.
- Reasoning: both are unambiguously cohort-membership filters that operate before any task label is computed. Task definitions (KDIGO AKI stage 2+, vasopressor onset) remain *fixed* across all perturbations.
- Impact: anchor purity restored; the original H1–H3 hypotheses still apply.

### 3. H1 variance decomposition unit (CRITICAL)
- Reviewer said: variance decomposition on raw AUROCs lets model identity dominate.
- Action: Redefine H1 as:
  - For each model `m`, compute Δ_m(p) = AUROC_avg(m; p) − AUROC_avg(m; default_cohort).
  - Var_perturbation := Var_p[Δ_m(p)] averaged over models.
  - Var_seed := Var_seed[AUROC(m; p, seed)] averaged over (m, p).
  - **H1**: Var_perturbation / Var_seed > 1 on at least 1 of 2 main tasks (MIMIC-IV) with bootstrap 95% CI.
- Reasoning: within-model deltas remove the obvious model-identity confound while preserving the clinical question (does cohort-choice perturb my reported AUROC by more than rerunning with a new seed?).

### 4. Seed integration locked (Method Specificity)
- Reviewer said: "are ranks computed from mean AUROC, pooled predictions, or something else?"
- Action: **seed-averaged AUROC per (model, perturbation)**. Bootstrap 1000 resamples over (seed, eval-split-fold) for CIs. PRRR computed on point estimates; PRRR CIs computed by bootstrap.
- Reasoning: cleanest unbiased estimator of the model's per-perturbation performance.

### 5. Calibration metrics relegated (Simplification)
- Reviewer said: keep AUPRC/ECE/Brier out of main unless they support one claim.
- Action: AUPRC reported as descriptive secondary table; ECE/Brier moved to appendix. None of them define rankings or hypotheses.

### 6. Locked perturbation set (final)
- **P1**: first-stay-only vs all-stays. Provenance: MIMIC code repository default vs alternative.
- **P2**: min-LOS 12h vs 24h. Provenance: 12h common (MIMIC-IV benchmark) vs 24h (Razavian 2025).
- **P3**: age threshold ≥ 18 vs ≥ 16. Provenance: adult-only (most papers) vs adolescents-included (some pediatric-adjacent papers).
- **P4 (new)**: medical-ICU only vs all ICU types. Provenance: sepsis-focused MIMIC papers restrict to MICU; EHRSHOT uses all.
- **P5 (new)**: first-24h ≥ 10 labs requirement vs no requirement. Provenance: BEHRT/EHRSHOT impose min-observation; many do not.
- **P6**: include vs exclude pre-existing CKD (AKI task only). Provenance: some AKI papers exclude CKD as confounder, others include.
- **P7**: include vs exclude readmission encounters. Provenance: some papers index-encounter only, others include all.

## Revised Proposal — Round 2 final

### Method Thesis (locked)
A reusable declarative **Cohort Perturbation Library (CPL)** plus the **Pairwise Rank-Reversal Rate (PRRR)** with locked formula turns "cohort-definition sensitivity" from a folkloric concern into a measurable benchmark object on public EHR.

### Contribution Focus (locked)
- **Dominant**: CPL + PRRR + RSAP harness, instrumented on MIMIC-IV across 2 internal-medicine tasks (24h AKI stage 2+, 24h vasopressor onset) with 1 eICU AKI replication.
- **Optional supporting**: a single empirical headline result on those tasks.
- **Non-contributions**: no architectures, tasks, datasets, pretraining, theory.

### PRRR (FROZEN)
$$
\text{PRRR}_t = \frac{2}{|\mathcal{P}|(|\mathcal{P}|-1)} \sum_{p < p'} \frac{2}{M(M-1)} \sum_{i<j} \mathbb{1}\{\text{ord}_{t,p}(i,j) \neq \text{ord}_{t,p'}(i,j)\}
$$
- `ord_{t,p}(i,j) = sign(AUROC_avg(m_i; t,p) − AUROC_avg(m_j; t,p))` ∈ {−1, 0, +1}.
- Ties contribute 0 to the indicator.
- Range `[0, 1]`. Random-rank baseline = 0.5.
- Null: 1000 size-matched random perturbations of cohort row-IDs.

### Pre-registered hypotheses (FROZEN)
- **H1 (PRIMARY)**: Var_perturbation(Δ_m) / Var_seed(AUROC) > 1 on ≥ 1 of 2 main tasks (MIMIC-IV), with bootstrap 95% CI excluding 1.
- **H2**: PRRR > null-PRRR-95th-percentile on ≥ 1 task.
- **H3 (SIMPLICITY)**: H1 effect persists after cohort size-matching (downsample to common N).

### Compute (locked)
~65 GPU-h total. 16-week timeline unchanged.

### Failure handling
- If H1 fails on both tasks → publish as stability audit (still publishable).
- If MIMIC and eICU disagree → report both; cross-site disagreement is itself a finding.
- Per-perturbation provenance citations defend against "arbitrary perturbation" objection.
