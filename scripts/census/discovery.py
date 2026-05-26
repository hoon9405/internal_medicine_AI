"""Stage A — arXiv broad discovery for Literature Census Phase 1.

Search arXiv for papers using each of MIMIC-IV, eICU, AmsterdamUMCdb. Dedupe by
arXiv ID. Emit JSONL where each line is a unique candidate.

Reuses `tools/arxiv_fetch.py` (no auth, ~1 RPS).
"""
from __future__ import annotations
import argparse
import json
import re
import subprocess
import sys
import time
from pathlib import Path

ARXIV_FETCH = Path("/root/medical_AI/hkh/github/Auto-claude-code-research-in-sleep/tools/arxiv_fetch.py")

QUERIES = {
    "MIMIC-IV": [
        "MIMIC-IV",
        "MIMIC IV",
        "MIMIC-IV prediction",
        "MIMIC-IV machine learning",
        "MIMIC-IV deep learning",
        "MIMIC-IV ICU mortality",
        "MIMIC-IV AKI",
        "MIMIC-IV sepsis",
    ],
    "eICU": [
        "eICU-CRD",
        "eICU Collaborative Research Database",
        "eICU machine learning",
        "eICU prediction model",
        "eICU mortality",
    ],
    "AmsterdamUMCdb": [
        "AmsterdamUMCdb",
        "Amsterdam UMCdb",
        "Amsterdam UMC database",
        "AmsterdamUMC machine learning",
    ],
}


def run_arxiv_search(query: str, max_results: int) -> list[dict]:
    """Invoke arxiv_fetch.py search and parse JSON output."""
    cmd = ["python3", str(ARXIV_FETCH), "search", query, "--max", str(max_results)]
    proc = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
    if proc.returncode != 0:
        print(f"  ! query failed ({proc.returncode}): {query} :: {proc.stderr[:200]}", file=sys.stderr)
        return []
    try:
        return json.loads(proc.stdout)
    except json.JSONDecodeError as e:
        print(f"  ! JSON parse failed for query {query}: {e}", file=sys.stderr)
        return []


def normalize_id(arxiv_id: str) -> str:
    """Canonical arXiv ID: strip 'arXiv:' prefix and version suffix."""
    s = arxiv_id.replace("arXiv:", "").strip()
    return re.sub(r"v\d+$", "", s)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--datasets", nargs="+", default=list(QUERIES.keys()),
                    choices=list(QUERIES.keys()),
                    help="Which datasets to search.")
    ap.add_argument("--max-per-query", type=int, default=200,
                    help="arXiv API max results per query.")
    ap.add_argument("--output", default="research/literature-census/stage_a_candidates.jsonl",
                    help="Output JSONL path.")
    ap.add_argument("--sleep", type=float, default=1.1,
                    help="Seconds between arXiv API calls (default 1.1 = ~1 RPS).")
    args = ap.parse_args()

    out_path = Path(args.output)
    out_path.parent.mkdir(parents=True, exist_ok=True)

    candidates: dict[str, dict] = {}  # arxiv_id -> record
    total_queries = sum(len(QUERIES[ds]) for ds in args.datasets)
    q_i = 0

    for ds in args.datasets:
        print(f"\n=== {ds} ===")
        for q in QUERIES[ds]:
            q_i += 1
            print(f"  [{q_i}/{total_queries}] {q!r} ...", end=" ", flush=True)
            hits = run_arxiv_search(q, args.max_per_query)
            new_in_query = 0
            for h in hits:
                pid = normalize_id(h["id"])
                if pid in candidates:
                    candidates[pid].setdefault("datasets_matched", set()).add(ds)
                    candidates[pid].setdefault("matched_queries", set()).add(q)
                else:
                    candidates[pid] = {
                        "id": pid,
                        "title": h.get("title", "").strip(),
                        "authors": h.get("authors", []),
                        "abstract": h.get("abstract", "").strip(),
                        "published": h.get("published", ""),
                        "updated": h.get("updated", ""),
                        "categories": h.get("categories", []),
                        "pdf_url": h.get("pdf_url", ""),
                        "abs_url": h.get("abs_url", ""),
                        "datasets_matched": {ds},
                        "matched_queries": {q},
                    }
                    new_in_query += 1
            print(f"{len(hits)} hits, {new_in_query} new")
            time.sleep(args.sleep)

    # Serialize: convert sets to sorted lists.
    with out_path.open("w") as f:
        for pid, rec in candidates.items():
            rec["datasets_matched"] = sorted(rec["datasets_matched"])
            rec["matched_queries"] = sorted(rec["matched_queries"])
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")

    print(f"\n=== Summary ===")
    print(f"  Total unique arXiv IDs: {len(candidates)}")
    print(f"  Output: {out_path}")
    # Dataset coverage.
    from collections import Counter
    ds_counter: Counter = Counter()
    for rec in candidates.values():
        for ds in rec["datasets_matched"]:
            ds_counter[ds] += 1
    multi = sum(1 for rec in candidates.values() if len(rec["datasets_matched"]) > 1)
    for ds, n in ds_counter.most_common():
        print(f"  {ds}: {n} papers")
    print(f"  Multi-dataset (≥2): {multi} papers")


if __name__ == "__main__":
    main()
