# Round 3 Review (GPT-5.4 xhigh via Codex MCP, same thread)

- threadId: `019dceea-1c66-7e90-8fd9-a026169452b4`
- date: 2026-04-27

## Scores
| Dim | Score |
|-----|-------|
| Problem Fidelity | 9/10 |
| Method Specificity | 8/10 |
| Contribution Quality | 9/10 |
| Frontier Leverage | 9/10 |
| Feasibility | 9/10 |
| Validation Focus | 8/10 |
| Venue Readiness | 8/10 |
| **Overall** | **8.7/10** |
| **Verdict** | **REVISE** (very close) |

## All Checks Pass
- Problem Anchor preserved: ✓
- Dominant contribution sharper: ✓
- Method simpler: ✓
- Frontier leverage appropriate: ✓
- No major missing mechanism, no weak training signal, no weak integration, no remaining drift, no remaining unnecessary complexity.

## Remaining Statistical Hardening
1. **IMPORTANT — H2 null preservation**. Pure size-matched random-subset null may be too weak (does not preserve plausible-cohort structure).
   - Fix: keep current null + add a stratified sensitivity null preserving outcome prevalence + ICU-type proportion.
2. **MINOR — Tie tolerance**. Exact AUROC equality won't happen; without ε, numerical jitter creates artificial reversals.
   - Fix: pre-register ε = 1e-3, define `ord = 0` when `|ΔAUROC| < ε`.
3. **IMPORTANT — Leave-one-perturbation-out (LOPO) robustness**. With 7 perturbations, one strong filter could drive H1/H2.
   - Fix: report LOPO summary for PRRR and H1 ratio; cheap (no extra fits needed).

## Drift Warning: NONE.
## Modernization Opportunities: NONE.
