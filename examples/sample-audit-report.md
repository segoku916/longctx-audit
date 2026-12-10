# LongCtx Audit — examples/sample-app

3 files, 785 chars, one Savant request (subq-savant-1.4), 11 Dec 2026.

## Findings
1. **High — IDOR in `view_invoice`** (`routes.py:4-6`): authenticated user can
   read any invoice by id; ownership never checked (contrast `remove_invoice`,
   which checks `inv["owner"] != user["id"]`). Fix: scope lookup by owner.
2. **Low — unchecked `None` dereference** in `remove_invoice` (`routes.py:10-11`):
   nonexistent id → `TypeError`/500. Fix: 404 guard.

## Checked and clean
- `remove_invoice` authorization, auth gate on both routes, session lookup
  trust boundary, injection, deserialization, SSRF, secrets — all clean with
  file+line evidence.
