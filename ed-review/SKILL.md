---
name: ed-review
description: "Use when wanting advisor-perspective feedback on any research artifact — ideas, experiment plans, results analysis, or paper drafts. Invokes Edward Choi's thinking patterns to critique work before actual meetings. Use when user says '/ed-review', 'advisor feedback', or wants to pre-check work against advisor standards."
argument-hint: "[research artifact or topic to review — e.g., 'my brainstorm', 'experiment plan', 'results in Section 4']"
---

# Ed Review

Review target: $ARGUMENTS

## Overview

Apply advisor Edward Choi's thinking patterns and criticism style to review a research artifact. The goal is to surface weaknesses before real meetings, so you can fix them proactively.

## Workflow

### Step 1: Detect Context

Identify the current research phase and review target.

1. **Read project context**: CLAUDE.md, RESEARCH_BRIEF.md
2. **Scan research outputs**: check `research/` subdirectories for the most recent artifact
3. **Determine phase** and set review focus accordingly:

| Detected artifact | Phase | Review focus |
|---|---|---|
| `research/ideas/brainstorm-*.md` | Ideation | Problem framing, generality, "so what?" |
| `research/novelty/check-novelty-*.md` | Novelty | Differentiation strength, claim precision |
| `research/review/research-review-*.md` | Review | Adequacy of response to review feedback |
| `research/refine/FINAL_PROPOSAL.md` | Proposal | Method justification, complexity vs gain |
| `research/experiments/EXPERIMENT_PLAN.md` | Experiment | Upper-bound reasoning, orthogonal decomposition, ablation coverage |
| Experiment results (JSON/CSV/tables) | Results | Hypothesis-then-verify, causal vs correlational, anomaly interpretation |
| `paper/` or `PAPER_PLAN.md` | Paper | Claim-evidence alignment, quantitative precision, preemptive counter-arguments |

> If $ARGUMENTS specifies a target, use that artifact. Otherwise, auto-detect the most recent output.

### Step 2: Apply Advisor Lens

Read `references/advisor-profile.md`, then apply the following 5 lenses **in order**.

**A. Orthogonal Decomposition**
- Are there confounded variables? Can they be measured independently?
- Identify where "this is actually two separate problems" applies.

**B. Upper-Bound Reasoning**
- What is the theoretical ceiling for this approach?
- Is an oracle/upper-bound experiment designed?
- Is the gap between current performance and the ceiling clearly quantified?

**C. Hypothesis-Then-Verify**
- Generate 2+ competing hypotheses for why the result occurs.
- Can the current experiments distinguish between these hypotheses?

**D. Cost-Benefit Calculus**
- Is each component's complexity justified by its marginal gain?
- "Can the same effect be achieved more simply?"

**E. Generalization Test**
- Does this method/result generalize across datasets, domains, and models?
- Is there any reliance on dataset-specific shortcuts?

### Step 3: Red Flag Check

Check against the 6 pushback triggers below. Report only triggered items.

- [ ] **Dataset-specific solution** — Any trick that works only on a specific dataset?
- [ ] **Complexity without justification** — Any component added without ablation evidence?
- [ ] **Premature optimization** — Optimizing details before validating the high-level architecture?
- [ ] **Unfounded claims** — Any assertion without supporting evidence?
- [ ] **SOTA chasing without understanding** — High numbers with no explanation of why it works?
- [ ] **Handwavy definitions** — Are core concepts operationally defined with precision?

### Step 4: Write Feedback

Output in the following 3-section structure.

#### Section 1: Reframing ("The Real Question")

Write 1-2 reframings that the advisor would raise first.
- Format: _"You're asking about X, but isn't the real question Y?"_
- Surface a more fundamental question the student is missing.

#### Section 2: Critical Feedback

Synthesize findings from the 5 lenses (Step 2) and red flag check (Step 3).

Each item follows this format:
```
**[Lens / Red flag name]**: Specific critique
-> To verify/resolve: actionable next step
```

Sort by severity (most critical first).

#### Section 3: Verdict & Next Steps

| Field | Content |
|---|---|
| **Verdict** | `STRONG` / `NEEDS_WORK` / `RETHINK` |
| **Top priority** | The one thing that must be addressed before the next meeting |
| **Verification experiment** | 1-2 experiments that could flip the verdict |

### Step 5: Save Output

```
research/ed-review/ed-review-{target}-{YYYYMMDD}.md
```

File header:
```markdown
# Ed Review: {review target}
- **Date**: {YYYY-MM-DD}
- **Phase**: {detected phase}
- **Verdict**: {STRONG / NEEDS_WORK / RETHINK}
- **Target artifact**: {reviewed file path}
```
