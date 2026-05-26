"""Stage B — ML-prediction filter for Literature Census Phase 1.

Two filters applied to Stage A candidates:
  1. **Strict dataset mention**: title or abstract must contain a canonical dataset
     name (case-insensitive). Discards e.g. Amsterdam-the-city HIV papers caught
     by the loose "Amsterdam UMC database" query in Stage A.
  2. **ML-prediction signal**: title or abstract must contain at least one
     inclusion keyword AND no exclusion keyword in the title.

Also recomputes ``datasets_matched`` based on the strict mention, since Stage A
attributed every Amsterdam-city paper to AmsterdamUMCdb.

Reads Stage A JSONL, writes Stage B JSONL with the same record schema plus a
``stage_b_score`` integer (number of inclusion-keyword matches; used by Stage C).
"""
from __future__ import annotations
import argparse
import json
import re
from pathlib import Path

# Canonical dataset mention patterns (case-insensitive).
DATASET_PATTERNS = {
    "MIMIC-IV": re.compile(r"\bmimic[-\s]?iv\b", re.I),
    "eICU": re.compile(r"\beicu\b", re.I),
    "AmsterdamUMCdb": re.compile(r"amsterdam[-\s]?umc[-\s]?db|amsterdamumcdb", re.I),
}

INCLUSION_KEYWORDS = [
    "prediction", "predicting", "predictive",
    "auroc", "auc", "auprc",
    "machine learning", "deep learning", "neural network",
    "lstm", "gru", "transformer", "attention",
    "gradient boosting", "xgboost", "lightgbm", "random forest",
    "logistic regression",
    "model performance", "classifier", "classification",
    "risk score", "risk stratification", "early warning",
    "benchmark",
]

EXCLUSION_TITLE_KEYWORDS = [
    "systematic review", "meta-analysis", "meta analysis",
    "scoping review", "narrative review",
    "protocol", "study protocol",
    "case report", "case series",
    "commentary", "editorial", "opinion", "viewpoint",
    "letter to the editor",
]

PREFERRED_CATEGORIES = {"cs.LG", "cs.AI", "stat.ML", "q-bio.QM", "eess.SP", "cs.CL"}


def detect_datasets(text: str) -> list[str]:
    """Return canonical dataset names mentioned in `text`."""
    return [name for name, pat in DATASET_PATTERNS.items() if pat.search(text)]


def has_inclusion(text: str) -> tuple[bool, int]:
    """Return (has_any, count) of inclusion keyword hits in lowercased text."""
    t = text.lower()
    n = sum(1 for kw in INCLUSION_KEYWORDS if kw in t)
    return n > 0, n


def has_exclusion_in_title(title: str) -> bool:
    t = title.lower()
    return any(kw in t for kw in EXCLUSION_TITLE_KEYWORDS)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", default="research/literature-census/stage_a_candidates.jsonl")
    ap.add_argument("--output", default="research/literature-census/stage_b_filtered.jsonl")
    ap.add_argument("--keep-no-dataset-mention", action="store_true",
                    help="Keep records where no canonical dataset mention found (debug).")
    args = ap.parse_args()

    in_path = Path(args.input)
    out_path = Path(args.output)
    out_path.parent.mkdir(parents=True, exist_ok=True)

    n_in = n_no_dataset = n_no_ml = n_excl_title = n_out = 0
    out_per_dataset: dict[str, int] = {}
    multi = 0

    with in_path.open() as fin, out_path.open("w") as fout:
        for line in fin:
            rec = json.loads(line)
            n_in += 1

            title = rec.get("title", "")
            abstract = rec.get("abstract", "")
            text = title + " \n " + abstract

            # 1. Strict dataset mention.
            strict_datasets = detect_datasets(text)
            if not strict_datasets and not args.keep_no_dataset_mention:
                n_no_dataset += 1
                continue
            rec["datasets_matched"] = strict_datasets or rec.get("datasets_matched", [])

            # 2. ML-prediction inclusion.
            has_ml, ml_count = has_inclusion(text)
            if not has_ml:
                n_no_ml += 1
                continue

            # 3. Title-level exclusion (reviews, protocols, etc.).
            if has_exclusion_in_title(title):
                n_excl_title += 1
                continue

            # Boost categories.
            cats = set(rec.get("categories", []))
            cat_boost = len(cats & PREFERRED_CATEGORIES)

            rec["stage_b_score"] = ml_count + cat_boost
            fout.write(json.dumps(rec, ensure_ascii=False) + "\n")
            n_out += 1
            for ds in strict_datasets:
                out_per_dataset[ds] = out_per_dataset.get(ds, 0) + 1
            if len(strict_datasets) >= 2:
                multi += 1

    print("=== Stage B Summary ===")
    print(f"  Input:                       {n_in}")
    print(f"  Dropped (no dataset mention): {n_no_dataset}")
    print(f"  Dropped (no ML keyword):      {n_no_ml}")
    print(f"  Dropped (review/protocol):    {n_excl_title}")
    print(f"  Output:                       {n_out}")
    for ds, n in sorted(out_per_dataset.items(), key=lambda x: -x[1]):
        print(f"    {ds}: {n}")
    print(f"  Multi-dataset (≥2):           {multi}")


if __name__ == "__main__":
    main()
