# Three-State Ground Truth Implementation

Status: APPROVED POLICY IMPLEMENTED

## Semantics

- `True`: the injected signature is confirmed under fault and absent from the paired clean execution.
- `False`: absence of the signature is confirmed in both fault and clean executions.
- `None`: a record is missing, step-less, incomplete, inconclusive, mixed, or conflicting.

`None` is never coerced to `False`.

## Shop GT

`agenticapi/evaluation/ground_truth.py`

- Added `_resolve_booleans()`: all `True` gives `True`, all `False` gives `False`, and mixed values give `None`.
- Applied resolution to F01–F08, F10, F11, and F12 response signatures.
- F07 now resolves multiple post-delete reads instead of returning early on the first `200`.
- F09 treats missing IDs on successful responses and missing statuses as unresolved/inconclusive.
- `differential_ground_truth()` now requires both fault and clean records to be resolved. `True` requires fault `True` and clean `False`; `False` requires both `False`; all other combinations return `None`.

## DeskOps GT

`agenticapi/evaluation/deskops_domain.py`

- Added the same resolver.
- Applied it to L01–L06 signatures.
- L02 now returns `None` for incomplete list bodies and resolves mixed severity evidence as `None`.
- L05 and L06 use the same tri-state differential logic as Shop GT.

## Tests

- Missing clean record, step-less clean record, mixed responses, conflicting fault/clean signatures, and confirmed positive/negative cases are covered by `tests/test_day11_3_methodology.py`.
- Existing GT tests continue to pass unchanged.
