# Paper Plan (v2 — JAMIA word-budget, post-Round-1 ed-review)

**Title**: Cohort Perturbation Audits for Public-EHR Predictive Benchmarks: A Diagnostic Instrument for Reproducibility on MIMIC-IV and eICU
**One-sentence contribution**: We provide a public, patient-level-split audit instrument that distinguishes genuine cohort drivers from leakage artifacts and surfaces architecture-rank fragility hidden by competitor margins on public EHR benchmarks.
**Venue**: **JAMIA Research and Applications** — biomedical-informatics audit/evaluation paper.
**Type**: Empirical / methodology + diagnostic
**Date**: 2026-04-30 (v2)
**Word budget**: **~4000 words main body** (JAMIA convention), **250-word structured abstract**, **up to 6 figures+tables combined**, references uncapped.
**Section count**: 6 (Intro / Background / M&M / Results / Discussion / Conclusion).

## Round-1 ed-review applied (8.8/10 STRONG)
1. ✅ Switched from page-budget to JAMIA word-budget.
2. ✅ Compressed Results 6 subsections → **3 groupings**.
3. ✅ Compressed Discussion 6 subsections → **3 groupings**.
4. ✅ C6 (falsified H3) lifted into Intro contribution list as explicit credibility signal.
5. ✅ Replaced "leakage-safe by construction" → "patient-level split with explicit leakage audit".
6. ✅ Hero figure trimmed from 4 panels → 2 panels (audit-flow + headline result); other panels become standalone figures within 6-figure cap.

## Claims-Evidence Matrix (unchanged)

| # | Claim | Evidence | Section |
|---|-------|----------|---------|
| C1 | AUROC sensitive to cohort choice (Var ratio 2-7×, CI excluding 1) | M2 v5 max grid | §4 R1 |
| C2 | P7 = stay-level leakage artifact (vanishes under patient-level + 2x2) | 2x2 + stay/patient compare | §4 R2 |
| C3 | P4 mechanism = training-distribution shift (Δ_train ≈ 2× Δ_eval) | 2x2 decomposition | §4 R2 |
| C4 | Rank stability is **competitor-margin-dependent** (0/45 → 10/150) | 3-model vs 5-model | §4 R3 |
| C5 | Pattern qualitatively replicates on eICU (P4 dominant, P7 < 0.015 AUROC) | eICU AKI + Vaso | §4 R3 |
| **C6 (negative)** | **H3 falsified under repeated size-matching across 5 downsample seeds** | M3 repeated 5 seeds | §1 + §4 R1 + §5 D2 |

## Word budget (~4000 main body)

| Section | Words | Content |
|---------|-------|---------|
| §0 Abstract | 250 (structured) | Objective / M&M / Results / Discussion / Conclusion |
| §1 Introduction | ~700 | hook + gap + contributions (5 bullets including C6) + hero-figure preview |
| §2 Background | ~500 | benchmarks / FM critiques / shift / reproducibility instruments — 4 short paragraphs, NOT subsections |
| §3 M&M | ~900 | data / tasks / CPL / PRRR / RSAP — flowing prose w/ Table 1 perturbation set + boxed PRRR formula |
| §4 Results | ~1200 (3 groupings) | R1 cohort variance + falsified H3; R2 audit kills P7, identifies P4 mechanism; R3 competitor-margin + eICU |
| §5 Discussion | ~600 (3 groupings) | D1 implications for benchmark practice; D2 honest reporting + falsification; D3 limitations + future |
| §6 Conclusion | ~100 | restate, bridge to deployment-readiness theme |
| **Total** | **~4250** | within JAMIA convention |

## Section-by-section plan

### §0 Abstract (250w, JAMIA structured)

- **Objective**: Quantify whether reported AUROC on public-EHR predictive benchmarks (MIMIC-IV, eICU-CRD) is sensitive to cohort-definition choices that vary across published papers, and whether architecture rankings remain stable.
- **Materials and Methods**: Public Cohort Perturbation Library (CPL) with 7 frozen perturbations citing published benchmark variants; Pairwise Rank-Reversal Rate (PRRR) decomposed into strict reversal + tie-emergence; Rank Stability Audit Protocol (RSAP) with patient-grouped GroupShuffleSplit, train/test 2x2 mechanism decomposition, faithful Null-A on persisted predictions, leave-one-perturbation-out (LOPO), and repeated size-matching. Five model families × 15 effective bootstrap samples per (model, perturbation).
- **Results**: On MIMIC-IV, `Var_perturbation/Var_seed` = 2.17 (95% CI 1.61–3.65) for AKI and 7.02 (4.95–12.71) for Vasopressor. P7 (readmission inclusion) appeared load-bearing under stay-level splitting but is a leakage artifact. P4 (medical-ICU restriction) survives, with mechanism predominantly training-distribution shift. Strict architecture-rank reversals are competitor-margin-dependent (0/45 → 10/150 when LightGBM, within 0.005 AUROC of XGBoost, is added). Pattern replicates on eICU-CRD. Pre-registered hypothesis on size-matched persistence was falsified under 5 repeated downsample seeds.
- **Discussion**: Reported AUROC is not directly comparable across papers using different cohort definitions; reviewers should require a CPL+PRRR audit alongside primary AUROC tables.
- **Conclusion**: A reusable, public audit instrument for clinical-informatics benchmark reproducibility, validated on two public EHR sources.

