# Research Idea Report

**Direction**: 공개된 EHR 데이터셋으로 할수있는 Internal Medicine AI
**Generated**: 2026-04-27
**Pipeline**: research-lit → idea-creator (GPT-5.4 xhigh) → devil's advocate
**Ideas evaluated**: 10 generated → 10 passed prompt-time filters → 0 piloted (no PhysioNet credential yet) → 1 recommended

## Executive Summary

Selected **"Cohort Perturbation Audits for EHR Benchmarks"** (Idea 2) as the recommended project: the headline question — *"How much do leaderboard rankings on public EHR tasks change under small, clinically reasonable cohort-definition edits?"* — produces a publishable artifact whether the answer is "ranks flip" (benchmark-fragility paper) or "ranks hold" (rare positive stability audit). It directly closes wiki-gap **G5** and partially closes **G2**. Single-student, ~25–40 GPU-hours total, 4-month timeline plausible. No private data required.

## Landscape Summary

The 2026 EHR-AI landscape has two layers:
1. **Saturated**: in-hospital mortality / sepsis / readmission / ICD coding on MIMIC-III/IV with internal AUROC. Hundreds of papers, weak external validity, marginal headline numbers.
2. **Active and contested**: foundation-model lineage (BEHRT → Med-BERT → next-visit autoregressive Razavian 2025) is pivoting from "bigger pretraining" to "honest evaluation" after the Tadigotla 2026-01 critical review explicitly enumerated missing axes (calibration, fairness, cohort-sensitivity, deployment-readiness). CURA 2026-04 just opened the calibration thread; nobody has formalized cohort-sensitivity as a benchmark object.

The white space is structurally clear: **evaluation protocols, audits, and benchmarks** for public-EHR ML — not bigger models. Public PhysioNet datasets (MIMIC-IV, eICU-CRD, HiRID, AmsterdamUMCdb, MIMIC-IV-Note) are exactly sufficient for this class of work without any private-data dependency.

See `LITERATURE_REPORT.md` for the full survey.

## Recommended Idea

### 🏆 Idea 2: Cohort Perturbation Audits for EHR Benchmarks — RECOMMENDED

- **Hypothesis**: Ranking instability from small, clinically reasonable cohort-definition perturbations is larger than the performance deltas attributed to architecture choices on many public EHR tasks.
- **Public datasets**: MIMIC-IV v2.2 (primary), eICU-CRD v2.0 (replication). Tasks: 24h AKI stage 2+, 24h transfusion proxy, 24h acute deterioration / vasopressor onset.
- **Minimum viable experiment** (≤ 2 GPU-hours): on 5k MIMIC stays, run 3 model families (logreg, GBDT, GRU) × 3 cohort definitions (first-stay-only vs all-stays; min-LOS 12h vs 24h; CKD-included vs excluded) on one task. Measure rank changes.
- **Full experiment**: 12–15 cohort perturbations × 4 tasks × 4 models × 3 seeds. Endpoints: Kendall tau between default and perturbed leaderboards, fraction of rank flips, between-perturbation variance vs between-seed variance.
- **Pre-registered hypotheses** (committed before runs):
  - H1: For ≥1 task, Kendall τ between default and perturbed leaderboards is < 0.8 within the minimal-perturbation set.
  - H2: For ≥1 task, between-perturbation variance > between-seed variance.
  - H3: ≥1 model pair reverses rank in ≥20% of minimal plausible perturbations.
  - H4: Cohort-induced variance > the claimed gain of ≥1 "better" architecture over a simpler baseline on the same task.
  - H5: Sign of fragility replicates on ≥1 task in eICU.
- **Headline (positive)**: rank-spaghetti plot of model rank across 12–15 perturbations, with obvious line crossings → "benchmark fragility is real."
- **Headline (null/negative)**: nearly flat ranks → "this benchmark family is unusually stable, trust it" — still publishable as audit.
- **Novelty**: 8/10 — closest is Tadigotla 2026 critical review (verbal critique, no benchmark) and TableShift (predefined shifts, generic tabular). No prior work converts cohort-sensitivity into a measurable benchmark object on public EHR.
- **Feasibility**: LOW risk on data (MIMIC-IV+eICU, both PhysioNet credentialed). Compute: 25–40 GPU-hours. Implementation: standard scikit-learn / GBDT / small GRU pipelines + a perturbation library; 4–6 weeks of focused engineering.
- **Risk**: LOW.
- **Contribution type**: Benchmark + diagnostic.
- **GPU-hour estimate**: 25–40 (full).
- **Why a top-venue reviewer would care**: If small cohort changes flip leaderboard winners, many claimed architectural improvements are not scientifically stable — major implication for how the community runs evaluations. If rankings hold, the paper *strengthens* trust in public EHR benchmarks (also publishable at MLHC/CHIL/ML4H/JAMIA-AI).
- **Closest existing work + concrete differentiation**:
  - Tadigotla 2026-01 (`paper:tadigotla2026_translational_gaps_graph`) — verbal critique only, not a measurement protocol.
  - EHRSHOT 2023 (`paper:wornow2023_ehrshot_ehr_benchmark`) — fixes a single cohort, no perturbation.
  - TableShift 2023 (workshop) — predefined distribution shifts, generic tabular, not clinically motivated EHR cohort edits.
  - MIMIC-Sepsis 2025-10 (`paper:huang2025_mimicsepsis_curated_benchmark`) — single curated cohort, no sensitivity.
  - Differentiation: explicit *clinically justified* perturbation taxonomy + rank-stability as the endpoint + reusable perturbation library.
