# Research Wiki Query Pack

_Auto-generated. Do not edit._

## Open Gaps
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
Race, sex, insuranc
## Key Papers (15 total)
- [paper:alcaraz2024_enhancing_clinical_decision] Enhancing clinical decision support with physiological waveforms -- a multimodal benchmark in emergency care: 
- [paper:chen2024_softtiger_clinical_foundation] SoftTiger: A Clinical Foundation Model for Healthcare Workflows: 
- [paper:choudhary2024_icusepsis_benchmark_mdp] ICU-Sepsis: A Benchmark MDP Built from Real Medical Data: 
- [paper:grate2026_governance_evaluation_framework] A Governance and Evaluation Framework for Deterministic, Rule-Based Clinical Decision Support in Empiric Antibiotic Prescribing: 
- [paper:huang2025_mimicsepsis_curated_benchmark] MIMIC-Sepsis: A Curated Benchmark for Modeling and Learning from Sepsis Trajectories in the ICU: 
- [paper:irany2026_from_generative_modeling] From Generative Modeling to Clinical Classification: A GPT-Based Architecture for EHR Notes: 
- [paper:korom2025_aibased_clinical_decision] AI-based Clinical Decision Support for Primary Care: A Real-World Study: 
- [paper:li2019_behrt_transformer_electronic] BEHRT: Transformer for Electronic Health Records: 
- [paper:li2026_dtbehrt_disease_trajectoryaware] DT-BEHRT: Disease Trajectory-aware Transformer for Interpretable Patient Representation Learning: 
- [paper:rajamohan2025_foundation_models_clinical] Foundation Models for Clinical Records at Health System Scale: 
- [paper:rasmy2020_medbert_pretrained_contextualized] Med-BERT: pre-trained contextualized embeddings on large-scale structured electronic health records for disease prediction: 
- [paper:tadigotla2026_translational_gaps_graph] Translational Gaps in Graph Transformers for Longitudinal EHR Prediction: A Critical Appraisal of GT-BEHRT: 
## Recent Relationships (9 total)
  paper:rasmy2020_medbert_pretrained_contextualized --extends--> paper:li2019_behrt_transformer_electronic
  paper:li2026_dtbehrt_disease_trajectoryaware --extends--> paper:li2019_behrt_transformer_electronic
  paper:rajamohan2025_foundation_models_clinical --extends--> paper:rasmy2020_medbert_pretrained_contextualized
  paper:tadigotla2026_translational_gaps_graph --contradicts--> paper:li2019_behrt_transformer_electronic
  paper:wang2026_cura_clinical_uncertainty --addresses_gap--> paper:tadigotla2026_translational_gaps_graph
  paper:wornow2023_ehrshot_ehr_benchmark --extends--> paper:rasmy2020_medbert_pretrained_contextualized
  idea:I001 --inspired_by--> paper:tadigotla2026_translational_gaps_graph
  idea:I001 --extends--> paper:wornow2023_ehrshot_ehr_benchmark
  idea:I002 --inspired_by--> paper:rajamohan2025_foundation_models_clinical
