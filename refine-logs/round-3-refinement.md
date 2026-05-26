# Round 3 Refinement

## Problem Anchor (verbatim from round 0)
*(unchanged)*

## Anchor Check
- All Round-3 changes are pure statistical hardening of the existing instrument; no conceptual change.
- Reviewer drift suggestions: NONE this round.

## Simplicity Check
- Dominant contribution unchanged.
- Three hardening additions are essentially free in compute (use already-cached fits): tie tolerance, second null, leave-one-perturbation-out summary.

## Changes Made

### 1. Pre-registered tie tolerance (MINOR)
- Reviewer said: exact AUROC equality won't happen; without ε, numerical jitter creates artificial reversals.
- Action: define
  $$\text{ord}_{t,p}(i,j) = \begin{cases} +1 & \text{if } \text{AUROC}_{\text{avg}}(m_i; t,p) - \text{AUROC}_{\text{avg}}(m_j; t,p) > \varepsilon \\ -1 & \text{if } \text{AUROC}_{\text{avg}}(m_i; t,p) - \text{AUROC}_{\text{avg}}(m_j; t,p) < -\varepsilon \\ 0 & \text{otherwise} \end{cases}$$
  with **ε = 1e-3** pre-registered. Sensitivity reported at ε ∈ {1e-4, 1e-3, 1e-2} to show tolerance choice is not load-bearing.
- Reasoning: 1e-3 in AUROC is below the bootstrap CI width on cohorts of ~5–20k stays, so it absorbs numerical noise without erasing real differences. Sensitivity sweep documents that choice.

### 2. Stratified sensitivity null (IMPORTANT)
- Reviewer said: pure size-matched random-subset null may be too weak.
- Action: report two nulls per task:
  - **Null-A (size-matched, simple)** — random row-ID subsets of |cohort_default|, 1000 samples (current).
  - **Null-B (stratum-matched)** — random subsets stratified to preserve (i) outcome prevalence and (ii) ICU-type proportion of the default cohort, 1000 samples.
- Reasoning: Null-A tests whether observed PRRR is implausible under any cohort-size-matched random selection; Null-B tests the harder version where the random selection is forced to look "structurally like a cohort." Both should agree if the H2 finding is robust.
- Cost: zero extra training; only re-evaluation passes through cached predictions.

### 3. Leave-one-perturbation-out (LOPO) summary (IMPORTANT)
- Reviewer said: one strong perturbation could drive H1/H2.
- Action: report
  - **PRRR_LOPO range**: min / median / max PRRR_t over the 7 leave-one-out subsets (each computed on 6 remaining perturbations).
  - **H1 ratio LOPO range**: min / median / max of (Var_perturbation / Var_seed) over LOPO subsets.
  - **Robustness criterion** (descriptive, not pre-registered): if PRRR_LOPO_min still exceeds Null-A 95th, we have evidence that no single perturbation drives the result.
- Reasoning: directly answers the "what if you cherry-picked one filter" attack with a quantitative summary.
- Cost: zero extra fits.

## Final Locked Instrument

### CPL — 7 frozen Minimal Plausible perturbations (FINAL)
| ID | Description | Provenance |
|----|-------------|------------|
| P1 | first-stay-only vs all-stays | MIMIC code repository default vs alternative |
| P2 | min-LOS 12h vs 24h | EHRSHOT/general default 12h vs Razavian 2025 24h |
| P3 | age threshold ≥ 18 vs ≥ 16 | adult-only standard vs pediatric-adjacent papers |
| P4 | medical-ICU only vs all ICU types | sepsis-MIMIC papers (MICU only) vs EHRSHOT (all) |
| P5 | first-24h ≥ 10 lab measurements vs no requirement | BEHRT/EHRSHOT/Razavian 2025 (min-obs) vs many MIMIC papers (none) |
| P6 | exclude vs include pre-existing CKD (AKI task only) | published AKI cohorts split on this |
| P7 | exclude vs include readmissions | index-only vs all-encounter papers |

### PRRR (FROZEN with ε)
$$
\text{PRRR}_t = \frac{2}{|\mathcal{P}|(|\mathcal{P}|-1)} \sum_{p < p'} \frac{2}{M(M-1)} \sum_{i<j} \mathbb{1}\{\text{ord}_{t,p}(i,j) \neq \text{ord}_{t,p'}(i,j)\}
$$
- `ord_{t,p}(i,j)` defined with ε = 1e-3 (sensitivity at {1e-4, 1e-3, 1e-2}).
- Range [0, 1]; random-rank baseline = 0.5.
- Two nulls reported: Null-A (size-matched), Null-B (stratum-matched).

### Hypotheses (FROZEN)
- **H1 (PRIMARY)**: Var_perturbation(Δ_m) / Var_seed(AUROC) > 1 on ≥ 1 of 2 main tasks (MIMIC-IV), bootstrap 95% CI excluding 1.
- **H2**: PRRR > 95th-percentile of Null-A AND Null-B on ≥ 1 task.
- **H3 (SIMPLICITY)**: H1 effect persists after cohort size-matching to common N.
- **Robustness summary (descriptive, not a hypothesis)**: PRRR_LOPO_min still exceeds Null-A 95th.

### Compute (locked)
~70 GPU-h total (small bump for stratified null evaluation; still well within 200 GPU-h budget).

### Method Thesis (locked)
A reusable declarative **CPL** (cohort-definition only) plus the **PRRR** with locked formula, two nulls, and LOPO robustness turns "cohort-definition sensitivity" from a folkloric concern into a measurable benchmark object on public EHR.

### Contribution Focus (locked)
- **Dominant**: CPL + PRRR + RSAP harness, instrumented on MIMIC-IV across 24h AKI stage 2+ and 24h vasopressor onset, with eICU AKI replication.
- **Supporting**: a single empirical headline (rank flips OR rank stability).
- **Non-contributions**: no architectures, tasks, datasets, pretraining, theory.

### Modern Primitive Usage
NONE — confirmed across all 3 review rounds.
