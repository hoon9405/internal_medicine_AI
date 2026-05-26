# Round 2 Actions (in response to Round 2 ed-review)

## P0 (CRITICAL — narrative wording fixes; cheap)
- **B1**: AKI H3 → "attenuated / not robust" (NOT "supported" or "borderline").
- **B2**: Vaso raw PRRR 0.1111 → split into "strict reversal rate" + "tie-emergence/ambiguity rate" everywhere.
- **B3**: Reorient headline framing — "audit distinguishes genuine drivers from artifacts" (P7 vanished, P4 remains, P4 is train-side dominant).
- **B4**: Add P4-as-genuine-perturbation defense: literature note showing that medical-ICU-only restriction is genuinely common in benchmark papers (otherwise advisor's "of course MICU changes case mix" attack lands).

## P1 (HIGH — top priority verification experiment)
- **B5 Repeated size-matching**:
  - 5 patient-grouped downsample seeds (42, 43, 44, 45, 46).
  - For each replicate compute: Var ratio + strict reversal count + tie-emergence count + LOPO ratio_min.
  - Report as a *distribution*, not a single number.
  - If results swing across seeds → H3 must be downgraded further.
  - If stable → unlocks Round 3 (eICU lean replication).

## P2 (MEDIUM)
- **B6**: After repeated size-matching, lean eICU AKI replication focused on P4 (advisor explicit: "P4 중심의 lean replication").
- **B7**: Near-tied competitor model — addresses ceiling-effect concern.

## P3 (LOW — defer)
- **B8**: 10 seeds + 5 eval folds — advisor: "premature optimization at this stage."

## Execution plan (this session)
1. B1+B2+B3 narrative wording → immediate edits.
2. B5 repeated size-matching → modified script + run.
3. After B5: invoke `/ed-review` Round 3.
4. B4 + B6 + B7 → Round 4+ depending on B5 outcome.
