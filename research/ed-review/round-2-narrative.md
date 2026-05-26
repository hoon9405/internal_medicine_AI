# Ed Review: NARRATIVE_REPORT.md (Round 2)

- **Date**: 2026-04-29
- **Phase**: Round 2 — post-Round-1-actions
- **Verdict**: **NEEDS_WORK** but **방향은 맞음** ("더 믿을 만해졌고, 더 좁아졌다")
- **Reviewer thread**: same `019dd938-f720-71f3-a178-7db5cf8cbebc` (Edward Choi persona via Codex MCP)

## Reframing
> 이 audit의 가치는 "7개 perturbation이 다 중요하다"가 아니라, **겉보기로 중요해 보이는 perturbation 중 무엇이 진짜이고 무엇이 artifact인지 가려낸다**는 데 있습니다.

## Critical Feedback (severity-ordered)

### 1. 🟢 P7 artifact 확정 = **과학적으로 강점, marketing은 약점** (better science, smaller claim)
audit이 실제로 거짓 원인을 죽임 → method paper의 좋은 신호. 단, 새 위험: "P4가 진짜 cohort-definition noise인가, 아니면 그냥 domain shift인가?" → reviewer가 "Of course medical ICU only changes case mix. So what?" 공격 가능. **P4 살리려면 literature에서 이 restriction이 paper-to-paper에서 실제로 엇갈린다는 증거 필수.**

### 2. 🔴 AKI H3 → "supported"/"borderline" 표기 금지
size-matched ratio=1.07, LOPO_min=0.87 < 1 → **"attenuated / sensitivity-dependent / not robust under LOPO"** 로 보고. supported로 쓰면 credibility 잃음. 추천 문장:
> "For AKI, persistence after size-matching is attenuated and not robust to perturbation leave-one-out analysis under patient-level splitting."

오히려 이게 더 좋음 — **size-matching이 효과를 상당히 죽인다**도 중요 결과.

### 3. 🔴 Vaso PRRR=0.1111 (strict 0 reversals) → "rank reversal" 표현 금지
이건 reversal이 아니라 **ambiguity/tie fragility**. 분리 보고:
- Strict reversal rate = 0/45
- Tie-emergence / ambiguity rate = 5/45

해석: architecture ordering 안 뒤집힘, 그러나 perturbation 때문에 **모델 간 separation이 ε 이내로 무너짐** → benchmark가 우열을 안정적으로 구분하지 못함.

PRRR 하나로 밀지 말고 이 두 metric을 분리. 안 그러면 "So did the rank actually reverse or not?" 첫 질문에서 막힘.

### 4. 🔴 size-matching 자체가 active fault line (repeated 필수)
현재 narrative에서 가장 약한 고리. 단일 downsample 결과로 narrative 세우면 "Is your size-matched conclusion just one subsample draw?" — 맞는 질문. **다음 1순위 = repeated size-matching with multiple downsample seeds**.

### 5. 🟡 eICU는 중요하지만 *지금* 1순위 아님
"external generalization 없어서 약한가?" 보다 "**현재 MIMIC story가 내부적으로 안정적인가?**"가 먼저. Repeated size-matching이 internal stability 검증.

## Red Flag Check (미팅 전)
1. ⚠️ P4를 "slight cohort tweak"처럼 말하지 말 것 — domain shift로 보일 수 있음
2. ⚠️ AKI H3를 pass로 표기하지 말 것 — not robust
3. ⚠️ Vaso raw PRRR 0.1111을 reversal처럼 말하지 말 것 — ambiguity
4. ⚠️ "7 perturbations이 다 중요하다"로 framing 돌아가지 말 것
5. ⚠️ 다음 액션을 10 seeds로 잡지 말 것 — 순서 틀림

## Verdict & Next Steps

| Field | Content |
|-------|---------|
| **Verdict** | **NEEDS_WORK** (but right direction) |
| **Top priority** | **Repeated size-matching with patient-grouped, label/service-aware downsampling (multiple seeds)** |
| **Verification experiment** | Each replicate: Var ratio + strict reversal count + tie-emergence count + LOPO ratio_min. Distribution → if 흔들리면 H3 내려라; 유지되면 lean eICU 다음. |

### Action priority (advisor explicit ordering)
1. **Repeated size-matching** ← top
2. **eICU lean replication** (P4 중심)
3. **Near-tied competitor** (ranking ceiling check)
4. **10 seeds** (마지막)

### Recommended student opening (Round 2)
> "Our strongest result is not that many cohort tweaks matter, but that a leakage-aware audit can distinguish genuine cohort drivers from artifacts. In our MIMIC-IV ICU case study, P7 vanished under patient-level splitting, while P4 remained and was predominantly training-side."
