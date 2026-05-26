"""Stage D — PDF fetch + Codex MCP structured extraction.

For each top-N paper from Stage C (or an explicit `--ids` list):
  1. Download PDF via `arxiv_fetch.py download`.
  2. Convert PDF → text via pypdf (first ~25 pages, truncate at 80k chars to fit
     Codex context window).
  3. Build a Codex MCP prompt = `codex_extract_prompt.txt` + paper id/title +
     extracted text.
  4. Codex returns a single JSON object; save to
     `research/literature-census/papers/<arxiv_id>.json`.

This script *prepares* the prompts and writes them to a manifest. Codex MCP
itself is invoked one paper at a time by the orchestrator (the parent agent),
because the MCP server expects a single conversation per call.

Usage:
  # Prepare prompts for top-5 (schema sanity test)
  python3 scripts/census/extract_with_codex.py --ids 1907.09538 2005.12833 2307.02028 2510.24500 2306.05109

  # Prepare prompts for all top-N from Stage C
  python3 scripts/census/extract_with_codex.py --from-stage-c --top-n 50

Outputs a manifest at `research/literature-census/stage_d_manifest.jsonl` where
each line has fields:
  - paper_id, title, prompt_path, text_chars, status ("ready"|"pdf_failed"|"text_failed")
"""
from __future__ import annotations
import argparse
import json
import subprocess
import sys
import time
from pathlib import Path

ARXIV_FETCH = Path("/root/medical_AI/hkh/github/Auto-claude-code-research-in-sleep/tools/arxiv_fetch.py")
PROMPT_TEMPLATE = Path(__file__).parent / "codex_extract_prompt.txt"
PDF_DIR = Path("research/literature-census/pdfs")
PROMPT_DIR = Path("research/literature-census/prompts")
OUT_DIR = Path("research/literature-census/papers")
MAX_TEXT_CHARS = 80_000
MAX_PDF_PAGES = 30


def load_records(stage_c_path: Path) -> dict[str, dict]:
    """Return dict arxiv_id -> Stage C record."""
    recs = {}
    for line in stage_c_path.open():
        r = json.loads(line)
        recs[r["id"]] = r
    return recs


def download_pdf(paper_id: str, delay: float = 1.0) -> Path | None:
    PDF_DIR.mkdir(parents=True, exist_ok=True)
    cmd = ["python3", str(ARXIV_FETCH), "download", paper_id,
           "--dir", str(PDF_DIR), "--delay", str(delay)]
    proc = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
    if proc.returncode != 0:
        print(f"  ! download failed for {paper_id}: {proc.stderr[:200]}", file=sys.stderr)
        return None
    pdf = PDF_DIR / f"{paper_id}.pdf"
    return pdf if pdf.exists() else None


def pdf_to_text(pdf_path: Path, max_pages: int = MAX_PDF_PAGES) -> str | None:
    try:
        from pypdf import PdfReader
    except ImportError:
        print("  ! pypdf not installed", file=sys.stderr)
        return None
    try:
        reader = PdfReader(str(pdf_path))
        n = min(len(reader.pages), max_pages)
        parts = []
        for i in range(n):
            try:
                parts.append(reader.pages[i].extract_text() or "")
            except Exception as e:
                print(f"  ! page {i} extract failed: {e}", file=sys.stderr)
        return "\n".join(parts)
    except Exception as e:
        print(f"  ! pdf_to_text failed for {pdf_path.name}: {e}", file=sys.stderr)
        return None


def build_prompt(template: str, rec: dict, text: str) -> str:
    header = f"arXiv ID: {rec['id']}\nTitle: {rec.get('title','')}\n\n"
    truncated = text[:MAX_TEXT_CHARS]
    if len(text) > MAX_TEXT_CHARS:
        truncated += f"\n\n[TRUNCATED at {MAX_TEXT_CHARS} chars; original {len(text)}]"
    return template + header + truncated


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage-c", default="research/literature-census/stage_c_ranked.jsonl")
    ap.add_argument("--from-stage-c", action="store_true",
                    help="Use top-N from Stage C (default).")
    ap.add_argument("--top-n", type=int, default=50)
    ap.add_argument("--ids", nargs="+", help="Explicit arXiv IDs (overrides --from-stage-c).")
    ap.add_argument("--manifest", default="research/literature-census/stage_d_manifest.jsonl")
    ap.add_argument("--delay", type=float, default=1.1)
    args = ap.parse_args()

    template = PROMPT_TEMPLATE.read_text()
    stage_c_recs = load_records(Path(args.stage_c)) if Path(args.stage_c).exists() else {}

    if args.ids:
        targets = []
        for pid in args.ids:
            if pid in stage_c_recs:
                targets.append(stage_c_recs[pid])
            else:
                targets.append({"id": pid, "title": "(unknown — not in Stage C)",
                                "datasets_matched": [], "year": None})
    else:
        if not stage_c_recs:
            print("No Stage C records and no --ids provided.", file=sys.stderr)
            sys.exit(1)
        selected = [r for r in stage_c_recs.values() if r.get("stage_d_selected")]
        if len(selected) < args.top_n:
            # Fall back to the top-N by priority_score.
            selected = sorted(stage_c_recs.values(),
                              key=lambda r: -r.get("priority_score", 0))[:args.top_n]
        targets = selected

    PROMPT_DIR.mkdir(parents=True, exist_ok=True)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    manifest_path = Path(args.manifest)
    manifest_path.parent.mkdir(parents=True, exist_ok=True)

    manifest = []
    print(f"Preparing prompts for {len(targets)} papers...")
    for i, rec in enumerate(targets, 1):
        pid = rec["id"]
        print(f"  [{i}/{len(targets)}] {pid} ...", end=" ", flush=True)
        out_json = OUT_DIR / f"{pid}.json"
        if out_json.exists():
            print("already extracted, skip")
            manifest.append({"paper_id": pid, "status": "already_extracted",
                             "output_json": str(out_json)})
            continue

        pdf = download_pdf(pid, delay=args.delay)
        if pdf is None:
            print("PDF FAIL")
            manifest.append({"paper_id": pid, "status": "pdf_failed"})
            continue

        text = pdf_to_text(pdf)
        if not text or len(text.strip()) < 500:
            print(f"TEXT FAIL (len={len(text or '')})")
            manifest.append({"paper_id": pid, "status": "text_failed",
                             "pdf_path": str(pdf)})
            continue

        prompt = build_prompt(template, rec, text)
        prompt_path = PROMPT_DIR / f"{pid}.txt"
        prompt_path.write_text(prompt)
        print(f"ready ({len(text)} chars)")
        manifest.append({
            "paper_id": pid,
            "title": rec.get("title", ""),
            "datasets_matched": rec.get("datasets_matched", []),
            "year": rec.get("year"),
            "priority_score": rec.get("priority_score"),
            "prompt_path": str(prompt_path),
            "pdf_path": str(pdf),
            "text_chars": len(text),
            "output_json": str(out_json),
            "status": "ready",
        })
        time.sleep(args.delay)

    with manifest_path.open("w") as f:
        for m in manifest:
            f.write(json.dumps(m, ensure_ascii=False) + "\n")

    print(f"\n=== Stage D manifest written: {manifest_path} ===")
    from collections import Counter
    c = Counter(m["status"] for m in manifest)
    for status, n in c.most_common():
        print(f"  {status}: {n}")


if __name__ == "__main__":
    main()