### §1 Introduction (~700 words)

**Para 1** (~100 w) Hook: Public EHR benchmarks underpin most academic clinical-ML, but each paper picks a single cohort and reports a single AUROC. Numbers are not comparable across papers using different cohort definitions, and no public instrument quantifies the gap.

**Para 2** (~150 w) Concrete cohort-choice variation: enumerate published examples (EHRSHOT all-ICU vs MIMIC-Sepsis MICU-leaning vs YAIB multi-center vs ICU-Sepsis MDP) — see Table 1 in §3. The community has critiqued this verbally (Tadigotla 2026) but has not provided a measurable instrument.

**Para 3** (~200 w) Contributions (5 bullets — **C6 elevated to bullet 4 per ed-review**):
1. **CPL+PRRR+RSAP**: a public, declarative audit instrument with frozen formula, content-addressed cohort hashing, patient-level split with explicit leakage audit, and reproducibility guarantees.
2. **Empirical demonstration on MIMIC-IV** that reported AUROC is highly cohort-sensitive (Var ratio 2-7×) and that one apparent driver (P7) is a leakage artifact while one genuine driver (P4) has training-side mechanism.
3. **Discovery that rank stability is competitor-margin-dependent**: adding a near-tied competitor (LightGBM ~ XGBoost) reveals 10/150 strict reversals on Vasopressor that were hidden by 0/45 with three diverse models.
4. **Honest reporting of a falsified pre-registered hypothesis**: H3 (size-matched persistence) is falsified under 5 patient-grouped downsample replicates, transparently reported as falsified, not omitted.
5. **Mechanism replication on eICU-CRD** — P4 dominance and P7 minor-effect pattern persist on a second public EHR source.

**Para 4** (~150 w) Results preview: headline numbers + Figure 1 panel (b) (Var ratio bars) + panel (c) (0→10 strict-reversal demonstration of competitor-margin dependence).

**Para 5** (~100 w) Roadmap (one short paragraph mapping to §2-§6).

### §2 Background and Related Work (~500 words, 4 short paragraphs, NO subsections)

**P1**: Public EHR predictive benchmarks (BEHRT, Med-BERT, EHRSHOT, MIMIC-Sepsis, YAIB, ICU-Sepsis MDP) — each fixes a single cohort definition; few report sensitivity.

**P2**: Critiques of EHR-FM evaluation (Tadigotla 2026; CURA 2026) verbally itemize missing axes including cohort transparency. Razavian 2025 surfaces repeated-event leakage; orthogonal to cohort-definition leakage. None operationalize cohort sensitivity into a measurable, runnable audit.

**P3**: Distribution-shift literature: TableShift (NeurIPS 2023) measures predefined shifts in generic tabular data, not clinically motivated cohort perturbations. Multi-center transferability work (HiRID, eICU benchmarks) reports performance drops between sites without separating training-side from evaluation-side mechanisms.

**P4**: Reproducibility instruments: TRIPOD-AI, MI-CLAIM, JAMIA editorials provide structural checklists but no per-paper sensitivity instrument. We fill this gap with an instrument runnable against arbitrary architectures + cohorts on public data.

### §3 Materials and Methods (~900 words)

**§3.1 Data and tasks** (~200 w): MIMIC-IV v2.2 (73,181 ICU stays, 50,920 patients) + eICU-CRD v2.0 (200,859 stays, 139,367 patients). Tasks: 24h KDIGO AKI stage 2+ onset (creatinine + urine output on MIMIC; creatinine-only on eICU); 24h vasopressor onset (norepi-equivalent on MIMIC; any vasopressor infusion on eICU).

**§3.2 Cohort Perturbation Library — Table 1** (~200 w): 7 perturbations (P1-P7) with provenance citation column. Each a deterministic SQL/pandas filter; cohorts SHA-256 content-addressed.

