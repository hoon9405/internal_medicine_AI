# Ed Review: Round 7 (post-max-grid + eICU vaso + near-tied)

- **Date**: 2026-04-29
- **Score**: **9.6 / 10**
- **Verdict**: **STRONG**
- **LOOP COMPLETE**: **예** (advisor explicit)
- **Reviewer thread**: same `019dd938-f720-71f3-a178-7db5cf8cbebc`

## What changed since Round 6 (9.0 → 9.6, Δ +0.6)

| Action | Outcome |
|--------|---------|
| Add **LightGBM** (near-tied to XGB, < 0.005 AUROC margin) and **XGB-shallow** as 4th/5th models | Vaso strict reversals 0/45 → **10/150** — confirms advisor Round-4 model-gap-protection hypothesis |
| 5 seeds × 3 folds = 15 effective bootstrap samples | Var ratio CI tightened: vaso [4.95, 12.71] (was [5.57, 6839 capped]); AKI [1.61, 3.65] (was [1.76, 1937 capped]) |
| eICU **vasopressor** 24h replication (P1+P4+P7) | 2/30 strict reversals externally; LightGBM also near-tied to XGB on eICU → near-tied finding generalizes |
| AUPRC + Brier + ECE on all fits | Calibration metrics now reportable in appendix |

## Critical Feedback (Round 7)
**Paper focus drift** — 결과가 너무 많아서 main contribution이 흐려질 위험. Minimum fix: paper drafting에서 main claim 1개로 고정, AUPRC/Brier/ECE/일부 보조표는 appendix.

## Final main claim (advisor literal)
> "Cohort perturbation audit has diagnostic value because it separates genuine drivers from artifacts, and rank fragility appears when perturbation-induced AUROC shifts meet near-tied competitors."

## Stop condition triggered
- Score 9.6 / 10 ≥ STRONG threshold
- LOOP COMPLETE explicitly stated
- Δscore +0.6 (above plateau threshold but advisor judged contribution-saturating)
- Advisor: "이제 paper-writing으로 가세요"

## Score trajectory (autonomous loop)
| Round | Score | Verdict | LOOP COMPLETE | Action |
|-------|-------|---------|---------------|--------|
| 1 | (qual) | NEEDS_WORK | no | patient-level split |
| 2 | (qual) | NEEDS_WORK | no | repeated size-matching |
| 3 | (qual) | STRONG (internal) | no | eICU lean |
| 4 | (qual) | STRONG (disciplined) | no | narrative surgery |
| 5 | 8.3 | STRONG | no | P4 plausibility defense |
| 6 | 9.0 | STRONG | yes (advisor) | (loop offered to stop) |
| **7** | **9.6** | **STRONG** | **yes (final)** | (proceed to paper-writing) |

## Next phase (per memory pattern)
- `/paper-writing — venue: MLHC` ← every paper section gets ed-persona review per `feedback_default_review_pattern.md`.
- Main claim locked: artifact-killing diagnostic value + competitor-margin-dependent rank fragility.
- Appendix items: AUPRC, Brier, ECE, Stress-tier perturbations, GRU-D demo, subgroup stratification (future).
