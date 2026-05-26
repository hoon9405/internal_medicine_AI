# Gap Map

_Field gaps with stable IDs._

## G1 — Calibration & decision-curve analysis on EHR foundation models
EHR-FM papers report AUROC, almost never reliability diagrams, ECE, or net benefit at clinical thresholds. Explicitly itemized as missing in `paper:tadigotla2026_translational_gaps_graph`.

**Status**: unresolved
**Public datasets that enable closing it**: MIMIC-IV, eICU-CRD (multi-site)
**Adjacent papers**: paper:wang2026_cura_clinical_uncertainty (uncertainty), paper:tadigotla2026_translational_gaps_graph (critique)

## G2 — Honest external validation across 3+ sites for the same model
Standard pattern is MIMIC-III → MIMIC-IV "external" or MIMIC → eICU bilateral. Few works test on 3+ heterogeneous sites (e.g., MIMIC + eICU + HiRID + AmsterdamUMCdb), and almost none reports concrete shift-failure modes (which patient subgroup fails first, which features are unreliable across sites).

**Status**: unresolved
**Datasets**: MIMIC-IV, eICU, HiRID, AmsterdamUMCdb (all PhysioNet)
**Why open**: requires harmonization (OMOP/MEDS) + cross-site eval pipeline; tractable as a pure-public-data study.

## G3 — Subgroup performance reporting for ML CDS on public EHR
Race, sex, insurance, primary-language, age subgroup AUROC + calibration almost never reported alongside main result tables for EHR foundation models. Identified by `paper:tadigotla2026_translational_gaps_graph`.

**Status**: unresolved
**Datasets**: MIMIC-IV (has race/sex/insurance), All of Us (richer demographics)

## G4 — Code+Note dual-channel patient trajectory model with ablations
Most EHR foundation models are either code-only (BEHRT lineage) or note-only (clinical BERT lineage). Few fuse structured codes with discharge/progress notes at the trajectory level with proper ablations isolating what each modality contributes.

**Status**: unresolved
**Datasets**: MIMIC-IV (codes) + MIMIC-IV-Note (text) — natively linked.

## G5 — Cohort-selection sensitivity audits
Small changes in inclusion criteria (e.g., minimum LOS, minimum lab observations) substantially change reported AUROC and rankings. No standard sensitivity-audit protocol, despite this being a known reproducibility hazard.

**Status**: unresolved
**Datasets**: any public EHR with documented original cohorts (e.g., MIMIC-IV-derived published cohorts).

## G6 — Verifiable LLM-agent diagnostic trajectories on structured EHR
LLMs are being deployed for CDS (`paper:korom2025_aibased_clinical_decision`) but no public benchmark grades whether an LLM agent's stepwise reasoning over a MIMIC-style patient trajectory is *grounded* (cites the right labs, follows guidelines) — only end-task accuracy.

**Status**: unresolved
**Datasets**: MIMIC-IV + MIMIC-IV-Note for grounded multi-step diagnostic tasks.

## G7 — Repeated-event / leakage-aware benchmarking
`paper:rajamohan2025_foundation_models_clinical` shows that repeated event tokens inflate metrics when new onsets aren't distinguished from subsequent occurrences. The fix is not yet a benchmark protocol.

**Status**: emerging (one paper)
**Datasets**: MIMIC-IV, EHRSHOT
