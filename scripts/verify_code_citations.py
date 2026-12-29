#!/usr/bin/env python3
"""
Veri-Fly Read-Only Code Citation Verifier & Notebook Mirror Tool.

Zero execution of target repository code. Uses Python standard library only.

Usage:
  1) Dump .ipynb files into read-only line-numbered .cells.py mirrors:
       python verify_code_citations.py --dump-notebooks /path/to/repo

  2) Verify cited file paths, 1-based line ranges, snippets, and SHA-256 hashes:
       python verify_code_citations.py --repo /path/to/repo --findings findings.json

Expected findings.json format (list of dicts or {"findings": [...]}):
  [
    {
      "id": "F1",
      "file": "src/analysis.py",
      "start_line": 42,
      "end_line": 48,
      "snippet": "optional verbatim substring expected within start_line..end_line"
    }
  ]
"""

import argparse
import hashlib
import json
import os
import sys
from pathlib import Path


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def dump_notebooks(repo_dir: Path) -> int:
    count = 0
    for nb_path in sorted(repo_dir.rglob("*.ipynb")):
        if ".ipynb_checkpoints" in nb_path.parts:
            continue
        try:
            nb = json.loads(nb_path.read_text(encoding="utf-8", errors="replace"))
        except Exception as exc:
            print(f"[WARN] Could not parse {nb_path}: {exc}", file=sys.stderr)
            continue
        out_lines = []
        for idx, cell in enumerate(nb.get("cells", [])):
            ctype = cell.get("cell_type", "unknown")
            out_lines.append(f"# ===== CELL {idx} ({ctype}) =====")
            src = cell.get("source", [])
            if isinstance(src, list):
                src_text = "".join(src)
            else:
                src_text = str(src)
            if ctype == "markdown":
                for line in src_text.splitlines():
                    out_lines.append(f"# {line}")
            else:
                out_lines.extend(src_text.splitlines())
            out_lines.append("")
        mirror_path = nb_path.with_suffix(".ipynb.cells.py")
        mirror_path.write_text("\n".join(out_lines) + "\n", encoding="utf-8")
        count += 1
    print(f"Exported {count} notebook(s) to read-only .ipynb.cells.py mirrors.")
    return 0


def verify_findings(repo_dir: Path, findings_path: Path, write_verified: str | None = None) -> int:
    raw = json.loads(findings_path.read_text(encoding="utf-8"))
    items = raw["findings"] if isinstance(raw, dict) and "findings" in raw else raw
    if not isinstance(items, list):
        print("[ERROR] findings.json must be a JSON list or an object with a 'findings' list.", file=sys.stderr)
        return 2

    errors = []
    verified = []
    for i, item in enumerate(items):
        fid = item.get("id", f"item_{i+1}")
        rel = item.get("file", "")
        s_line = item.get("start_line")
        e_line = item.get("end_line", s_line)
        snippet = item.get("snippet", "")

        if not rel or not isinstance(s_line, int) or not isinstance(e_line, int):
            errors.append(f"{fid}: missing valid 'file', 'start_line', or 'end_line'")
            continue

        target = (repo_dir / rel).resolve()
        try:
            target.relative_to(repo_dir.resolve())
        except ValueError:
            errors.append(f"{fid}: path escapes repo root ({rel})")
            continue

        if not target.is_file():
            errors.append(f"{fid}: file not found ({rel})")
            continue

        lines = target.read_text(encoding="utf-8", errors="replace").splitlines()
        if s_line < 1 or e_line < s_line or e_line > len(lines):
            errors.append(f"{fid}: line range {s_line}..{e_line} out of bounds (file has {len(lines)} lines)")
            continue

        excerpt = "\n".join(lines[s_line - 1 : e_line])
        if snippet:
            norm_excerpt = " ".join(excerpt.split())
            norm_snippet = " ".join(snippet.split())
            if norm_snippet not in norm_excerpt:
                errors.append(f"{fid}: snippet mismatch in {rel}:L{s_line}-{e_line}")
                continue

        rec = dict(item)
        rec["sha256"] = sha256_file(target)
        rec["verified_excerpt"] = excerpt
        verified.append(rec)

    if write_verified:
        Path(write_verified).write_text(json.dumps(verified, indent=2, ensure_ascii=False), encoding="utf-8")

    print(f"Checked {len(items)} finding(s): {len(verified)} PASS, {len(errors)} ERROR(S).")
    for err in errors:
        print(f"  [FAIL] {err}", file=sys.stderr)
    return 0 if not errors else 1


def main() -> int:
    ap = argparse.ArgumentParser(description="Veri-Fly read-only code citation verifier.")
    ap.add_argument("--dump-notebooks", type=str, help="Export .ipynb files in repo to .ipynb.cells.py mirrors.")
    ap.add_argument("--repo", type=str, help="Path to local read-only source repository.")
    ap.add_argument("--findings", type=str, help="Path to JSON file containing code findings to verify.")
    ap.add_argument("--out", type=str, help="Optional output path for verified JSON with SHA-256 and excerpts.")
    args = ap.parse_args()

    if args.dump_notebooks:
        return dump_notebooks(Path(args.dump_notebooks))

    if args.repo and args.findings:
        return verify_findings(Path(args.repo), Path(args.findings), args.out)

    ap.print_help()
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
