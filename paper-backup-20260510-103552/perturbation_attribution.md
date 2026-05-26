# Perturbation Attribution

For each task × perturbation p, we report:
- **mean_delta**: average over models of `AUROC_avg(m; p) - AUROC_avg(m; default)`
- **ratio_with_p**: H1 variance ratio including this p
- **ratio_without_p**: H1 variance ratio with p removed (LOPO)
- **ratio_drop_when_removed**: how much p contributes to the headline ratio

A perturbation with a large `ratio_drop_when_removed` is load-bearing.

## Scope: raw

### aki_24h

| Perturbation | mean Δ AUROC | max drop | max gain | Ratio w/ | Ratio w/o | Drop |
|---|---|---|---|---|---|---|
| P2 🔥 | -0.0138 | -0.0149 | -0.0117 | 2.34 | 1.69 | +0.65 |
| P4 | -0.0143 | -0.0292 | -0.0036 | 2.34 | 2.24 | +0.10 |
| P5 | +0.0065 | +0.0052 | +0.0084 | 2.34 | 2.31 | +0.02 |
| P7 | +0.0084 | +0.0057 | +0.0111 | 2.34 | 2.39 | -0.05 |
| P6 | +0.0075 | +0.0048 | +0.0107 | 2.34 | 2.51 | -0.18 |
| P3 | +0.0040 | +0.0022 | +0.0062 | 2.34 | 2.61 | -0.27 |
| P1 | +0.0000 | +0.0000 | +0.0000 | 2.34 | 2.62 | -0.28 |

### vasopressor_24h

| Perturbation | mean Δ AUROC | max drop | max gain | Ratio w/ | Ratio w/o | Drop |
|---|---|---|---|---|---|---|
| P4 🔥 | -0.0170 | -0.0261 | -0.0060 | 10.27 | 3.33 | +6.94 |
| P7 🔥 | +0.0031 | +0.0027 | +0.0035 | 10.27 | 9.43 | +0.84 |
| P5 | -0.0009 | -0.0011 | -0.0005 | 10.27 | 10.75 | -0.48 |
| P3 | +0.0015 | +0.0013 | +0.0019 | 10.27 | 10.77 | -0.51 |
| P1 | +0.0000 | +0.0000 | +0.0000 | 10.27 | 12.90 | -2.63 |
| P2 | -0.0093 | -0.0098 | -0.0086 | 10.27 | 16.36 | -6.09 |


## Scope: size_matched

### aki_24h

| Perturbation | mean Δ AUROC | max drop | max gain | Ratio w/ | Ratio w/o | Drop |
|---|---|---|---|---|---|---|
| P7 | +0.0243 | +0.0231 | +0.0266 | 1.07 | 0.87 | +0.20 |
| P3 | +0.0214 | +0.0189 | +0.0240 | 1.07 | 0.97 | +0.10 |
| P6 | +0.0223 | +0.0199 | +0.0244 | 1.07 | 0.98 | +0.09 |
| P5 | +0.0050 | +0.0005 | +0.0132 | 1.07 | 1.02 | +0.05 |
| P1 | +0.0000 | +0.0000 | +0.0000 | 1.07 | 1.08 | -0.01 |
| P2 | +0.0094 | +0.0057 | +0.0117 | 1.07 | 1.26 | -0.19 |
| P4 | +0.0136 | +0.0094 | +0.0183 | 1.07 | 1.38 | -0.31 |

### vasopressor_24h

| Perturbation | mean Δ AUROC | max drop | max gain | Ratio w/ | Ratio w/o | Drop |
|---|---|---|---|---|---|---|
| P7 🔥 | +0.0151 | +0.0099 | +0.0183 | 2.89 | 2.35 | +0.53 |
| P5 | +0.0154 | +0.0081 | +0.0206 | 2.89 | 2.46 | +0.42 |
| P4 | +0.0019 | -0.0056 | +0.0095 | 2.89 | 2.80 | +0.08 |
| P1 | +0.0000 | +0.0000 | +0.0000 | 2.89 | 2.96 | -0.07 |
| P3 | +0.0103 | +0.0062 | +0.0125 | 2.89 | 3.18 | -0.29 |
| P2 | -0.0017 | -0.0058 | +0.0008 | 2.89 | 4.06 | -1.18 |


## Reading the attribution

- 🔥 marks perturbations whose removal drops the variance ratio by more than 0.5 — the `load-bearing` ones.
- A robust audit result has *no single perturbation* with extreme drop. If one perturbation marked 🔥 emerges, the paper must report it explicitly.