**§3.3 PRRR — boxed formula** (~250 w): Frozen formula with ε = 1e-3 tie tolerance pre-registered. Decomposed into:
- **Strict reversal rate**: pairs where both ord values are ±1 and signs flip.
- **Tie-emergence rate**: pairs where one ord is ±1 and the other is 0.
Reported separately to resolve the conflation between "rank reversal" and "model separation collapses to within ε."

**§3.4 RSAP harness** (~250 w): patient-grouped `GroupShuffleSplit` (test 0.2) with explicit per-fold leakage assertion. 5 frozen public model families (LogReg, XGBoost, LightGBM, XGBoost-shallow, MLP). 5 seeds × 3 eval folds = 15 effective bootstrap samples per (model, perturbation). Within-model AUROC delta variance decomposition, faithful Null-A on persisted predictions (1000 row-ID resamples), LOPO range over 7 LOPO subsets, repeated patient-grouped size-matching across 5 downsample seeds, train/test 2x2 mechanism decomposition for P4/P7. Secondary metrics (AUPRC, Brier, ECE) computed for completeness, not used to define rankings.

### §4 Results (~1200 words — **3 groupings** per ed-review)

**§4.1 R1 — Cohort variance dominates seed variance, but H3 is falsified under repetition** (~400 w + Figure 2 + Table 2 + Table 5):
- Headline: AKI 2.17 [1.61, 3.65], Vaso 7.02 [4.95, 12.71]; LOPO ratio range > 1 for both tasks.
- **C6 (falsified)**: under 5 repeated patient-grouped downsample seeds, ratio range AKI [0.52, 2.36], Vaso [0.52, 2.24]; LOPO_min > 1 not always; CI lower > 1 not always. Reported transparently.
- Faithful Null-A: AKI p = 0.001, Vaso p = 0.000 — observed PRRR not explainable by evaluation-side row resampling alone.

**§4.2 R2 — Audit falsifies an apparent driver as a leakage artifact and identifies the surviving driver's mechanism** (~400 w + Figure 3 + Table 3):
- Stay-level vs patient-level: P7 (readmission inclusion) effect collapses from LOPO drop 0.88 (stay-level Vaso size-matched) to < 0.005 AUROC across all models on both tasks under patient-level + 2x2 — **same-patient cross-split leakage artifact**.
- P4 (medical-ICU restriction) survives: -0.06 to -0.09 AUROC drop, mechanism predominantly **training-distribution shift** (Δ_train ≈ 2× Δ_eval on Vasopressor).

**§4.3 R3 — Rank stability is competitor-margin-dependent and replicates on eICU-CRD** (~400 w + Figure 4 + Table 4):
- With 3 architecturally diverse models (LogReg, XGB, MLP) on Vasopressor: 0/45 strict reversals.
- With LightGBM (within 0.005 AUROC of XGBoost) added: 10/150 strict reversals (6.7%) on the same data. **The "rank stability" was model-gap protection, not robustness.**
- eICU AKI (3-model lean): P4 dominant (Δratio +3.04), P7 absolute AUROC effect < 0.015. eICU Vasopressor (5-model with LightGBM): 2/30 strict reversals — near-tied finding generalizes qualitatively.

### §5 Discussion (~600 words — **3 groupings** per ed-review)

**§5.1 D1 — Implications for benchmark practice** (~200 w): Reported AUROCs not directly comparable across papers with different cohort definitions. Reviewers should request CPL+PRRR audit alongside primary AUROC tables. Architecture rank claims must declare the model pool — three diverse families under-detect rank fragility because their margins are wide.

**§5.2 D2 — Honest reporting and the falsified pre-registered hypothesis** (~200 w): Single-replicate size-matching showed Vaso ratio 1.43 (CI 1.26-) appearing supported. Repeated 5-seed size-matching reveals not robust (range 0.52-2.24). We report this transparently. JAMIA reviewers value selection-bias-resistant reporting.

**§5.3 D3 — Limitations and future work** (~200 w): MIMIC + eICU only — not a "general public EHR audit framework"; mechanism replication on AKI + Vasopressor only; eICU AKI is creatinine-only KDIGO (prevalence mismatch); P4 may be classified as "domain shift" by some reviewers but published papers do not flag it as such (provenance table in supplementary). Pending: 3rd-site own-hospital validation; subgroup stratification (race/sex/insurance) per Tadigotla 2026 fairness axis; foundation-model-pool audit; time-to-event tasks.

### §6 Conclusion (~100 words)

Restate audit instrument's diagnostic value. Highlight competitor-margin-dependence as the most actionable lesson for benchmark practice. Note honest reporting of falsified pre-registration. Position JAMIA-relevance: clinical-informatics community needs runnable reproducibility instruments before scaling EHR-ML to deployment.

