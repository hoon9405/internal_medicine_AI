# Ed Review: NARRATIVE_REPORT.md (Round 4 — eICU lean + final)

- **Date**: 2026-04-29
- **Verdict**: **STRONG (with disciplined claim scope)**
- **Reviewer thread**: same `019dd938-f720-71f3-a178-7db5cf8cbebc`

## Reframing (Round 4)
> 논문 질문이 바뀜: "cohort perturbation이 항상 ranking을 흔드나?" → **"leakage-safe audit가 진짜 cohort driver와 가짜 artifact를 구분할 수 있는가, 그리고 그 패턴이 외부 데이터로도 운반되는가?"**

## Critical Feedback (Round 4)

### 1. 🟡 eICU는 "full external validation"이 아니라 "partial/mechanistic external replication"
- AKI only / P=3 only / creatinine-only KDIGO / prevalence 1.83% (vs MIMIC 27%)
- **정량적 재현이 아니라 질적/기전적 재현** → 표현 다운스코프 필수.
- 적절한 문장: "The diagnostic pattern partially replicated externally: P4 remained the dominant perturbation driver, while P7 stayed small and non-rank-altering under patient-grouped splitting."

### 2. 🟡 자동 verdict "🟡 partial"는 스크립트 멍청함, P=3에서 0.5 threshold가 너무 거침
- automated categorical verdict는 본문에서 빼야 함.
- P7 = exact null도 과장, P7 also matters도 과장 → **P7 = minor, not load-bearing** (정확).
- AUROC delta / Δratio relative share / rank effect 유무를 같이 보기.

### 3. 🔴 H3 abandon — 빼면 안 되고, **failed prereg result로 남기기**
preregistered negative result 은폐는 **cheating**. 정직하게 "raw effect 큼, repeated patient-grouped size-matching 하에선 sample-size/composition variance와 겹침 → H3 supported 못 함"으로 보고.

### 4. 🟢 eICU strict 0/9 = "supportive but low-power corroboration"
의미는 있지만 헤드라인은 아님. opportunity 9개 / task 1개 / P=3 한계 명시.
> "No strict reversals or tie-emergence were observed in the limited eICU lean setting (3 perturbations, 9 pairwise opportunities), providing corroborative but low-power evidence of rank stability."

### 5. 🟢 Prevalence 차이는 약점+강점 둘 다
- 약점: exact magnitude comparability 어려움.
- 강점: 다른 label regime에서도 P4는 크게, P7은 작게 → mechanism transport 증거.
- "The prevalence mismatch limits quantitative comparability, but the qualitative driver pattern persists across substantially different label regimes."

### 6. 🟡 가장 큰 남은 reviewer objection: "P4 = domain shift?"
eICU가 줄여줬지만 안 없앰. 필요: literature evidence that MICU-only / mixed-ICU choice 갈리는 paper 사례 + "alternate task"가 아니라 "plausible benchmark cohort choice"라는 근거.

### 7. 🟢 다음 실험은 **near-tied competitor만** — 10 seeds는 안 됨
지금 정보 부족: "Vaso의 0 strict reversal이 진짜 robustness인가, model gap protection 효과인가?" near-tied가 답함. 10 seeds는 precision만 올림 (low ROI).

## Red Flag Check (final)
1. ⚠️ eICU를 external validation으로 부르지 말 것 → lean external replication
2. ⚠️ P7을 external null로 단정 X → small / minor / non-load-bearing
3. ⚠️ H3 조용히 빼지 말 것 → failed prereg result로 남기기
4. ⚠️ eICU 0/9 강한 rank claim X → supportive only
5. ⚠️ P4를 minor tweak 표현 X → plausibility는 literature로

## Verdict & Action priority

| Field | Content |
|-------|---------|
| **Verdict** | **STRONG method story, with disciplined claim scope** |
| **Top priority** | **Narrative surgery + metric cleanup** (실험보다 글쓰기) |
| **Optional next exp** | Near-tied competitor stress test on MIMIC AKI/Vaso |
| **Defer** | 10 seeds (low ROI now) |

## Required edits (mandatory)
- H3 = failed prereg explicit
- eICU → "partial/mechanistic external replication"
- P7 → "minor, not load-bearing"
- strict reversal / tie emergence / AUROC delta 분리 보고
- Automated 🟡/🟢 verdict 제거
- Prevalence mismatch 한계+강점 둘 다 보고
