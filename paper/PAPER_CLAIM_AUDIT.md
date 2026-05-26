# Paper Claim Audit Report

**Date**: 2026-05-10T11:38:16.444286Z
**Auditor**: GPT-5.4 xhigh (fresh zero-context Codex MCP thread)
**Verdict**: **FAIL** (claim_mismatch)

## Summary
4 FAIL claims (A11 P7 threshold, A12 P4 delta range scope, A18 arithmetic, A23 fit count), 5 WARN (A1/A2/A22 not in JSON evidence, A14 config mismatch (verified: 3-model on v5 data gives 5/45 not 0/45), A24 exploratory single-replicate). Critical finding: A14 LightGBM contributes 0 strict reversals; XGB-shallow is the actual driver.

## Counts
- Total claims: 24
- PASS: 15
- WARN: 5
- FAIL: 4

## Verified 3/4/5-model subset analysis (CRITICAL)

| Pool | Vaso strict | Vaso tie | AKI strict | AKI tie |
|------|-------------|----------|------------|---------|
| 3-model (logreg,xgb,mlp) | 5/45 | 0 | 0/63 | 6 |
| +LightGBM | **5/90 (LGB adds 0)** | 0 | **0/126 (LGB adds 0)** | — |
| +XGB-shallow | 10/90 (adds 5) | 0 | 6/126 (adds 6) | — |
| 5-model | 10/150 | 0 | 6/210 | 6 |

**LightGBM contributes ZERO strict reversals on either task** — its response profile tracks XGBoost too closely. XGB-shallow is the actual driver of new strict reversals because it has a distinct P4-sensitivity profile.

## Mismatches & Fixes

### A11
- **Claim**: P7 < 0.005 across all 5 models on both tasks
- **Evidence**: AKI×P7 max |Δ| = 0.008 (xgb tr_target__te_target)
- **Fix**: Restrict claim to vasopressor only (< 0.005) or relax bound to < 0.01 on AKI

### A12
- **Claim**: P4 -0.06 to -0.09 on AKI/vaso
- **Evidence**: MIMIC 2x2 max drop 0.0484 AKI / 0.0559 vaso; eICU AKI 0.0567-0.0937
- **Fix**: Distinguish MIMIC range (~0.04-0.06) from eICU range (0.06-0.09)

### A14_verified
- **Claim**: 0/45 → 10/150 = competitor-margin (LightGBM)
- **Evidence**: On m2_v5_max same protocol: 3-model 5/45, +LightGBM still 5/90, +XGB-shallow 10/90
- **Fix**: Reframe: XGB-shallow drives strict flips; LightGBM contributes 0 (its profile tracks XGB too closely)

### A18
- **Claim**: 5 model families × 5 seeds × 3 folds = 15 effective bootstrap samples per (model, perturbation)
- **Evidence**: Arithmetic correct only without 'model families' multiplication
- **Fix**: Restate: '5 seeds × 3 evaluation folds = 15 effective bootstrap samples per (model, perturbation), across 5 model families'

### A23
- **Claim**: Approximately 2,310 fits across MIMIC-IV and eICU
- **Evidence**: m2_v5_max 1050 + m3_repeated 5×~210 = 1050 + 144 (2x2) + 27 (eICU AKI) + 75 (eICU vaso) = ~2350 ≥ 2310; OK if 'approximately'
- **Fix**: Update to '~2,350 fits' for precision

