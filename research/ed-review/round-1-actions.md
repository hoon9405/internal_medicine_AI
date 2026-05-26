# Round 1 Actions (in response to ed-review)

Translated from `round-1-narrative.md` review. Priority-ordered, with effort + impact estimate.

## P0 (CRITICAL — must fix before any other work)

### A1. Patient-level split (subject_id GroupShuffleSplit)
**Issue**: current `train_test_split(stratify=y_pert)` is stay-level. Same subject's multiple ICU stays may appear in both train AND test → invalidates P7 (readmission) result and possibly all results.

**Fix**: switch to `GroupShuffleSplit(n_splits=1, test_size=0.2, random_state=seed)` grouped by `subject_id`. Apply to `m2_main.py`, `m3_size_matched.py`, `faithful_null.py`.

**Impact**: re-run M2 (~14 min) + M3 (~14 min) + faithful Null-A (~5 min). All audit JSONs regenerate. Empirical numbers will change — possibly substantially for P7-driven results.

**Verification**: assert no subject_id appears in both train and test in unit test.

---

## P1 (HIGH — required for paper credibility)

### A2. Train/test 2x2 perturbation decomposition (P4, P7)
**Issue**: LOPO is descriptive, not causal. Need to separate "training distribution shift" from "evaluation cohort difficulty."

**Fix**: for each of (P4, P7) × each task: 4 conditions —
- (train default, test default) ← already have (P1 results)
- (train default, test perturbed) ← NEW
- (train perturbed, test default) ← NEW
- (train perturbed, test perturbed) ← already have (M2 P4/P7 results)

3 models × 3 seeds × 4 conditions × 2 perts × 2 tasks = 144 NEW fits → ~25 GPU-min.

**Impact**: enables causal attribution. New table.

### A3. Repeated size-matching (multiple downsampling seeds)
**Issue**: M3 with downsample_seed=42 only — single replicate. "sample-size driven" claim is single-realization.

**Fix**: re-run M3 with 5 downsampling seeds (42, 43, 44, 45, 46). Report distribution of size-matched ratio + PRRR.

**Impact**: ~70 min compute. Replaces single number with distribution.

### A4. Exact reversal counts + pairwise margins
**Issue**: PRRR=0.0952 = 2/21? need explicit numerator/denominator. Also need baseline pairwise AUROC margins to interpret PRRR magnitudes.

**Fix**: add to `paper/perturbation_attribution.md`:
- Pairwise reversal matrix (M×M-1 / 2 pairs × P perturbation pairs)
- Default cohort baseline AUROC gaps per model pair
- Threshold view: "reversal requires AUROC swing > X"

**Impact**: ~5 min, no new fits.

---

## P2 (MEDIUM — important framing fixes; cheap)

### A5. Tone-down NARRATIVE claims
**Issue**: 4 forbidden statements identified by reviewer.

**Fix**: rewrite NARRATIVE sections per recommended student opening. Replace:
- "must be 100% training-side cohort effect" → "evaluation-side row resampling alone is insufficient"
- "most was sample-size driven" → "size-matching attenuates the effect; mechanism still mixed"
- "architecture rankings are mostly preserved" → keep but add ceiling-effect caveat
- "public EHR benchmarks" → "MIMIC-IV ICU benchmarks (generalization to other public EHR data is future work)"

Reframe core claim per advisor:
> "cohort definition is a hidden variable that breaks absolute-AUROC comparability across papers; mechanism (N / case mix / readmission / unit) is still being decomposed; generalization beyond MIMIC is open."

### A6. Add absolute deltas to all tables
"6.84× ratio" → also report the actual AUROC swing (e.g., 0.879→0.917 = 0.038 absolute) so reviewer can judge clinical/scientific significance.

### A7. Add AUPRC + calibration secondary metrics
Currently only report AUROC. Recompute AUPRC + Brier on cached predictions if persisted, else add to next M2 run.

---

## P3 (LOW — nice-to-have; defer if time tight)

### A8. Literature matrix for perturbation justification
For each P_i: list 3-5 papers that use the alternative definition. Strengthens "Minimal Plausible" framing.

### A9. Near-tied competitor model
Add a 4th model that is closer in AUROC to one of the existing 3 (e.g., XGBoost with shallower depth). Makes ceiling-effect concern empirically addressable.

---

## Execution plan (this session)

1. **A1 patient-level split** → fix code → rerun M2 + M3 + faithful_null → recompute all audits → update narrative.
2. **A4 exact reversal counts** → add columns to attribution table.
3. **A5 + A6 tone-down + absolute deltas** → narrative rewrite.
4. **A2 train/test 2x2 decomposition (P4, P7)** → ~25 GPU-min, then add Table 5.
5. **A3 repeated size-matching** → if time permits.
6. **A7 AUPRC/calibration** → if time permits.
7. → invoke `/ed-review` Round 2 on revised NARRATIVE.
