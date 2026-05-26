# Ed Review: NARRATIVE_REPORT.md (Round 3)

- **Date**: 2026-04-29
- **Verdict**: **STRONG as internal scientific story, NOT YET STRONG as general paper claim**
- **Reviewer thread**: same `019dd938-f720-71f3-a178-7db5cf8cbebc`

## Reframing (Round 3)
> 진짜 질문은 "H3를 살릴 수 있나?"가 아니라, **"H3가 죽은 뒤에도 이 연구에 남는 과학적 핵심이 무엇인가?"**

남는 것:
- P7 = artifact (죽임)
- P4 = genuine driver (살림)
- train-side dominant (분리)
- AKI strict reversal 5-9 / Vaso strict 0 — **task-dependent fragility**
- Vaso = stable coarse order + unstable resolution (pairwise separation collapses to within ε)

## Critical Feedback
1. 🔴 **H3 abandon, but NOT hide**: pre-registered failed hypothesis는 falsified로 보고. 숨기면 cheating.
2. 🔴 **Vaso 0/45 strict in all 5 replicates**: positive도 negative도 아님 → "**stable coarse order, unstable resolution**". 단순화 금지.
3. 🔴 **PRRR rename**: PRRR는 ties 포함. 이름이 "rank-reversal"이면 오해. 본문에서 strict/tie-emergence를 분리 보고.
4. 🔴 **P4 = "minor tweak" 표현 금지**: domain-shift objection 즉시 들어옴. external plausibility 보강 필요.
5. 🟡 **AKI/Vaso 평균 금지**: 핵심은 task-dependent divergence.

## Verdict
- Internal logic: STRONG
- General claim: not yet (eICU 없음 + P4 single dataset)
- **Top priority**: **eICU lean replication (P4 + P7만, patient-grouped split)**
- **Decision rule**: 
  - P4 survives + P7 stays null → method story 강해짐
  - 둘 다 무너지면 → MIMIC-specific story로 더 다운스코프

## Recommended final claim (advisor literal)
> "In MIMIC-IV ICU, raw cohort-definition perturbations can change AUROC far more than seed noise, but this excess does not robustly survive repeated patient-grouped size-matching. The audit's main value is instead **diagnostic**: it distinguishes genuine cohort drivers from artifacts. In our case study, P7 disappears under leakage-safe splitting, while P4 remains and is predominantly training-side. Rank fragility is task-dependent: AKI shows recurrent strict reversals, whereas vasopressor shows stable strict ordering with recurrent tie-emergence."

## Action priority (Round 3 → Round 4)
1. **eICU lean replication** (P4 + P7 only) ← TOP
2. Near-tied competitor (Vaso ceiling check)
3. 10 seeds (last)
