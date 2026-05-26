# Exact reversal counts + pairwise baseline margins

Resolves the faux-precision concern: PRRR translated to explicit reversals/opportunities.

## Scope: raw

| Task | Reversals / Opportunities | PRRR (strict ε=1e-3) | Min baseline margin | Max baseline margin |
|---|---|---|---|---|
| aki_24h | **6 / 63** (21 pert × 3 model pairs) | 0.0952 | 0.0072 | 0.0308 |
| vasopressor_24h | **0 / 45** (15 pert × 3 model pairs) | 0.0000 | 0.0067 | 0.0262 |

### Default-cohort pairwise AUROC margins (ceiling-effect check)

**aki_24h**: `logreg - mlp` = -0.0237, `logreg - xgb` = -0.0308, `mlp - xgb` = -0.0072

**vasopressor_24h**: `logreg - mlp` = -0.0195, `logreg - xgb` = -0.0262, `mlp - xgb` = -0.0067

## Scope: size_matched

| Task | Reversals / Opportunities | PRRR (strict ε=1e-3) | Min baseline margin | Max baseline margin |
|---|---|---|---|---|
| aki_24h | **8 / 63** (21 pert × 3 model pairs) | 0.1270 | 0.0024 | 0.0180 |
| vasopressor_24h | **5 / 45** (15 pert × 3 model pairs) | 0.1111 | 0.0061 | 0.0290 |

### Default-cohort pairwise AUROC margins (ceiling-effect check)

**aki_24h**: `logreg - mlp` = +0.0024, `logreg - xgb` = -0.0157, `mlp - xgb` = -0.0180

**vasopressor_24h**: `logreg - mlp` = -0.0061, `logreg - xgb` = -0.0290, `mlp - xgb` = -0.0229


## Reversal-by-reversal table (model_pair × pert_pair)

| Task | Scope | Model pair | Pert pair | diff at p1 | diff at p2 | swing | baseline margin |
|------|-------|------------|-----------|------------|------------|-------|-----------------|
| aki_24h | raw | logreg vs mlp | P1 vs P4 | -0.0237 | +0.0020 | +0.0256 | -0.0237 |
| aki_24h | raw | logreg vs mlp | P2 vs P4 | -0.0237 | +0.0020 | +0.0257 | -0.0237 |
| aki_24h | raw | logreg vs mlp | P3 vs P4 | -0.0224 | +0.0020 | +0.0243 | -0.0237 |
| aki_24h | raw | logreg vs mlp | P4 vs P5 | +0.0020 | -0.0244 | -0.0263 | -0.0237 |
| aki_24h | raw | logreg vs mlp | P4 vs P6 | +0.0020 | -0.0177 | -0.0197 | -0.0237 |
| aki_24h | raw | logreg vs mlp | P4 vs P7 | +0.0020 | -0.0183 | -0.0203 | -0.0237 |
| aki_24h | size_matched | logreg vs mlp | P1 vs P2 | +0.0024 | -0.0037 | -0.0060 | +0.0024 |
| aki_24h | size_matched | logreg vs mlp | P1 vs P4 | +0.0024 | -0.0014 | -0.0037 | +0.0024 |
| aki_24h | size_matched | logreg vs mlp | P2 vs P3 | -0.0037 | +0.0074 | +0.0111 | +0.0024 |
| aki_24h | size_matched | logreg vs mlp | P2 vs P5 | -0.0037 | +0.0016 | +0.0052 | +0.0024 |
| aki_24h | size_matched | logreg vs mlp | P2 vs P7 | -0.0037 | +0.0059 | +0.0095 | +0.0024 |
| aki_24h | size_matched | logreg vs mlp | P3 vs P4 | +0.0074 | -0.0014 | -0.0088 | +0.0024 |
| aki_24h | size_matched | logreg vs mlp | P4 vs P5 | -0.0014 | +0.0016 | +0.0029 | +0.0024 |
| aki_24h | size_matched | logreg vs mlp | P4 vs P7 | -0.0014 | +0.0059 | +0.0072 | +0.0024 |
| vasopressor_24h | size_matched | logreg vs mlp | P1 vs P4 | -0.0061 | +0.0017 | +0.0077 | -0.0061 |
| vasopressor_24h | size_matched | logreg vs mlp | P2 vs P4 | -0.0050 | +0.0017 | +0.0067 | -0.0061 |
| vasopressor_24h | size_matched | logreg vs mlp | P3 vs P4 | -0.0059 | +0.0017 | +0.0075 | -0.0061 |
| vasopressor_24h | size_matched | logreg vs mlp | P4 vs P5 | +0.0017 | -0.0029 | -0.0046 | -0.0061 |
| vasopressor_24h | size_matched | logreg vs mlp | P4 vs P7 | +0.0017 | -0.0073 | -0.0090 | -0.0061 |
