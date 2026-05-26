# Literature Survey: Internal Medicine AI from Public EHR Datasets

**Direction**: 공개된 EHR 데이터셋으로 할수있는 Internal Medicine AI
**Date**: 2026-04-27
**Sources**: arXiv API (4 queries, ~50 papers reviewed)

## Public EHR Datasets (Practical Inventory)

| Dataset | Scope | Access | Internal-medicine relevance |
|---------|-------|--------|----------------------------|
| **MIMIC-IV** (BIDMC, 2008–2019) | ~315k ICU+ED stays, vitals, labs, meds, ICD, notes | PhysioNet credentialed | ICU mortality / AKI / sepsis / readmission — workhorse |
| **MIMIC-IV-Note** | Discharge summaries, radiology reports | PhysioNet credentialed | Clinical NLP, summarization, ICD coding |
| **MIMIC-CXR** | 377k chest X-rays linked to MIMIC-IV | PhysioNet credentialed | Multimodal (image + EHR) |
| **eICU-CRD** | 200k+ ICU stays, 208 US hospitals | PhysioNet credentialed | Multi-site validation, distribution shift |
| **HiRID** | High-resolution Bern ICU, 33k stays | PhysioNet credentialed | Time-series at 2-min resolution |
| **AmsterdamUMCdb** | NL ICU, 23k admissions | Free w/ approval | Cross-country generalization |
| **PhysioNet challenges** | Sepsis (2019), in-hospital mortality, etc. | Open after challenge | Benchmark tasks with leaderboards |
| **All of Us** | NIH cohort, longitudinal, OMOP | Researcher Workbench | Population-scale, diverse |
| **MEDS / OMOP CDM** | Standard schemas (not data) | Spec | Reuse pretrained models across sites |

> **Key constraint**: All require credentialing/CITI training but are free for academic use. MIMIC + eICU are the standard pair for "train + external validation" papers.

## Landscape — Five Active Research Themes

### Theme A. EHR Foundation Models (sequential pretraining)

**Genealogy**: BEHRT (2019, `1907.09538`) → Med-BERT (2020, `2005.12833`) → BEHRT extensions (CEHR-BERT, MOTOR) → recent generative pretraining.

| Paper | Year | Method | Notes |
|-------|------|--------|-------|
| BEHRT (Li et al.) | 2019 | Bidirectional Transformer over visit-tokenized codes | First "BERT for EHR" |
| Med-BERT (Rasmy et al.) | 2020 | Pretrained on ~28M patients (Cerner) | Disease prediction, transfer to Cerner-Cancer |
| EHRSHOT (`2307.02028`) | 2023 | Few-shot evaluation benchmark with foundation models | Exposes weak transfer at small N |
| **Foundation Models for Clinical Records at Health System Scale** (`2507.00574`) | 2025-07 | Autoregressive next-visit event prediction, regularized for repeated tokens | Zero-shot dementia/OA forecasting; rivals fine-tuned BERT baseline |
| **DT-BEHRT** (`2603.10180`) | 2026-03 | Disease-trajectory-aware Transformer for interpretable patient representation | 2026 frontier |
| **Translational Gaps in GT-BEHRT** (`2603.13231`) | 2026-01 | Critical review: graph transformers for longitudinal EHR | Identifies missing calibration, fairness, deployment evals |

**Key open issue (2026)**: foundation models report strong AUROC on internal splits but **lack calibration, subgroup fairness, and external validity** evaluation — explicitly called out in `2603.13231`.

### Theme B. Specific clinical prediction tasks (still publishing on MIMIC)

- **Mortality**: `2110.08949` (boosted nonparametric hazards, real-time), `2502.17978` (sepsis-AKI ICU mortality, MIMIC-IV train + eICU validation), `2510.18103` (cardiac-arrest mortality meta-modeling).
- **Sepsis**: `2510.24500` MIMIC-Sepsis curated benchmark (2025-10, NEW), `2406.05646` ICU-Sepsis MDP (RL benchmark), `2112.01230` early sepsis prediction with notes+structured.
- **ICD coding**: `2304.13998` MIMIC-IV-ICD extreme multi-label benchmark.
- **Multimodal CDS**: `2407.17856` ECG waveforms + tabular for emergency care, AUROC>0.8 on 609/1428 conditions.

### Theme C. Clinical NLP / LLMs on EHR text

- **SoftTiger** (`2403.00868`): clinical LLM for note structuring (FHIR), 13B/70B open-source. Comparable to Gemini-Pro, gap from GPT-4.
- **Lightweight Clinical Transformers** (`2302.04725`): KD-distilled BioClinicalBERT variants (15–65M params).
- **GPT-Based EHR Note Classification** (`2601.21955`, 2026-01): selective fine-tuning of GPT-2 (only final block + LN + head) on MIMIC-IV-Note CheXpert labels — efficient adaptation pathway.
- **AI Consult / Penda Health** (`2507.16947`, 2025-07): LLM-CDS deployed in 15 Kenyan primary-care clinics, 39,849 visits, **−16% diagnostic errors, −13% treatment errors** (real-world quality improvement study, not RCT).
- **LLM on FHIR** (`2402.01711`): turning patient records into LLM prompts.

