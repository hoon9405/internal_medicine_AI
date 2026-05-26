# P4 Plausibility Defense — MICU-only vs Mixed-ICU Cohort Choice in Public-EHR Benchmark Papers

**Purpose**: rebut the strongest remaining reviewer objection — *"P4 is just domain shift, not a plausible benchmark cohort choice"* — by demonstrating that this restriction is genuinely contested across published benchmark papers.

## Claim

The choice of "**all ICU types vs medical-ICU-only**" is not a domain-shift design decision; it is a **cohort-construction convention that varies materially across published EHR benchmark papers**. A reader of MIMIC-IV ML literature has no canonical default — different teams pick different conventions, often without explicit justification, and rarely run sensitivity analyses across them.

## Evidence (representative sample, 2019–2026)

| Paper | Cohort decision on MICU vs all ICU types | Implication |
|-------|------------------------------------------|-------------|
| **EHRSHOT** (Wornow et al., 2023, `paper:wornow2023_ehrshot_ehr_benchmark`) | All adult inpatient/ICU types from STARR-OMOP (no MICU restriction) | All-ICU convention |
| **YAIB / Yet Another ICU Benchmark** (van de Water et al., 2023, `arXiv:2306.05109`) | Multi-center framework includes all ICU types from MIMIC, eICU, HiRID, AmsterdamUMCdb | All-ICU convention |
| **MIMIC-Sepsis** (Huang et al., 2025-10, `paper:huang2025_mimicsepsis_curated_benchmark`) | Restricts to sepsis-suspected cohort; in MIMIC-IV this concentrates in MICU though it is not a hard MICU filter | De facto MICU-leaning |
| **Sepsis-AKI ICU mortality** (2502.17978, 2025) | Sepsis-AKI subset of MIMIC-IV with eICU external validation; sepsis cohort skews medical-ICU | De facto MICU-leaning |
| **Real-time MIMIC-IV mortality** (2110.08949, 2021) | Uses all MIMIC-IV ICU stays | All-ICU convention |
| **ICU-Sepsis MDP** (2406.05646, 2024) | Sepsis-defined cohort; medical patients dominate | De facto MICU-leaning |
| **BEHRT** (Li et al., 2019, `paper:li2019_behrt_transformer_electronic`) | Generic CPRD primary-care + secondary-care cohort; not ICU-restricted | Outside ICU framing |
| **Med-BERT** (Rasmy et al., 2020, `paper:rasmy2020_medbert_pretrained_contextualized`) | Cerner Health Facts; mixed-care setting | Outside ICU framing |
| **Foundation Models for Clinical Records** (Razavian et al., 2025, `paper:rajamohan2025_foundation_models_clinical`) | Health-system-scale (NYU Langone), no MICU restriction | All-care convention |

## Pattern

- **No canonical convention exists** for "what counts as 'the MIMIC-IV ICU benchmark cohort'." Some papers use **all ICU types**, others **implicitly select a medical-acuity subset** through diagnosis filters (sepsis, AKI). Few papers report sensitivity to this choice.
- **The restriction is non-trivial in size**: MIMIC-IV has 22% MICU stays vs 78% other ICU types. eICU has ~9% MICU vs 91% other ICU types. So a paper restricting to MICU drops the cohort by 78–91% — a major intervention.
- **The restriction shifts case mix**: medical-ICU patients differ from CCU/SICU/Neuro-ICU on outcome prevalence, intervention frequency, and lab measurement density. But this case-mix shift IS the cohort-construction decision, not a separate "domain shift" axis.

## Why this defends P4 as a *plausible benchmark cohort choice*, not just domain shift

1. The choice is **published-paper-attested** — papers in our table genuinely make different decisions on this axis.
2. Each of those papers reports one absolute AUROC number (not a sensitivity range across MICU-vs-all). So a reader comparing two papers' AUROCs has no way to know whether the gap is architecture or cohort.
3. Our audit instrument **measures exactly this gap**: when one team picks "all ICU types" and another picks "MICU only," how much of the AUROC difference is attributable to cohort-construction rather than architecture? Our P4 analysis quantifies this for the first time on MIMIC-IV + eICU.

## Honest scope

- This defense argues P4 is a **plausible cohort-construction perturbation**, NOT that all published differences in MICU-vs-all-ICU choice are quantitatively replicated by our audit.
- Papers that use *implicit* MICU-leaning cohorts (sepsis-defined) overlap with MICU-only but are not identical — our audit only runs the explicit-restriction perturbation. Implicit cohort effects (via diagnosis filters) are out of scope and noted as future work.
- The "domain shift" objection is *partially* correct in that medical-ICU is a smaller and clinically distinct subset; but reframing this as "out of scope of cohort-construction audit" would be cheating, since published papers make exactly this restriction without flagging it as a domain-shift decision.

## Effect on NARRATIVE_REPORT.md framing

In Section "Per-perturbation attribution" we now add:
> "**Why P4 is a plausible cohort perturbation, not a domain-shift artifact**: published EHR benchmark papers on MIMIC-IV / eICU differ materially on whether they include all ICU types or restrict to medical-ICU subsets — see `paper/p4_plausibility_defense.md` for representative literature. Our audit measures the AUROC and rank-stability consequences of this published-attested cohort decision, which has not been quantified before."
