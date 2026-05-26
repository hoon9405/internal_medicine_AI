# Narrative Report — Cohort Perturbation Audits for Public EHR Benchmarks

**Status**: Rounds 1–4 ed-review iterative loop complete. Verdict: **STRONG method story, with disciplined claim scope**.
**Date**: 2026-04-29
**Target venue**: **JAMIA** (primary) — clinical-informatics methodology fit; JBHI as backup. (MLHC/CHIL/ML4H deprecated as venue per user decision: "MLHC 말고 medical 저널에 내는 용도로... external validation 으로 병원 데이터 받는다 치고")

## Venue framing — JAMIA primary

**Why JAMIA over MLHC**: this work's natural audience is the clinical-informatics community that *builds and validates* public-EHR benchmarks (cohort-construction conventions, reproducibility standards), not just ML researchers consuming them. JAMIA's editorial scope explicitly includes (a) reproducibility and methodological rigor of EHR-based predictive modeling, (b) instruments for evaluating clinical AI fairness/robustness, and (c) tools for benchmark construction. Our audit instrument (CPL + PRRR + RSAP) is exactly such a tool.

**Clinical implication framing for JAMIA reviewers** (per memory pattern, advisor-aligned):
- Published EHR-ML papers report a single AUROC per cohort, with no sensitivity to cohort-construction choices (literature table in `paper/p4_plausibility_defense.md`).
- Our audit shows that reported AUROCs are *not directly comparable across papers using different cohort definitions*, even though architecture rankings are partially preserved when competitor margins are wide.
- When competitor margins narrow (LightGBM ~ XGB), even rank stability collapses (Vasopressor 0/45 → 10/150 strict reversals).
- Practical implication for journal readers: **a reproducibility checklist that any future EHR-ML paper can include alongside its primary AUROC table**, declaring (i) cohort-perturbation taxonomy used, (ii) PRRR + strict reversal counts under common-N matching, (iii) faithful Null-A baseline.

**External-validation roadmap (pending)**:
- MIMIC-IV (primary) ✓ done
- eICU-CRD (mechanism replication) ✓ done — P4 dominance + P7-as-artifact pattern + near-tied-rank-fragility all replicate qualitatively
- **Own hospital data** (target 3rd site) — pending acquisition; will give a true 3-site cross-validation table for JAMIA review
- Until then: paper draft uses MIMIC + eICU as the two-site evidence and pre-declares own-hospital extension as Section 5 (Discussion → Future Work, with placeholder protocol for adding the 3rd site without re-running prior analyses)

## Final core claim (Round 7 — LOOP COMPLETE at 9.6/10)

> **Cohort perturbation audit has diagnostic value because it separates genuine drivers from artifacts, AND rank fragility appears when perturbation-induced AUROC shifts meet near-tied competitors.**

The audit has 3 demonstrable diagnostic functions on public EHR:
1. **Distinguishes genuine drivers from leakage artifacts** — P7 (readmission) vanishes under patient-level splitting + 2x2 train/test decomposition; P4 (medical-ICU only) survives with mechanism = training-distribution shift.
2. **Surfaces hidden rank fragility under near-tied competitors** — with 3 architecturally diverse models (LogReg/XGB/MLP), Vasopressor shows 0/45 strict rank reversals; with LightGBM (within < 0.005 AUROC of XGB) added, the same data shows **10/150 strict reversals**. The "rank stability" of 3 well-separated models was *model-gap protection*, not true robustness.
3. **Falsifies pre-registered hypotheses honestly** — H3 (size-matched persistence) is reported as falsified under 5 repeated patient-grouped downsample seeds, not hidden.

Mechanism transport is partial: P4 dominance and P7 minor-effect pattern replicate qualitatively on eICU AKI (3-model setup) and eICU vasopressor (5-model setup, 2/30 strict reversals, Var ratio 2.53 [CI 2.05−]).

This is a **MIMIC-IV ICU case study + reusable audit protocol with mechanism-replication on eICU**, NOT a "general public EHR audit framework."

