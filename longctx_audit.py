#!/usr/bin/env python3
"""LongCtx Audit — whole-codebase security audit in ONE Savant request.

No chunking, no RAG, no embeddings: the entire repository is packed into a
single prompt so the model can trace auth paths and trust boundaries across
files that never appear together in a retrieved chunk.
"""
import argparse, os, sys, json, urllib.request
from pathlib import Path

SKIP_DIRS = {".git","node_modules","dist","build","__pycache__",".venv","vendor"}
TEXT_EXT = {".py",".js",".ts",".tsx",".jsx",".sol",".rs",".go",".java",".rb",".php",".c",".h",".cpp",".md",".json",".toml",".yaml",".yml"}

def pack(root: Path, max_chars: int) -> tuple[str, list[str]]:
    parts, files, total = [], [], 0
    for p in sorted(root.rglob("*")):
        if any(d in p.parts for d in SKIP_DIRS) or not p.is_file() or p.suffix not in TEXT_EXT:
            continue
        try: text = p.read_text(errors="ignore")
        except OSError: continue
        rel = str(p.relative_to(root))
        chunk = f"\n===== FILE: {rel} =====\n{text}\n"
        if total + len(chunk) > max_chars: continue
        parts.append(chunk); files.append(rel); total += len(chunk)
    return "".join(parts), files

PROMPT = """You are a senior security auditor. Below is an ENTIRE codebase in one context.
Trace cross-file data flow. Report ONLY issues you can ground in file+line evidence:
1. Auth/authz bypasses and broken access control (who can reach what, across files)
2. Injection / unsafe deserialization / SSRF reachable from user input
3. Trust-boundary breaks (client-supplied values trusted server-side)
4. Secrets or dangerous defaults
For each: severity, file, evidence quote, exploit sketch, fix. End with a
"checked and clean" list so reviewers know coverage. No speculation without evidence.
"""

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("repo"); ap.add_argument("--model", default="subq-savant-1.4")
    ap.add_argument("--max-chars", type=int, default=3_500_000)
    ap.add_argument("--out", default="audit-report.md"); ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    corpus, files = pack(Path(a.repo), a.max_chars)
    print(f"packed {len(files)} files, {len(corpus):,} chars (~{len(corpus)//4:,} tokens) in ONE request")
    if a.dry_run:
        Path("packed-prompt.txt").write_text(PROMPT + corpus); print("dry-run: packed-prompt.txt written"); return
    key = os.environ.get("SUBQ_API_KEY") or sys.exit("set SUBQ_API_KEY")
    req = urllib.request.Request("https://api.subq.ai/v1/chat/completions",
        data=json.dumps({"model": a.model, "messages":[{"role":"user","content":PROMPT+corpus}]}).encode(),
        headers={"Content-Type":"application/json","Authorization":f"Bearer {key}"})
    with urllib.request.urlopen(req, timeout=600) as r:
        body = json.load(r)
    report = body["choices"][0]["message"]["content"]
    Path(a.out).write_text(f"# LongCtx Audit — {a.repo}\n\n{len(files)} files, {len(corpus):,} chars, one Savant request.\n\n{report}\n")
    print(f"report -> {a.out}")

if __name__ == "__main__": main()
