# Stage 3 Deploy Handoff

Stage 2 (implementation) has produced a tested, runnable audit harness — but **Stage 3 (running the experiments)** requires public PhysioNet data that is not yet on this machine.

## What needs to happen before Stage 3 can start

### 1. PhysioNet credentialed access (1–2 weeks)
- **MIMIC-IV v2.2** — https://physionet.org/content/mimiciv/2.2/
- **MIMIC-IV-Note v2.1** — https://physionet.org/content/mimic-iv-note/2.1/ (only used for appendix demos)
- **eICU-CRD v2.0** — https://physionet.org/content/eicu-crd/

Each requires:
- a registered PhysioNet account with affiliation,
- completed CITI Data or Specimens Only Research training (free, ~6 hours),
- a signed Data Use Agreement.

Once approved, sign in to PhysioNet and download via `wget` / `aws s3 cp` (instructions on each dataset page).

### 2. MEDS-format conversion (~2 days)
After raw downloads, convert to MEDS schema using the public MEDS-DEV conversion tooling. Once converted, plug the path into `conf/data.toml` (to be created at Stage 3 start).

### 3. Update `src/tasks/`
The current `src/tasks/` directory is a placeholder. Stage 3 needs:
- `src/tasks/aki_24h.py` — KDIGO stage 2+ label generator from creatinine + urine output.
- `src/tasks/vasopressor_24h.py` — norepi-equivalent vasopressor onset label generator.
- `src/tasks/feature_extract.py` — common feature spec for LogReg/XGBoost (summary stats over labs/vitals) + the time-series tensor for GRU-D.

These are conventional MIMIC-IV preprocessing steps. Reference implementations exist in MIMIC code repository and EHRSHOT.

## What is already ready

- ✅ Cohort Perturbation Library DSL (`src/cpl/`) + frozen P1–P7 spec (`conf/perturbations_v1.toml`).
- ✅ PRRR + variance decomposition + LOPO + dual-null harness (`src/rsap/`) — 25 passing unit tests.
- ✅ 3 frozen model wrappers (`src/models/{logreg,xgb,grud}.py`) with frozen hyperparameters.
- ✅ CLI orchestrator (`cpl compute`, `cpl list-perturbations`).
- ✅ Synthetic demo proving the full pipeline end-to-end (`scripts/synthetic_demo.py`).
- ✅ Pre-registered hypotheses + ε + seed set + primary metric (frozen in `EXPERIMENT_PLAN.md`).
- ✅ Run order with decision gates (`refine-logs/EXPERIMENT_TRACKER.md`).

## Run order once data lands

| Milestone | Goal | Runs | Decision Gate | Cost |
|-----------|------|------|---------------|------|
| **M0 sanity** | Pipeline + metric correctness on real data | R000 (5k MIMIC stays × AKI × default × 3 models × 1 seed) | each model AUROC > 0.6; cohort hashes deterministic | ~1 GPU-h |
| **M1 pilot** | Gate decision for M2 | R001–R009 (5k stays × 3 perts × 3 models × 3 seeds) | Var_pert/Var_seed > 0.5 OR PRRR > 0.05 → proceed; else increase pilot N to 20k | ~2 GPU-h |
| **M2 main MIMIC** | Full grid B1+B2 | R010–R135 (2 tasks × 7 perts × 3 models × 3 seeds = 126 fits) | run all 126 regardless | ~25 GPU-h |
| **M3 decisions** | B3 size-matched + B5 LOPO + ε sweep | R136–R261 + cached evaluations | all decision criteria computed with bootstrap CIs | ~25 GPU-h |
| **M4 cross-site** | B5 eICU AKI replication | R262–R324 (1 task × 7 perts × 3 models × 3 seeds = 63 fits) | per-site reporting honest | ~13 GPU-h |
| **M5 polish** | Appendix demos | optional | optional | ~10 GPU-h |

**Total must-run**: ~66 GPU-h (well within 200 GPU-h budget).

## Hand-off to /auto-review-loop

Once M2 results are in:
```
/auto-review-loop "Cohort Perturbation Audits — initial MIMIC results, see results/full_run/" — difficulty: medium
```

The auto-review loop will:
1. Send the initial results to GPT-5.4 xhigh for senior-reviewer-level critique.
2. Implement fixes (additional ablations, paper framing tweaks, robustness checks).
3. Re-deploy any new experiments.
4. Iterate until reviewer score ≥ 6/10 or 4 rounds reached.

Output: `review-stage/AUTO_REVIEW.md` with full review history.

## Hand-off to /paper-writing (Workflow 3, optional)

Once auto-review passes, generate `NARRATIVE_REPORT.md` (Stage 5 of /research-pipeline) and invoke:
```
/paper-writing "NARRATIVE_REPORT.md" — venue: MLHC
```
