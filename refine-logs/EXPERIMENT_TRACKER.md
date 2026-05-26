# Experiment Tracker

| Run ID | Milestone | Purpose | System / Variant | Cohort | Task | Seed | Metrics | Priority | Status | Notes |
|--------|-----------|---------|------------------|--------|------|------|---------|----------|--------|-------|
| R000 | M0 sanity | pipeline + metric correctness | LogReg / XGBoost / GRU-D | default 5k stays | AKI 24h | 0 | AUROC, deterministic hash | MUST | TODO | gate: AUROC>0.6 each model |
| R001–R009 | M1 pilot | gate decision for M2 | 3 models × 3 perturbations (P1, P2, P5) × 3 seeds | 5k stays each | AKI 24h | 0,1,2 | AUROC, Var ratio, partial PRRR | MUST | TODO | gate: ratio>0.5 OR PRRR>0.05 |
| R010–R072 | M2 main MIMIC | B1 + B2 (AKI) | 3 models × 7 perturbations × 3 seeds | full | AKI 24h | 0,1,2 | AUROC, AUPRC, ECE, Brier | MUST | TODO | full grid AKI MIMIC |
| R073–R135 | M2 main MIMIC | B1 + B2 (vasopressor) | 3 models × 7 perturbations × 3 seeds | full | vasopressor 24h | 0,1,2 | AUROC, AUPRC, ECE, Brier | MUST | TODO | full grid vasopressor MIMIC |
| R136–R198 | M3 decisions | B3 size-matched (AKI) | 3 models × 7 perturbations × 3 seeds | size-matched to min N | AKI 24h | 0,1,2 | AUROC, Var ratio, PRRR | MUST | TODO | downsample seed 42 |
| R199–R261 | M3 decisions | B3 size-matched (vasopressor) | 3 models × 7 perturbations × 3 seeds | size-matched | vasopressor 24h | 0,1,2 | AUROC, Var ratio, PRRR | MUST | TODO | — |
| (eval) | M3 decisions | B5 LOPO + ε sweep | uses cached predictions | — | both | — | PRRR_LOPO range, ε sensitivity | MUST | TODO | zero extra training |
| R262–R324 | M4 cross-site | B5 eICU replication | 3 models × 7 perturbations × 3 seeds | full | AKI 24h on eICU | 0,1,2 | AUROC, Var ratio, PRRR | MUST | TODO | per-site reporting |
| R325+ | M5 polish (appendix) | Stress tier on AKI MIMIC | 3 models × 5 stress perturbations × 3 seeds | full | AKI 24h | 0,1,2 | AUROC, PRRR | NICE | TODO | appendix only |
| R400+ | M5 polish (appendix) | extra tasks demo | 3 models × 7 perturbations × 3 seeds | full | transfusion 24h, mortality 48h | 0,1,2 | AUROC, PRRR | NICE | TODO | appendix only |
| R500+ | M5 polish (appendix) | TimeTransformer demo | 1 model × 7 perturbations × 3 seeds | full | AKI 24h | 0,1,2 | AUROC | NICE | TODO | appendix only |

**Status legend**: TODO / RUNNING / DONE / FAILED (notes column captures failure reason).

**Compute summary** (must-run only):
- M0: ~1 GPU-h
- M1: ~2 GPU-h
- M2: ~25 GPU-h (126 fits, 12 min avg)
- M3: ~25 GPU-h (126 size-matched fits)
- M3 eval: ~0 GPU-h (cached)
- M4: ~13 GPU-h (63 fits)
- **Total must-run**: ~66 GPU-h
- M5 polish: ~10 GPU-h (NICE-TO-HAVE)

**Pre-registered freeze items** (do not modify after M0 finishes):
- Perturbation set: P1–P7 with provenance citations.
- PRRR formula + ε = 1e-3.
- 3 model families with frozen hyperparameters.
- Task definitions: KDIGO AKI stage 2+ within 24h; norepi-equivalent vasopressor onset within 24h.
- Seeds: {0, 1, 2}.
- 70/15/15 subject-level split.

**Decision gates that can stop the project**:
- M0 fail (AUROC < 0.6 on default cohort) → debug pipeline before any other work.
- M1 fail (ratio < 0.3 AND PRRR < 0.02) → method may be too weak to detect on 5k subset; consider increasing pilot N to 20k before committing to M2.
- M2 complete with H1 supported on at least one task → continue M3 routinely.
- M2 complete with H1 not supported on either task → pivot paper to stability-audit framing; M3 still runs to confirm null finding.
