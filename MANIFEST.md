# Output Manifest

| Path | Purpose | Stage |
|------|---------|-------|
| `idea-stage/LITERATURE_REPORT.md` | Phase-1 literature survey (~50 arXiv abstracts reviewed) | Stage 1 |
| `idea-stage/IDEA_REPORT.md` | 10 ranked ideas + Top-3 devil's advocate | Stage 1 |
| `research-wiki/papers/*.md` | 15 ingested papers (BEHRT, Med-BERT, EHRSHOT, Razavian-2025, Tadigotla-2026, CURA, etc.) | Stage 1 |
| `research-wiki/ideas/I001.md`–`I003.md` | Top-3 ideas with edges + provenance | Stage 1 |
| `research-wiki/gap_map.md` | 7 identified gaps (G1–G7) with adjacency to papers | Stage 1 |
| `research-wiki/graph/edges.jsonl` | 9 typed relationships across the wiki | Stage 1 |
| `refine-logs/round-{0..4}-*.md` | Per-round refinement + reviews (4 GPT-5.4 xhigh rounds) | Refinement |
| `refine-logs/score-history.md` | 7.1 → 7.7 → 8.7 → 9.1 score trajectory | Refinement |
| `refine-logs/FINAL_PROPOSAL.md` | Final READY (9.1/10) proposal | Refinement |
| `refine-logs/REVIEW_SUMMARY.md` | Round-by-round resolution log | Refinement |
| `refine-logs/REFINEMENT_REPORT.md` | Combined refinement report with raw reviewer responses | Refinement |
| `refine-logs/EXPERIMENT_PLAN.md` | Claim-driven experiment plan (B1–B5 blocks, M0–M5 milestones) | Planning |
| `refine-logs/EXPERIMENT_TRACKER.md` | Run-level tracker with priorities and decision gates | Planning |
| `refine-logs/PIPELINE_SUMMARY.md` | Pipeline-level integration summary | Planning |
| `refine-logs/PLANNING_GATE.md` | Pre-experiment-plan gate check | Planning |
| `pyproject.toml` | Python project metadata + dependencies | Stage 2 |
| `conf/perturbations_v1.toml` | Frozen P1–P7 Minimal Plausible perturbations | Stage 2 |
| `src/cpl/{spec,apply,cli}.py` | Cohort Perturbation Library implementation | Stage 2 |
| `src/rsap/{prrr,variance,nulls,lopo}.py` | Rank Stability Audit Protocol | Stage 2 |
| `src/models/{logreg,xgb,grud}.py` | 3 frozen public model wrappers | Stage 2 |
| `tests/test_*.py` | 25 unit tests, all passing | Stage 2 |
| `scripts/synthetic_demo.py` | M0 sanity check without MIMIC | Stage 2 |
| `HANDOFF.md` | Stage 3 deploy handoff (PhysioNet gating) | Stage 2/3 |
| `README.md` | Project overview | Stage 2 |
| `.aris/traces/idea-creator/20260427_run01/` | GPT-5.4 brainstorm + devil's-advocate trace | Stage 1 |

## What is NOT yet in this manifest (gated on PhysioNet)
- `results/full_run/` — actual MIMIC-IV / eICU-CRD AUROC tensors (Stage 3 output).
- `review-stage/AUTO_REVIEW.md` — GPT-5.4 review of Stage-3 results (Stage 4).
- `NARRATIVE_REPORT.md` — empirical narrative synthesizing Stages 3–4 (Stage 5).
- `paper/` — LaTeX draft (Workflow 3, optional).
