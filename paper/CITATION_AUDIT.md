# Citation Audit Report

**Date**: 2026-05-10T12:05:46.714325Z
**Auditor**: GPT-5.4 xhigh (fresh zero-context Codex MCP thread)
**Verdict**: **WARN** (metadata_drift)
**Bib file**: paper/references.bib  ·  Total entries: 21

## Summary

| Verdict | Count |
|---------|------|
| KEEP    | 16 |
| FIX     | 5 |
| REPLACE | 0 |
| REMOVE  | 0 |

21 entries verified. 5 [VERIFY] entries had truncated author lists (now fixed); 1 metadata-drift on collins2024tripodai (no actual change needed — entry was already correct); 1 borderline-context for choudhary2024icusepsismdp (kept; used as sepsis-cohort benchmark example which is appropriate). Net: 5 FIX applied, 16 KEEP.

## Applied Fixes

5 [VERIFY] entries had author-list truncation; full author lists restored:

1. **huang2025mimicsepsis** — Yong Huang, Zhongqi Yang, Amir Rahmani
2. **choudhary2024icusepsismdp** — Kartik Choudhary, Dhawal Gupta, Philip S. Thomas
3. **li2026dtbehrt** — Deyi Li, Zijun Yao, Qi Xu, Muxuan Liang, Lingyao Li, Zijian Xu, Mei Liu
4. **wang2026cura** — Sizhe Wang, Ziqi Xu, Claire Najjuuko, Charles Alba, Chenyang Lu
5. **vandewater2023yaib** — Robin van de Water, Hendrik Schmidt, Paul Elbers, Patrick Thoral, Bert Arnrich, Patrick Rockenschaub

All 21 entries pass existence verification. All citation contexts judged appropriate (no REPLACE, no REMOVE). Note for choudhary2024icusepsismdp: while ICU-Sepsis is an RL/MDP benchmark, it is cited specifically as an example of a sepsis-leaning cohort definition, which is contextually appropriate.

## Per-Entry Verdicts

- **huang2025mimicsepsis** — FIX: Authors restored: Yong Huang, Zhongqi Yang, Amir Rahmani (was: 'Xueying Huang and others'). Existence verified arXiv 2510.24500.
- **choudhary2024icusepsismdp** — FIX: Authors restored: Kartik Choudhary, Dhawal Gupta, Philip S. Thomas. Used in 3 contexts as 'sepsis-cohort benchmark example' — appropriate for §1, §2, §5 limitations list. KEPT in context.
- **li2026dtbehrt** — FIX: Authors restored: Deyi Li, Zijun Yao, Qi Xu, Muxuan Liang, Lingyao Li, Zijian Xu, Mei Liu. Used in §2 background as next-event-prediction FM example — appropriate.
- **wang2026cura** — FIX: Authors restored: Sizhe Wang, Ziqi Xu, Claire Najjuuko, Charles Alba, Chenyang Lu. Context appropriate (uncertainty alignment for language-model risk prediction).
- **vandewater2023yaib** — FIX: Authors restored: Robin van de Water, Hendrik Schmidt, Paul Elbers, Patrick Thoral, Bert Arnrich, Patrick Rockenschaub. Used in §1, §2 as multi-center benchmark example — strongly appropriate.
- **kdigo2012aki** — KEEP: KDIGO 2012 guideline; standard AKI definition citation; existence/metadata verified.
- **collins2024tripodai** — KEEP: TRIPOD+AI BMJ 2024;385:e078378; entry already correct.
- **norgeot2020miclaim** — KEEP: MI-CLAIM Nat Med 2020; standard clinical AI reporting checklist; correct.
- **johnson2018mimic** — KEEP: MIMIC code repo JAMIA 2018; correct.
- **johnson2023mimiciv** — KEEP: MIMIC-IV Sci Data 2023; correct.
- **pollard2018eicu** — KEEP: eICU-CRD Sci Data 2018; correct.
- **goradia2021norepi** — KEEP: Norepinephrine-equivalent dose J Crit Care 2021; correct.
- **chen2016xgboost** — KEEP: XGBoost KDD 2016; correct.
- **ke2017lightgbm** — KEEP: LightGBM NeurIPS 2017; correct.
- **li2019behrt** — KEEP: BEHRT arXiv 1907.09538; wiki-ingested, content-verified.
- **rasmy2020medbert** — KEEP: Med-BERT arXiv 2005.12833; wiki-ingested.
- **wornow2023ehrshot** — KEEP: EHRSHOT arXiv 2307.02028; wiki-ingested.
- **rajamohan2025foundation** — KEEP: Foundation Models for Clinical Records arXiv 2507.00574; wiki-ingested.
- **tadigotla2026gtbehrtgaps** — KEEP: GT-BEHRT critique arXiv 2603.13231; central motivating reference.
- **irany2026gpt2mimic** — KEEP: GPT-based EHR notes arXiv 2601.21955; wiki-ingested.
- **garate2026governance** — KEEP: Governance framework for rule-based CDS arXiv 2603.10027; wiki-ingested.