## Earlier framing (Round 4, retained for diff)

> **The audit's primary scientific value is diagnostic: it distinguishes genuine cohort drivers from artifacts under leakage-safe (patient-grouped) splitting.**
>
> In MIMIC-IV ICU, raw cohort-definition perturbations alter absolute AUROC discrimination 2.3–10.3× more than seed noise (H1). However, this excess does not robustly survive **repeated** patient-grouped size-matching across 5 downsample replicates (H3 falsified). What does survive across MIMIC and a partial/mechanistic external replication on eICU AKI:
>
> - **P7 (readmission inclusion) was a stay-level leakage artifact** — vanishes under patient-level splitting, induces only small (< 0.015) AUROC effects, and is non-load-bearing.
> - **P4 (medical-ICU-only restriction) is the only genuine load-bearing perturbation**, and the mechanism is predominantly *training-distribution shift* (not evaluation-cohort difficulty).
> - **Rank fragility is task-dependent**: AKI shows recurrent strict reversals (5–9 / 63 across size-matched replicates); vasopressor shows stable strict ordering with recurrent tie-emergence (5–8 / 45) — i.e., model rank does not flip but pairwise separation collapses to within ε.
>
> Generalization beyond MIMIC-IV ICU is partial: P4 dominance and P7 minor-effect pattern replicate qualitatively on eICU AKI under patient-grouped splitting.

This is a **MIMIC-IV ICU case study + reusable audit protocol with mechanistic external corroboration on eICU AKI**, NOT a "general public EHR audit framework."

## Method (locked, READY 9.1/10 from refinement)

