# Day 8 Dataset and Mock Validation

Date: 2026-11-21

## Spec loading

- `datasets/deskops_openapi3.json` loads as OpenAPI 3.0.3 via `load_spec`.
- Seven operations: `list_sites`, `list_tickets`, `get_ticket`, `create_ticket`, `cancel_ticket`, `list_technician_tickets`, `get_ticket_history`.
- All local refs resolve; loopback server URL is used.
- DeskOps applicable faults: `L01`, `L02`, `L03`, `L04`, `L05`, `L06`.
- Shop catalogue remains 12 faults; `DESKOPS_FAULTS` is a separate catalogue.

## Focused tests

`tests/test_deskops_alignment.py` verifies:

- independent spec identity and operation count;
- domain selection and catalogue isolation;
- clean health, ticket read/list, history auth, technician authz;
- clean cancel/read consistency;
- clean idempotency replay;
- each fault's injected observable signature (`L01`-`L06`);
- DeskOps differential ground-truth helpers.

## Full verification

- `python3 -m pytest -q`: 113 passed.
- `python3 -m ruff check agenticapi tests`: all checks passed.
- `python3 -m mypy agenticapi`: success, no issues in 55 source files.
- Deterministic C1 smoke: 7/7 generated, valid and executed; clean pass rate 1.0.
- LLM C3 smoke: COMPLETED with 3 LLM calls using local `qwen2.5:1.5b`.

## Generic harness extensions

These were required for protocol alignment, not detection tuning:

- path parameters prefer declared parameter/schema examples;
- `x-agenticapi-required-role: dispatcher` maps to the admin token;
- declared `idempotent_create` rules generate replay cases for non-`/orders` POST operations;
- DeskOps mock omits optional `assignee` when unassigned.

## Fault signatures

- `L01`: `GET /tickets/TK-1001` returns HTTP 500 instead of 200.
- `L02`: first `GET /tickets` item has string `severity`.
- `L03`: anonymous history read returns HTTP 200 instead of 401.
- `L04`: non-owner technician read returns HTTP 200 instead of 403.
- `L05`: cancelled `TK-2001` is still readable.
- `L06`: repeated create with the same `Idempotency-Key` returns different ids.
