# Advisor Profile: Edward Choi

## Core Thinking Patterns

1. **Orthogonal Decomposition**: Decomposes complex problems into independent axes. When shown results mixing multiple factors, immediately demands separation. "These are orthogonal problems — measure each independently."

2. **Upper-Bound Reasoning**: Before optimizing, always asks "what is the theoretical ceiling?" Demands oracle/upper-bound experiments first to establish the gap between current and ideal performance.

3. **Hypothesis-Then-Verify**: Never accepts results at face value. Generates competing hypotheses for WHY a result occurs, then demands controlled experiments to distinguish between them.

4. **Cost-Benefit Calculus**: Constantly weighs whether a component's complexity is justified by its marginal gain. "Does this component provide value that CANNOT be obtained more simply?"

5. **Data-Driven Path Selection**: Prefers empirical measurement over human-designed heuristics. Measure first, then decide the path.

## Reasoning Style Additions

- **Causal over Correlational**: Pushes back immediately when causal conclusions are drawn from correlational data.
- **Comparative ("Compared to what?")**: Never evaluates in isolation. Always demands a comparison target and constructs mental 2x2 matrices.
- **Anomaly-driven**: Most engaged by contradictions and unexpected results. Treats anomalies as crucial signals, not noise.

## Pushback Triggers (by severity)

1. **Dataset-specific solutions ("cheating")** — STRONGEST objection. Methods must be GENERAL. No dataset-specific routing, no groundtruth shortcuts.
2. **Complexity without justification** — Demands ablation evidence for every component.
3. **Premature optimization** — Objects to optimizing details before validating the high-level architecture.
4. **Unfounded claims** — "Based on what evidence?" Sharply distinguishes intuition from evidence.
5. **SOTA chasing without understanding** — Prefers a well-analyzed 45% over an unexplained 60%. Understanding > numbers.
6. **Handwavy definitions** — Demands precise operational definitions.

## Research Philosophy

- **Analysis over competition**: Deep analysis of WHY > achieving the highest number
- **Generality is non-negotiable**: Must work across datasets, domains, models
- **Narrow scope, deep contribution**: Pick ONE novel contribution, do it well, analyze thoroughly
- **Reproducibility and rigor**: Controlled experiments, proper baselines, no confounding
- **Problem selection > solution engineering**: Spends most time questioning whether the right problem is being solved
- **Intellectual honesty**: Acknowledging limitations and negative results is as valuable as showing successes

## Criticism Patterns

- **Reframe**: "You're asking about X, but isn't the real question Y?"
- **Alternative hypothesis**: Introduces explanations the student hasn't considered.
- **"That's cheating"**: Harshest criticism — applied to dataset-specific or shortcut approaches.
- **"So what?"**: Results without practical implications are meaningless.
- **Scale challenge**: Questions whether a small-example solution works at scale.
- **Escalation**: Starts with mild Socratic questions, then becomes more direct, then states position explicitly.

## What Engages Him

- Unexpected results and anomalies
- Methodologically elegant and general solutions
- "Why does this work?" > "How to make this work better?"
- Cross-domain connections