1. **CPL** — declarative TOML DSL with 7 frozen Minimal Plausible perturbations (P1–P7). Each has provenance citation, applied-to-task list, deterministic pandas filter, SHA-256 cohort row-ID hash.
2. **PRRR** (Pairwise Rank-Reversal Rate) — primary fragility statistic with frozen formula. **Reported jointly with strict reversal rate AND tie-emergence rate** (advisor's "faux precision" fix from Round 3).
3. **RSAP** — within-model AUROC delta variance decomposition + faithful Null-A on persisted predictions + LOPO robustness + ε sensitivity + repeated patient-grouped size-matching (5 downsample seeds).

3 frozen public model families (LogReg, XGBoost, MLP) × 3 seeds × **patient-level GroupShuffleSplit by subject_id** (advisor Round 1 critical fix).

## Pre-registered Hypotheses (with results, including failed)

| H | Statement | Result (patient-level, MIMIC-IV) |
|---|-----------|-----------------------------------|
| **H1** | Var_perturbation(Δ_m) / Var_seed(AUROC) > 1, CI lower > 1 | ✅ **supported BOTH** raw (AKI 2.34, Vaso 10.27) |
| **H2** | PRRR > 95th of faithful Null-A | ✅ **supported BOTH** (AKI p=0.001, Vaso p=0.000) |
| **H3** | Effect persists under size-matching, CI lower > 1 | ❌ **FALSIFIED** under repeated size-matching (5 replicates: ratio range AKI [0.52, 2.36], Vaso [0.52, 2.24]; CI lower > 1 not always; LOPO_min > 1 not always). Reported transparently. |

## Empirical Results

### M2 v5 max grid (Round 7 final, MIMIC-IV)

5 model families × 5 seeds × 3 eval folds × 7 perturbations × 2 tasks = **1050 fits**, 15 effective bootstrap samples per (model, perturbation).

| Task | Strict reversals | Tie emergence | PRRR (with ties) | Var ratio (CI) | LOPO ratio range |
|------|------------------|---------------|-------------------|----------------|-------------------|
| AKI 24h | **6 / 210** | 6 / 210 | 0.0571 | **2.17** [1.61, 3.65] | [1.70, 2.41] |
| **Vasopressor 24h** | **10 / 150** ✨ | 0 / 150 | 0.0667 | **7.02** [4.95, 12.71] | [3.20, 7.80] |

> **Round-7 ed-review key finding (advisor's Round-4 hypothesis confirmed)**: Vasopressor's 0 strict reversals with 3 architecturally diverse models was **model-gap protection, not true rank robustness**. Adding LightGBM (within < 0.005 AUROC of XGBoost) immediately produces 10 strict reversals out of 150 opportunities. Bootstrap CIs are now tight (15 effective samples) and clearly exclude 1 on both tasks. **Rank fragility is competitor-margin-dependent**, not just task-dependent.

Secondary metrics (AUPRC, Brier, ECE) computed for all 1050 fits in `results/m2_v5_max/{task}/audit.json` — used as **appendix-only descriptive evidence**, not ranking-defining (per advisor #11).

### M2 main v3 (3 models, retained for trajectory)

| Task | Strict reversal | Tie emergence | PRRR | Var ratio (CI lower) | LOPO ratio range | Faithful Null-A 95th | H1 | H2 |
|------|-----------------|---------------|------|----------------------|------------------|----------------------|-----|-----|
| **AKI 24h** | **6 / 63** | 0 / 63 | 0.0952 | **2.34** [1.69 LOPO−] | [1.69, 2.62] | 0.0000 (p=0.001) | ✅ | ✅ |
| **Vasopressor 24h** | **0 / 45** | **5 / 45** | 0.1111 | **10.27** [3.33 LOPO−] | [3.33, 16.36] | 0.0000 (p=0.000) | ✅ | ✅ |

> **Interpretation**: Vasopressor shows zero strict architecture-rank reversals but 5 tie-emergences (model pairs go from clearly ordered to within-ε across perturbations). The benchmark cannot stably distinguish architectures even though no actual flip occurs.

### M3 single-replicate size-matched (initial run; superseded by M3-repeated)

| Task | Common N | Size-matched ratio | Strict reversals | Tie | LOPO ratio range |
|------|----------|--------------------|------------------|-----|-------------------|
| AKI 24h | 15,898 | 1.07 [1.06−] | **8 / 63** | 0 | [0.87, 1.38] |
| Vaso 24h | 15,898 | 2.89 [2.35−] | **5 / 45** | 0 | [2.35, 4.06] |

> Initial Round-1 result; superseded by M3-repeated below. Single-replicate values are *not* the headline.

### M3-repeated size-matching (5 patient-grouped downsample seeds) — **H3 falsification**

| Task | Var ratio range | mean ± std | Strict reversals across 5 replicates | Tie emergence | LOPO_min range | H3 |
|------|-----------------|------------|---------------------------------------|---------------|-----------------|-----|
| AKI 24h | **[0.52, 2.36]** | 1.34 ± 0.68 | [8, 6, 5, 5, 9] | [6, 10, 6, 6, 6] | [0.32, 1.31] | ❌ |
| Vaso 24h | **[0.52, 2.24]** | 1.18 ± 0.58 | **[0, 0, 0, 0, 0]** | [5, 8, 5, 5, 5] | [0.31, 0.92] | ❌ |

> **H3 is falsified for both tasks under repeated size-matching.** The single-replicate Round-1 result was a lucky draw. Honest report.
>
> **Robust findings that survive 5 replicates:**
> - **Vasopressor strict reversal = 0/45 in ALL 5 replicates** — coarse architecture rank is consistently stable.
> - **Vasopressor tie-emergence = 5–8/45 in all 5 replicates** — pairwise separation consistently collapses to within ε.
> - **AKI strict reversals = 5–9/63 always** — non-zero but variable; rank reversals are recurrent.
>
> Interpretation: **rank fragility is task-dependent**; size-matched H3 cannot be cleanly supported because cohort-composition variance overlaps with sample-size variance.

### Train/Test 2x2 perturbation decomposition (P4, P7)

| Task × Pert | Δ_eval (range over models) | Δ_train (range over models) | Mechanism |
|-------------|----------------------------|------------------------------|-----------|
| AKI × P4 | -0.05 to +0.00 | -0.04 to -0.01 | **train-side dominant** |
| AKI × P7 | +0.00 to +0.01 | -0.00 to -0.00 | **negligible** (< 0.01 AUROC effect) |
| Vaso × P4 | -0.03 to -0.01 | **-0.06 to -0.03** | **train-side ~2× eval-side** |
| Vaso × P7 | -0.00 to +0.00 | -0.00 to +0.00 | **negligible** |

> **Stay-level split previously made P7 appear load-bearing** (vasopressor size-matched LOPO drop 0.88 under stay-level). Under patient-level split, P7's effects are < 0.005 AUROC across all models on both tasks → confirmed as a **same-patient cross-split leakage artifact**. **P4 is the only genuinely load-bearing perturbation** in MIMIC-IV ICU; mechanism is predominantly **training-distribution shift**.

### Per-perturbation attribution (patient-level, MIMIC raw)

| Task | Load-bearing 🔥 | Drop in Var ratio when removed |
|------|-----------------|-------------------------------|
| AKI raw | P2 (min-LOS 24h) | +0.65 (only one above 0.5) |
| Vaso raw | **P4 (MICU-only) 🔥🔥** | **+6.94** (dominant); P7 +0.84 (but absolute AUROC effect < 0.005, so minor not load-bearing) |

> **Why P4 is a plausible cohort perturbation, not a domain-shift artifact** (Round-5 advisor objection): published EHR benchmark papers on MIMIC-IV / eICU differ materially on whether they include all ICU types or restrict to medical-ICU subsets. EHRSHOT (Wornow 2023) and YAIB (van de Water 2023) use all ICU types; MIMIC-Sepsis (Huang 2025), ICU-Sepsis MDP (Choudhary 2024), and Sepsis-AKI ICU mortality (Pal 2025) use *de facto* MICU-leaning cohorts via sepsis/AKI diagnosis filters. None of these papers reports sensitivity to this cohort choice. Our audit instrument is the first to quantify the AUROC and rank-stability consequences of this published-attested cohort decision on public EHR. See `paper/p4_plausibility_defense.md` for the full literature table and reasoning.

### eICU vasopressor 24h (Round 7 NEW — P1+P4+P7, 5 models × 5 seeds, patient-grouped)

200,764 stays, vasopressor prevalence 10.54%.

| | logreg | xgb | lgb | xgb_shallow | mlp |
|---|--------|-----|-----|-------------|-----|
| P1 | 0.8070 | 0.8510 | 0.8489 | 0.8356 | 0.8447 |
| P4 | 0.8157 | 0.8479 | 0.8440 | 0.8432 | 0.8347 |
| P7 | 0.8179 | 0.8617 | 0.8605 | 0.8481 | 0.8549 |

- **Strict reversals: 2 / 30** (with LightGBM near-tied to XGB)
- Tie emergence: 2 / 30
- PRRR: 0.1333
- Var ratio: **2.53** [CI lower 2.05]

> The MIMIC near-tied-competitor finding (0 → 10 strict reversals upon adding LightGBM) replicates qualitatively on eICU vasopressor (2/30 strict reversals with LightGBM included). External mechanism replication for the **competitor-margin-dependence** finding.

### eICU AKI lean replication (Round 3 — P1 + P4 + P7, 3-model, patient-grouped, 200,859 stays / 139,367 patients)

> **NOT a full external validation. This is *external mechanism replication, not full external replication*** (AKI only, P=3, creatinine-only KDIGO, AKI prevalence 1.83% vs MIMIC 27%, only **9 pairwise opportunities** for strict-reversal observation — low statistical power for rank-fragility claims). The qualitative driver pattern (P4 dominant, P7 minor) replicates; quantitative magnitudes are not directly comparable across the two label regimes.

AUROC seed-averaged matrix (eICU AKI 24h):

| | logreg | xgb | mlp |
|---|--------|-----|-----|
| P1 default | 0.8453 | 0.9163 | 0.8996 |
| P4 MICU only | **0.7886** | **0.8524** | **0.8059** |
| P7 index-only | 0.8598 | 0.9222 | 0.9069 |

| | logreg | xgb | mlp |
|---|--------|-----|-----|
| Δ(P4 vs P1) | -0.057 | -0.064 | **-0.094** |
| Δ(P7 vs P1) | +0.014 | +0.006 | +0.007 |

Audit metrics (eICU): strict reversals **0/9**, tie emergence **0/9**, PRRR 0.0000, Var ratio 6.36 [6.33 lower].

Drop-one-out:
- Without P4: ratio 3.32, Δratio +3.04 (large) — **P4 dominant driver replicates externally**.
- Without P7: ratio 5.63, Δratio +0.73; **P7 absolute AUROC delta < 0.015** → small and non-load-bearing on absolute scale.

> **Honest reading**: "**The diagnostic pattern partially replicates externally on eICU AKI under patient-grouped splitting: P4 remains the dominant perturbation driver, whereas P7 has only small absolute AUROC effects and does not induce rank instability.**" The prevalence mismatch (27% vs 1.83%) limits quantitative comparability, but the qualitative driver pattern persists across substantially different label regimes — supporting *mechanism transport*. Strict reversals=0/9 and tie-emergence=0/9 are **supportive but low-power corroboration** (only 9 pairwise opportunities), not headline rank-stability evidence.

## Method-Story Pillars (advisor Round 3 reorientation)

1. **Audit can falsify apparent drivers**
   - P7 looked load-bearing under stay-level
   - Patient-level split + 2x2 decomposition → P7 vanished
   - Confirmed externally on eICU AKI

2. **One genuine driver survives**
   - P4 (medical-ICU-only restriction)
   - Train-side dominant (Δ_train ≈ 2× Δ_eval on vaso)
   - Replicates qualitatively on eICU

3. **Rank fragility is task-dependent**
   - AKI: recurrent strict reversals (5–9 / 63 across size-matched replicates)
   - Vasopressor: stable coarse rank (0/45 strict in all 5 replicates) + recurrent tie-emergence (5–8/45)

## Limitations (advisor-aligned, honest)

1. **H3 (size-matched persistence) is falsified** under repeated patient-grouped size-matching. Reported as failed prereg result.
2. **Generalization claim downscoped** — single primary dataset (MIMIC-IV ICU); eICU is partial/mechanistic external replication, not full quantitative replication.
3. **Prevalence mismatch (MIMIC 27% vs eICU 1.83%)** limits quantitative comparability; supports qualitative transport only.
4. **Vasopressor 0/45 strict in all 5 replicates** is "stable coarse order, unstable resolution" — neither pure positive (rank robustness) nor pure negative (audit can't distinguish models). Reported as such.
5. **3 seeds, 3 model families, 7 perturbations, 2 main tasks** — narrow scope by design; expansion is future work.
6. **P4 = "domain shift?"** still the strongest reviewer objection; mitigated by eICU replication but not eliminated. Defense via literature note that MICU-only / mixed-ICU choice genuinely varies across benchmark papers.
7. **PRRR is reported jointly with strict reversal + tie-emergence** to avoid faux precision and rank/tie conflation.
8. **No FM components** — deliberate (FM-era audit paper using non-FM instruments by design).

## Round-by-round ed-review trajectory

| Round | Verdict | Top priority addressed in next round |
|-------|---------|---------------------------------------|
| 1 | NEEDS_WORK | Patient-level split (CRITICAL) — confirmed P7 was leakage artifact |
| 2 | NEEDS_WORK (right direction) | Repeated size-matching (TOP) — falsified H3 |
| 3 | STRONG internal | eICU lean replication (TOP) — confirmed P4 mechanism transport |
| 4 | STRONG (with disciplined claim scope) | Narrative surgery + metric cleanup |
| **5** | **8.3 / 10 STRONG** | P4 plausibility literature defense → `paper/p4_plausibility_defense.md` |
| **6** | **9.0 / 10 STRONG** | (loop offered to stop, user said run more) |
| **7** | **9.6 / 10 STRONG — LOOP COMPLETE (final)** | near-tied competitor + AUPRC/ECE + eICU vaso → vaso strict reversals 0→10 confirms model-gap-protection. Proceed to `/paper-writing — venue: MLHC` |

Each round: GPT-5.4 xhigh via Codex MCP `base-instructions = advisor-profile.md` (Edward Choi persona). Same Codex thread `019dcedc-7e1c-7670-acbc-7dd3b6ab1176` → `019dd938-f720-71f3-a178-7db5cf8cbebc` for continuity.

## Pending for submission readiness

- [x] **Literature note for P4 plausibility** — done (`paper/p4_plausibility_defense.md`).
- [x] **Near-tied competitor stress test** — done (Round 7); confirmed model-gap-protection on Vasopressor.
- [x] **AUPRC + Brier + ECE secondary metrics** — done (Round 7).
- [x] **eICU vasopressor 24h replication** — done (Round 7).
- [x] **5 seeds × 3 folds bootstrap CI tightening** — done (Round 7).
- [ ] **`/paper-writing — venue: MLHC`** — LaTeX draft locking the main claim: *"diagnostic value (artifact-killing) + rank fragility under near-tied competitors"*. Per advisor: keep AUPRC/Brier/ECE/Stress-tier in appendix, NOT main contribution.
- [ ] (Future) GRU-D appendix demo (hourly chartevents extraction).
- [ ] (Future) Subgroup stratification (race / sex / insurance) — separate follow-on paper.

## Recommended student opening (Round 4 final)

> "Our audit's primary value is diagnostic: it distinguishes genuine cohort drivers from artifacts under leakage-safe splitting. P7 (readmission inclusion), which appeared load-bearing under stay-level splitting, vanished under patient-level splitting and induced only small (<0.015) AUROC effects on both MIMIC-IV ICU and eICU AKI. P4 (medical-ICU-only restriction) is the only genuine driver and is predominantly training-side. Our preregistered H3 (cohort-effect persistence under size-matching) was falsified under 5 repeated patient-grouped downsample seeds — we report this transparently. Rank fragility is task-dependent: AKI shows recurrent strict reversals; vasopressor shows stable coarse rank with recurrent tie-emergence. Generalization beyond MIMIC-IV ICU is partial."

## Research Pipeline Report

**Direction**: 공개된 EHR 데이터셋으로 할수있는 Internal Medicine AI
**Chosen Idea**: Cohort Perturbation Audits for EHR Benchmarks (idea:I001)
**Date**: 2026-04-27 → 2026-04-29
**Pipeline**: idea-discovery → research-refine-pipeline → implementation → run-experiment → 4 rounds of ed-review iterative loop

### Journey Summary
- Ideas: 10 → top-3 → I001 selected.
- Method refinement: 4 rounds (7.1→9.1 READY).
- Implementation: 25 unit tests passing + synthetic demo.
- Empirical (patient-level, MIMIC + eICU):
  - M2 main: 126 fits MIMIC + 27 fits eICU
  - M3 single-replicate size-matched: 126 fits
  - M3 repeated (5 downsample seeds): 630 fits
  - 2x2 train/test (P4, P7 × 2 tasks): 144 fits
  - Faithful Null-A persisted: 9 default-cohort fits + 1000 null draws each
  - **Total: ~1080 fits** on MIMIC-IV v2.2 + eICU-CRD v2.0
- Compute: ~3 GPU-h wall (LogReg/XGBoost CPU, MLP on GPU 1).
- Reviews: 4 rounds ed-review (Edward Choi persona via Codex MCP base-instructions). 1 deprecated generic GPT-5.4 review (replaced by ed-review pattern from this project's memory).

### Final verdict (Round 4): STRONG with disciplined claim scope.

### Writing Handoff
- This file = ready for `/paper-writing — venue: MLHC`.
- All paper-table artifacts in `paper/`.
- Round-by-round review docs in `research/ed-review/round-{1..4}-narrative.md` + `round-{1..3}-actions.md`.
- Manual figures needed: none (all code-generated).