### Theme D. Trustworthy clinical ML — calibration, uncertainty, fairness, governance

- **CURA** (`2604.14651`, 2026-04, FRESH): "Clinical Uncertainty Risk Alignment" for LM-based risk prediction — aligns predicted risks with clinical uncertainty.
- **Fairness-Optimized Synthetic EHR** (`2406.02510`): synthetic EHR generation tuned for downstream fairness on arbitrary tasks.
- **Multimodal Fairness in Clinical NLP** (`2011.09625`): equalized odds vs debiased word embeddings.
- **Antibiotic CDS Governance Framework** (`2603.10027`, 2026-02): deterministic rule-based CDS with explicit abstention conditions for empiric antibiotic prescribing.
- **GT-BEHRT critique** (`2603.13231`): explicit checklist of calibration / subgroup / cohort / deployment gaps in EHR foundation models — a *negative result paper* that maps the white space.

### Theme E. Causal / RL / Treatment Effect on EHR

- **Antipsychotic delirium causal discovery** (`2205.01057`): causal discovery applied to MIMIC-style ICU data.
- **ICU-Sepsis MDP** (`2406.05646`): public RL benchmark for sepsis treatment policies derived from real ICU data.
- **Treatment effect heterogeneity in psychiatry with causal forests** (`2409.01578`).

## Synthesis — Where the field is dense vs sparse (2026)

**Dense (saturated)**: in-hospital mortality / sepsis early prediction / ICD coding on MIMIC-III/IV with internal AUROC. Hundreds of papers, marginal improvements, weak external validity.

**Active and contested**:
- EHR foundation models are pivoting from "bigger pretraining" → "honest evaluation" (calibration, subgroup, external) — `2603.13231` is a 2026 *critical review* paper that explicitly itemizes the gaps.
- Generative / autoregressive next-visit pretraining (`2507.00574`) is gaining over masked-language pretraining for zero-shot transfer.
- LLMs in CDS are moving from in-vitro QA benchmarks → real-world deployment studies (Penda).

**Sparse / opportunistic gaps**:
1. **Calibration & subgroup performance for EHR foundation models** — every recent foundation-model paper reports AUROC; almost none reports calibration curves, decision-curve analysis, or subgroup AUROC. `2603.13231` explicitly lists this as the missing eval.
2. **Cross-site generalization with a single public model** — most "external validation" work uses MIMIC→eICU bilateral, very little uses HiRID/AmsterdamUMCdb as third-site test, almost none reports concrete shift-failure modes.
3. **Honest-uncertainty risk prediction** — CURA (2026-04) just opened this thread; only one paper at this scope on public EHR.
4. **Code-based vs note-based dual-channel forecasting** — most foundation models are either code-only (BEHRT lineage) or note-only; few fuse both at the patient-trajectory level with ablations.
5. **Reproducible deployment-readiness audits** — governance frameworks (`2603.10027`) exist for rule-based systems but not for ML systems; no standard checklist applied to public-EHR ML.
6. **LLM agents acting on structured EHR (FHIR/OMOP) for internal-medicine workups** — `2402.01711` opens this, but no benchmark for diagnostic agents on MIMIC-style data with verifiable trajectories.

## Recurring limitations in the literature

- AUROC on a single internal split, no external validation site.
- No calibration / decision-curve analysis (clinically the relevant metric).
- Subgroup performance (race, sex, insurance, English-proficiency) not reported.
- "Cohort selection" arbitrary — small changes in inclusion criteria change rankings.
- "Public dataset" claims that actually require non-public extensions.

## Top references for this project (12 to ingest into wiki)

1. `2507.00574` — Razavian et al. Foundation Models for Clinical Records at Health System Scale (2025)
2. `2603.13231` — Tadigotla. Translational Gaps in GT-BEHRT (2026)
3. `2603.10180` — DT-BEHRT (2026)
4. `2604.14651` — CURA (2026)
5. `2307.02028` — EHRSHOT (2023)
6. `2510.24500` — MIMIC-Sepsis benchmark (2025)
7. `2407.17856` — Multimodal CDS w/ waveforms (2024)
8. `2406.05646` — ICU-Sepsis MDP (2024)
9. `2406.02510` — Fairness-Optimized Synthetic EHR (2024)
10. `2005.12833` — Med-BERT (2020)
11. `1907.09538` — BEHRT (2019)
12. `2507.16947` — Penda Health AI Consult RWE (2025)
13. `2603.10027` — Antibiotic CDS Governance (2026)
14. `2601.21955` — GPT-2 Selective Fine-tuning on MIMIC-IV-Note (2026)
15. `2403.00868` — SoftTiger (2024)
