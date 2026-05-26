# Ed Review: NARRATIVE_REPORT.md (Round 1)

- **Date**: 2026-04-27
- **Phase**: Results / Pre-meeting diagnostic
- **Verdict**: **NEEDS_WORK** — "강한 MIMIC-IV empirical audit case study, 약한 일반화 claim"
- **Target artifact**: `NARRATIVE_REPORT.md`
- **Reviewer thread**: Codex MCP `019dd938-f720-71f3-a178-7db5cf8cbebc` (GPT-5.4 xhigh + Edward Choi persona via base-instructions)

## Reframing
> 진짜 질문은 "audit tool이 그럴듯한가?"가 아닙니다.
> **"cohort definition이 public EHR benchmark의 hidden variable인가? 그리고 그 효과가 model choice보다 큰가, 혹은 최소한 paper-to-paper 비교를 무효화할 정도로 큰가?"**

## Critical Feedback (severity-ordered)

### 1. 🔴 [Generalization / dataset-specific] — General claim 근거 부족
1 dataset / 2 tasks / 7 perturbations로는 "public EHR benchmark audit" 일반화 안 됩니다. **"Tool paper" 아니라 "MIMIC case study + reusable protocol"로 framing 다운스코프** 해야 함. eICU 없으면 큰 claim 방어 안 됨.

### 2. 🔴 [Orthogonal decomposition / possible cheating] — P7 readmission load-bearing → leakage 즉각 점검
**가장 위험**. 만약 split이 stay-level이면 P7 (include readmissions) 결과는 cohort perturbation이 아니라 **same-patient train/test leakage** 효과일 수 있음. 그럼 vasopressor size-matched 결과 무너짐.

미팅 전 명시 필수:
- patient-level split 사용 여부
- patient-clustered bootstrap 여부
- same-patient cross-split leakage zero 여부

### 3. 🔴 [Orthogonal decomposition + Hypothesis-then-verify] — Mechanism 섞여있음, causal claim 금지
P4 medical-ICU only는 cohort definition만이 아님. 동시에 service mix shift / case severity / measurement density / intervention prevalence shift. LOPO로 "P4 load-bearing"이라 한 건 **descriptive only, NOT causal attribution**.

진짜 필요: **train/test 2x2 분해**
- train default / test default
- train perturbed / test default
- train default / test perturbed
- train perturbed / test perturbed

→ "학습 분포 변화 때문" vs "평가 cohort difficulty" vs "둘 다" 분리 가능.

### 4. 🟡 [Upper-bound] — PRRR 낮음 ≠ robustness, ceiling effect일 수 있음
3 모델이 이미 well-separated (XGB > MLP > LogReg consistently)면 PRRR=0 또는 0.0952는 robustness가 아니라 **ceiling effect**. 필요:
- pairwise baseline margin 표
- exact reversal count
- "reversal requires >x AUROC-point shift" threshold view
- near-tied competitor 1-2개 추가

### 5. 🟡 [Hypothesis-then-verify] — Size-matching 1회 = mechanistic claim 무리
"most was sample-size driven"은 단정. 대안: prevalence/case-mix/subsampling randomness/readmission composition/unit composition. PRRR이 size-matching에서 *증가*한 건 이미 "순수 N 효과만 아님" 신호. **여러 random replicates** 필수.

### 6. 🟡 [Cost-benefit] — Null-A 약한데 결론 강함
"100% training-side cohort effect" → 과장. 그 null이 말한 건: well-separated fixed predictions에서 evaluation-row resampling만으론 rank flip 안 남. 이건 expected. 표현: **"evaluation-side row resampling alone is insufficient to explain the observed reversals"** 정도로.

### 7. 🟡 [Handwavy / faux precision] — PRRR 해상도 불투명
0.0952 같은 숫자가 실제로는 "2 reversals out of 21 opportunities"인지 알 수 없음. 가짜 정밀도. 필수: exact numerator/denominator, pairwise reversal matrix, PRRR CI.

### 8. 🟡 [So what? / Cost-benefit] — Ratio만으로 부족
6.84× 드라마틱한데 몇 AUROC point? 0.002→0.014인지 0.02→0.14인지 완전히 다른 이야기. **absolute delta + pairwise margin** 같이.

### 9. 🟡 [Cost-benefit] — Tool story 과포장
CPL+PRRR+RSAP+Null-A+LOPO+hashing → "강해 보이는 게 아니라 불안해 보임" / "핵심 약해서 acronym으로 무장하나?". 과학적 핵심 1개:
> **cohort definition은 absolute discrimination을 흔들지만, ranking은 생각보다 안 흔들린다. 단 일부 perturbation은 예외.**

나머지는 supporting infra로.

### 10. 🟢 [Generalization + Handwavy] — 7 perturbations 정당화 약함
citation 있어도 부족. literature matrix + 각 perturbation의 benchmark 빈도 + "plausible"의 operational definition.

### 11. 🟢 [Generalization] — AUROC only
prevalence/case mix 바뀌므로 AUROC만으론 impact 왜곡 가능. AUPRC + calibration slope/Brier 최소 1개.

## Red Flag Check (미팅 전 5)
1. ⚠️ patient-level split? — **즉시 점검** (가장 위험)
2. ⚠️ patient-clustered bootstrap? — CI 신뢰도
3. ⚠️ P7 leakage-free? — 명시 못 하면 공격받음
4. ⚠️ exact reversal counts? — 없으면 PRRR 공중에 뜸
5. ⚠️ claim scope를 MIMIC case study로 낮출 준비? — 없으면 generalization에서 맞음

## 미팅에서 과장 금지 문장
- "Null이 100% training-side effect를 증명했다"
- "sample size가 대부분 원인이다"
- "architecture ranking은 generally stable하다"
- "public EHR benchmarks 전반에 적용된다"

## Verdict & Next Steps

| Field | Content |
|-------|---------|
| **Verdict** | **NEEDS_WORK** |
| **Top priority** | **patient-level split 점검 → P7 leakage 가능성 즉시 해결** |
| **Verification experiment** | (1) GroupShuffleSplit by subject_id로 M2 + M3 재실행, (2) train/test 2x2 perturbation 분해 (P4, P7만이라도) |

## Recommended student opening (미팅용)
> "저희의 가장 강한 결론은 ranking stability가 아니라, **cohort definition이 absolute AUROC comparability를 깨는 hidden variable**이라는 점입니다. 다만 그 메커니즘은 sample size, case mix, readmission structure가 섞여 있어 현재 분해 중이며, generalization은 MIMIC beyond에서 추가 검증이 필요합니다."
