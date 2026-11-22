# D1 — Ground-Truth Integrity Fix

## Defect
- Shop and DeskOps observed-fault signature functions converted missing status codes or missing body fields into comparison results.
- Examples: a response without `status_code` made `status_code != expected` evaluate as `False`; a body without `name` made `not body.get("name")` evaluate as `True`.
- This violated the approved tri-state rule that incomplete or inconclusive evidence resolves to `None`.

## Fix
- Added `_statuses_complete()` in both domain modules.
- Shop: status-based faults now resolve only when all relevant statuses are integers; body-based faults require the relevant body field before resolving.
- DeskOps: status-based faults now resolve only when all relevant statuses are integers; `L02` requires a `severity` field before resolving.
- Differential GT logic itself is unchanged: `True`/`True`, `False`/`False`, or conflicting signals still follow the approved tri-state rules.

## Regression Coverage
- `tests/test_day18_ground_truth_integrity.py` verifies:
  - missing Shop status resolves to `None`;
  - complete Shop negative status remains `False`;
  - missing Shop body field resolves to `None`;
  - Shop differential GT with incomplete fault evidence resolves to `None`;
  - missing DeskOps status resolves to `None`;
  - complete DeskOps negative status remains `False`.

## Verification
- Focused tests: `6 passed`.
- Full suite: `142 passed`.
- Ruff: `All checks passed!`.
- Mypy: `Success: no issues found in 56 source files`.
- Secret scan: `no credential-like strings found in scanned files`.
