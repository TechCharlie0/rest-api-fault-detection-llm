# Three-State Ground Truth Implementation

## Status

**BLOCKED — NOT IMPLEMENTED.**

No ground-truth source change was applied in Day11.2.

The approved three-state policy states `True`, `False`, and `None` semantics, but existing documentation does not define how unresolved evidence affects `oracle_gap`, `spurious_detection`, agreement reporting, mixed evidence, or unresolved counts. The task explicitly requires STOP rather than guessing.

## Current Behavior Preserved

- `agenticapi/evaluation/ground_truth.py:317-322` still maps missing clean evidence to `False` and treats inconclusive clean signals as true.
- `agenticapi/evaluation/deskops_domain.py:308-313` still mirrors that behavior.
- `agenticapi/evaluation/metrics.py:126-154` still skips `None` values before collapsing evidence with `any(values)`.
- GT `None` fields remain serialized as JSON `null` through `agenticapi/models.py:72-76`.

## Files Not Changed

- `agenticapi/evaluation/ground_truth.py`
- `agenticapi/evaluation/deskops_domain.py`
- `agenticapi/evaluation/metrics.py`
- `agenticapi/evaluation/oracle_ground.py`
- `agenticapi/evaluation/runner.py`
- `docs/evaluation.md`
- `docs/research_design.md`

## Required Before Approval

1. Document missing clean record → `None` or `False`.
2. Document step-less/inconclusive clean evidence.
3. Define mixed/conflicting evidence aggregation.
4. Define `oracle_gap`, `spurious_detection`, and agreement behavior when GT is `None`.
5. Decide whether an unresolved-count field is in scope.
6. Resolve the existing doc/code mismatch for `oracle_gap`: `docs/evaluation.md:84,159-160` defines clean-pass + fail, while `metrics.py:149-150` uses differential GT.

No tests were added because the semantics they would assert are not approved.