- **Likely strongest reviewer objection**: "You can manufacture instability with arbitrary inclusion/exclusion tweaks" → counter: pre-register a small "minimal plausible perturbation" family (informed by published guideline-driven inclusion rules) separately from stress tests.
- **Failure-mode kill-shot**: only one task shows mild noisy flips, most clinically plausible perturbations leave results unchanged, only obviously extreme perturbations matter. Mitigation: pre-register endpoints around rank stability (not mean AUROC), separate minimal-plausible from stress perturbations.
- **Why we should do this**: best risk-adjusted publishable-regardless-of-outcome project for a single PhD student in 4 months on pure public data, and the perturbation library is a reusable artifact for future students.

### Backup Idea — Idea 1: New-Onset or Repeat? (leakage-aware benchmark)
Strong scientific question, near-tied with #2. The kill-shot ("ranks barely move and the effect is task-specific") is MEDIUM likelihood; deferred to backup because labeling debates increase reviewer attack surface and a 2026 follow-up to Razavian 2025 could scoop part of the contribution. Keep as Plan B if Idea 2 hits an unforeseen blocker.

## All 10 Ideas (full list)

| # | Title | Type | Risk | GPU-h | Status |
|---|-------|------|------|-------|--------|
| 1 | New-Onset or Repeat? leakage-aware benchmark | Benchmark+Diagnostic | LOW | 60–80 | BACKUP |
| **2** | **Cohort Perturbation Audits** | **Benchmark+Diagnostic** | **LOW** | **25–40** | **🏆 RECOMMENDED** |
| 3 | External Failure Fingerprints | Diagnostic+Empirical | MEDIUM | 70–100 | Strong but riskier |
| 4 | Thresholds Matter (decision-curve re-rank) | Empirical+Diagnostic | LOW | 35–50 | Strong, narrower scope |
| 5 | Who Gets Calibrated? (subgroup reliability) | Empirical+Diagnostic | MEDIUM | 45–60 | Good, depends on subgroup support |
| 6 | Notes Help Where Codes Cannot | Empirical+light-method | MEDIUM | 50–70 | Solid 2nd paper |
| 7 | Timestamp-Safe Notes (leakage protocol) | Diagnostic+Benchmark | LOW | 15–25 | Cheap, narrow |
| 8 | Missingness Is the Model | Diagnostic+Empirical | LOW | 20–30 | Good |
| 9 | Conformal Abstention for Safer EHR | New-method+Empirical | MEDIUM | 10–20 | Cheapest method paper |
| 10 | Guideline-Grounded EHR Reasoning Traces | Benchmark+Diagnostic | HIGH | 10–15 | Highest upside / highest risk |

(Full per-idea card per the original GPT-5.4 brainstorm with hypothesis / dataset / pilot / full / contribution / risk / why-we-care / closest / objection — preserved in `.aris/traces/idea-creator/20260427_run01/`.)

## Pilot Experiment Results

| Idea | Status | Reason |
|------|--------|--------|
| All | **SKIPPED — needs manual pilot** | PhysioNet credential not yet on this machine; MIMIC/eICU not downloaded. Pilots flagged as Phase-2 prerequisite. |

> ⚠️ **Pilot prerequisite**: Before Stage 2 implementation, the user (or this agent on user's behalf) must apply for and load PhysioNet credentialed access to MIMIC-IV v2.2 and eICU-CRD v2.0. Estimated turnaround: 1-2 weeks (CITI training + DUA review). Until then, Stage 2 is *implementation against the schema/spec only*, and Stage 3 deploy waits.

## Suggested Execution Order

1. **Apply for PhysioNet credentialed access** to MIMIC-IV v2.2 and eICU-CRD v2.0 (parallel to Stage 2 work).
2. **Stage 2 implementation** of Idea 2:
   - Perturbation library (Python, declarative): cohort filters + serialization + provenance hashing.
   - 3 model families wired against MEDS-format inputs: logreg / GBDT / small GRU-D.
   - 4 task definitions with pre-registered labels: 24h AKI stage 2+, 24h transfusion proxy, 24h vasopressor onset, 48h ICU mortality.
   - Evaluation harness: AUROC, AUPRC, ECE, Kendall τ between leaderboards, between-seed vs between-perturbation variance.
3. **Pilot** (≤ 2 GPU-hours): 5k MIMIC stays × 1 task × 3 perturbations × 3 models. Confirm pipeline, smoke-test rank metrics.
4. **Full run**: scale to 12–15 perturbations × 4 tasks × 4 models × 3 seeds (~30 GPU-hours).
5. **External replication on eICU** (third tier): repeat best/worst perturbations on eICU.
6. **Hand off to Workflow 2** (`/auto-review-loop`) once initial results are in.

## Next Steps

- [x] Phase 1 literature survey (15 papers ingested to wiki).
- [x] Phase 2 idea generation (10 ideas, ranked).
- [x] Phase 4 devil's advocate review on top-3.
- [ ] Phase 4.5 method refinement (`/research-refine-pipeline`) on Idea 2 — *next phase per pipeline*.
- [ ] Stage 2 implementation — gated on PhysioNet credential.
- [ ] Stage 3 deploy + Stage 4 auto-review-loop.
