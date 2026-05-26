"""Stage C — Priority ranking for Literature Census Phase 1.

Composite score (no Semantic Scholar API; arXiv-internal signals only):

  score = stage_b_score                       # ML-keyword count from Stage B
        + 2 * (year >= 2023)                  # recency boost
        + 2 * has_github_in_abstract          # reproducible code signal
        + 3 * (len(datasets_matched) >= 2)    # audit-relevant: multi-dataset use
        + 1 * (was_replaced)                  # arXiv v2+ implies venue acceptance

Top-N selected for Stage D deep extraction; the rest are archived for Phase 2.

Reads Stage B JSONL, writes Stage C JSONL sorted descending by ``priority_score``
with the new score components recorded inline.
"""
from __future__ import annotations
import argparse
import json
import re
from pathlib import Path

GITHUB_PAT = re.compile(r"github\.com/[\w.\-]+/[\w.\-]+", re.I)
YEAR_PAT = re.compile(r"^(\d{4})")


def extract_year(rec: dict) -> int | None:
    pub = rec.get("published", "") or ""
    m = YEAR_PAT.match(pub)
    return int(m.group(1)) if m else None


def was_replaced(rec: dict) -> bool:
    """arXiv `updated` strictly later than `published` → at least one replacement."""
    p = (rec.get("published") or "")[:10]
    u = (rec.get("updated") or "")[:10]
    return bool(p) and bool(u) and u > p


def has_github(text: str) -> bool:
    return bool(GITHUB_PAT.search(text))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", default="research/literature-census/stage_b_filtered.jsonl")
    ap.add_argument("--output", default="research/literature-census/stage_c_ranked.jsonl")
    ap.add_argument("--top-n", type=int, default=50,
                    help="Cutoff for Stage D selection (annotate `stage_d_selected`).")
    args = ap.parse_args()

    in_path = Path(args.input)
    out_path = Path(args.output)

    recs: list[dict] = []
    for line in in_path.open():
        rec = json.loads(line)
        title = rec.get("title", "")
        abstract = rec.get("abstract", "")
        text = title + " \n " + abstract

        year = extract_year(rec)
        recency = 2 if (year is not None and year >= 2023) else 0
        gh = 2 if has_github(text) else 0
        multi = 3 if len(rec.get("datasets_matched", [])) >= 2 else 0
        repl = 1 if was_replaced(rec) else 0

        base = rec.get("stage_b_score", 0)
        score = base + recency + gh + multi + repl

        rec["year"] = year
        rec["has_github_link"] = bool(gh)
        rec["was_replaced"] = was_replaced(rec)
        rec["priority_score"] = score
        rec["score_components"] = {
            "stage_b_score": base,
            "recency_2023plus": recency,
            "github_link": gh,
            "multi_dataset": multi,
            "was_replaced": repl,
        }
        recs.append(rec)

    recs.sort(key=lambda r: (-r["priority_score"], -(r.get("year") or 0), r["id"]))

    for i, rec in enumerate(recs):
        rec["stage_d_selected"] = i < args.top_n

    out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open("w") as f:
        for rec in recs:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")

    print("=== Stage C Summary ===")
    print(f"  Input:     {len(recs)}")
    print(f"  Top-{args.top_n} selected for Stage D")
    print(f"  Output:    {out_path}")
    print()
    print(f"  --- Top 20 by priority_score ---")
    for r in recs[:20]:
        ds = ",".join(r.get("datasets_matched", []))
        gh = "GH" if r["has_github_link"] else "--"
        print(f"  {r['priority_score']:2d}  {r['id']:12s}  {r.get('year',' ?  '):>4}  {gh}  [{ds}]  {r['title'][:70]}")


if __name__ == "__main__":
    main()