## Figure plan (within 6-figure cap)

| ID | Type | Description | Data Source | Priority |
|----|------|-------------|-------------|----------|
| **Fig 1** | **Hero (2-panel, trimmed per ed-review)** | (a) audit instrument flowchart (CPL → patient-grouped split → 5 models × 15 effective samples → PRRR/strict/tie + Var ratio + LOPO + Null-A); (b) headline Var ratio bar chart with 95% CI per task | figure-spec for (a); results/m2_v5_max for (b) | HIGH |
| **Fig 2** | Box / bar | Var ratio raw vs **5-replicate repeated-size-matched** distribution per task → makes C6 visible as a positive figure | results/m2_v5_max + results/m3_repeated | HIGH |
| **Fig 3** | Heatmap / 2x2 | Train/test 2x2 mechanism decomposition (P4, P7 × 2 tasks) — shows Δ_eval vs Δ_train cells | results/train_test_2x2 | HIGH |
| **Fig 4** | Grouped bar | Strict reversal count: 3-model vs 5-model, both tasks (MIMIC) + 5-model eICU vasopressor — competitor-margin-dependence | results/m2_v5_max + earlier 3-model audits + results/m4_eicu_vaso | HIGH |
| **Fig 5** | Forest / scatter | eICU mechanism replication: AUROC delta per (perturbation, model) on eICU AKI + Vaso | results/m4_eicu* | HIGH |
| **Fig 6** | Distribution | PRRR observed vs Null-A 1000-draw distribution per task | results/faithful_null/*_null_prrr.npy | MEDIUM |
| **Table 1** | Provenance | P1-P7 perturbation set with citation column showing published-paper variants (MICU-only / mixed-ICU / readmission convention divergence) | manual + paper/p4_plausibility_defense.md | HIGH |
| **Table 2** | Variance summary | Var_perturbation, Var_seed, ratio (95% CI), LOPO ratio range, strict + tie counts — per (task, scope, dataset) | results/m2_v5_max audit.json + results/m4_eicu* | HIGH |

**Total: 6 figures + 2 tables** — within JAMIA cap (6 figures+tables combined; Tables 1-2 + Figures 1-6 = 8 → may need to merge Table 1 into Fig 1 caption or move Fig 6 to supplementary). Final decision at /paper-figure phase.

**Hero figure (Fig 1) — 2 panels (down from 4 per ed-review)**:
- Panel (a): audit instrument flowchart via figure-spec.
- Panel (b): horizontal bars (AKI 2.17, Vaso 7.02) with 95% CI whiskers; gray dashed line at 1.0 (seed-noise baseline).
- Other panels (3-model vs 5-model, eICU mechanism, 2x2 decomposition) become Figures 3, 4, 5.

## Citation plan (~30-35 total)

Same as v1 — 15 wiki-ingested papers (research-wiki/papers/) + KDIGO 2012 / TRIPOD-AI Collins 2024 / MI-CLAIM Norgeot 2020 / Goradia 2021 (norepi-equivalent) / Johnson 2018 (MIMIC code repo, JAMIA) / van de Water 2023 (MEDS-DEV / YAIB) / TableShift NeurIPS 2023 / KDIGO 2012 guidelines.

Citations needing **[VERIFY]** at /paper-write or citation-audit phase: KDIGO 2012, TRIPOD-AI Collins 2024, MI-CLAIM Norgeot 2020, Goradia 2021, JAMIA reproducibility editorials.

## Reviewer feedback (Round-1 ed-review log, 8.8/10 STRONG, applied)

✅ Word-budget switch / ✅ Results 6→3 / ✅ Discussion 6→3 / ✅ C6 to Intro / ✅ "leakage-safe" softened / ✅ Hero 4→2 panels.

## Next steps
- [ ] /paper-figure to generate Figs 1-6 (figure-spec for Fig 1a, matplotlib for Figs 2-6).
- [ ] /paper-write to draft LaTeX section-by-section, **with ed-persona review per section before commit** (memory pattern).
- [ ] /paper-compile to build PDF. Verify word count via `texcount` ≤ 4000 main body.
- [ ] /auto-paper-improvement-loop with ed-persona reviewer.
- [ ] Phase 5.5 paper-claim-audit + Phase 5.8 citation-audit (MANDATORY submission gates per Phase 0 assurance=submission).
- [ ] Phase 6 verifier: `bash /root/medical_AI/hkh/github/Auto-claude-code-research-in-sleep/tools/verify_paper_audits.sh paper/ --assurance submission`.
