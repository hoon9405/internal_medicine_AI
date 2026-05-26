# Table 5 — Train/Test 2x2 perturbation decomposition

Each row: AUROC for `model` averaged over 3 seeds. Rows grouped by `target_pert` and `task`.

**Quadrant labels**:
- `tr_default__te_default`: baseline (default cohort train, default cohort test)
- `tr_default__te_target`: evaluation-side effect of perturbation
- `tr_target__te_default`: training-side effect of perturbation
- `tr_target__te_target`: both effects (matches M2)

## aki_24h × P4

| Model | tr_def→te_def | tr_def→te_tgt | tr_tgt→te_def | tr_tgt→te_tgt | Δ_eval | Δ_train |
|-------|---------------|---------------|---------------|---------------|--------|---------|
| logreg | 0.7127 | 0.7143 | 0.6995 | 0.7138 | +0.0015 | -0.0132 |
| mlp | 0.7339 | 0.6855 | 0.6961 | 0.7032 | -0.0484 | -0.0378 |
| xgb | 0.7429 | 0.7433 | 0.7116 | 0.7293 | +0.0004 | -0.0312 |

## aki_24h × P7

| Model | tr_def→te_def | tr_def→te_tgt | tr_tgt→te_def | tr_tgt→te_tgt | Δ_eval | Δ_train |
|-------|---------------|---------------|---------------|---------------|--------|---------|
| logreg | 0.7127 | 0.7228 | 0.7127 | 0.7237 | +0.0101 | -0.0001 |
| mlp | 0.7339 | 0.7349 | 0.7319 | 0.7367 | +0.0010 | -0.0021 |
| xgb | 0.7429 | 0.7495 | 0.7400 | 0.7510 | +0.0067 | -0.0029 |

## vasopressor_24h × P4

| Model | tr_def→te_def | tr_def→te_tgt | tr_tgt→te_def | tr_tgt→te_tgt | Δ_eval | Δ_train |
|-------|---------------|---------------|---------------|---------------|--------|---------|
| logreg | 0.8905 | 0.8757 | 0.8611 | 0.8909 | -0.0148 | -0.0294 |
| mlp | 0.9085 | 0.8766 | 0.8526 | 0.8792 | -0.0319 | -0.0560 |
| xgb | 0.9149 | 0.8988 | 0.8806 | 0.9022 | -0.0161 | -0.0343 |

## vasopressor_24h × P7

| Model | tr_def→te_def | tr_def→te_tgt | tr_tgt→te_def | tr_tgt→te_tgt | Δ_eval | Δ_train |
|-------|---------------|---------------|---------------|---------------|--------|---------|
| logreg | 0.8905 | 0.8943 | 0.8899 | 0.8939 | +0.0037 | -0.0006 |
| mlp | 0.9085 | 0.9080 | 0.9066 | 0.9072 | -0.0005 | -0.0019 |
| xgb | 0.9149 | 0.9166 | 0.9146 | 0.9189 | +0.0016 | -0.0003 |

## Reading the decomposition

- **Δ_eval = AUROC(tr_def→te_tgt) − AUROC(tr_def→te_def)**: how much the *evaluation* cohort change alone hurts (or helps).
- **Δ_train = AUROC(tr_tgt→te_def) − AUROC(tr_def→te_def)**: how much *training* on the perturbed cohort hurts (or helps) when tested on the default.
- If |Δ_eval| ≫ |Δ_train|: the perturbation primarily changes evaluation difficulty.
- If |Δ_train| ≫ |Δ_eval|: training distribution shift dominates.
- If both are comparable: the LOPO ratio drop is genuinely from both axes.
