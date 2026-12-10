# LongCtx Audit 🔍

Whole-codebase security audit in **one** SubQ Savant request — no chunking, no RAG, no embeddings.

## Why long context matters
Retrieval-based auditors see isolated chunks. Real bugs live *between* files:
a route in `routes.py`, a guard in `auth.py`, a trust assumption in `db.py`.
LongCtx Audit packs the entire repository (up to ~4M tokens) into a single
Savant prompt and asks it to trace cross-file data flow, grounding every
finding in file+line evidence, plus a "checked and clean" coverage list.

This would not work on a small-context model: the corpus simply does not fit.

## Usage
```bash
export SUBQ_API_KEY=...        # from subq.ai
python3 longctx_audit.py ./my-repo --out audit-report.md
python3 longctx_audit.py ./my-repo --dry-run   # inspect the packed prompt
```

## How Savant is used
- Model `subq-savant-1.4` via `https://api.subq.ai/v1/chat/completions`
- One request per audit; the full corpus + audit instructions in one message
- Output: severity-ranked findings with evidence quotes and fixes

## Example
See `examples/` for a real run against a public open-source project.

MIT license. Built for the SubQ Contextmaxxing competition. #BuiltWithSavant
