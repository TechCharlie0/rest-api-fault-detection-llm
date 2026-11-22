# Differential Ground-Truth Audit

## Verdict

**APPROVAL REQUIRED.** Do not change missing or inconclusive differential ground truth to `None` in Day11.1.

Three-state support exists in the helpers, but the project does not explicitly document how unresolved evidence in the differential path should be represented. Changing it would create a new interpretation rather than implement a documented one.

## Lifecycle Evidence

- Oracle records are produced at `agenticapi/agents/orchestrator.py:208-219,278-289` and `agenticapi/evaluation/fault_runner.py:93-112`.
- `summarize()` is called at `agenticapi/agents/orchestrator.py:347-357`; results are serialized at `orchestrator.py:404` via `agenticapi/models.py:72-76`.
- Three-state signature is explicit at `agenticapi/evaluation/ground_truth.py:172-178` (`True`, `False`, `None` for incomplete records).
- Differential logic at `ground_truth.py:305-322`: fault-signal `None` returns `None` (`:313-314`), fault `False` returns `False` (`:315-316`), missing clean record returns `False` (`:317-320`), and `clean_signal is not True` treats inconclusive clean evidence as true (`:322`).
- DeskOps mirrors this at `agenticapi/evaluation/deskops_domain.py:297-313` (`:308-311`, `:313`).
- Metrics pass missing clean records to differential GT (`metrics.py:126-154`, especially `:139`) and skip `None` values at `:143`.
- GT fields are preserved in `fault_details` at `metrics.py:168-174` and aggregated at `:256-261`.

## Underdefined Documentation

- `docs/evaluation.md:63-86` and `README.md:831-840` describe GT as clean-pass + fail-under-fault but do not specify missing or inconclusive differential evidence.
- `docs/runtime_verification_report.md:89-104` is stale/contradictory and describes the flat oracle path, not the differential helper.
- `artifacts/day11-technical-audit/fixes_applied.md:20-35` explicitly listed the `None` change as a proposed fix requiring approval.
- `artifacts/day11-technical-audit/DAY11_FINAL_REPORT.md:7,26-27` and `code_review_findings.md:11` reaffirm that no fix should be applied before user approval.

## Downstream `None` Hazards

Changing the differential path to return `None` would require a coordinated review of:

- `ground_truth.py:320` and `deskops_domain.py:311`: literal `else False`.
- `ground_truth.py:322` and `deskops_domain.py:313`: `is not True` conflates `None` with `False`.
- `metrics.py:128`: `values: list[bool]`, with runtime filtering at `:143`.
- `metrics.py:146-154`: truthiness/equality logic currently safe only because of `if values:`.
- `oracle_ground.py:198-204`: mixed `False` and `None` collapses to `False`.
- `deskops_domain.py:329`: unknown ID returns `False`.
- `agenticapi/execution/executor.py:97-99`: reset failure can create a step-less record, making inconclusive clean evidence reachable in production.

## Impact if Changed Later

474 `condition_result.json` files contain GT fields: 649 `true`, 21 `false`, 2216 `null`.

A future `None` correction would alter `ground_truth_observed`, `oracle_gap`, and `spurious_detection`, but not TP/FP/FN/TN, precision, recall, detection rates, or the currently applied FP correction.

## Gated Regression Tests

If explicitly approved, add tests for:

- Missing clean record → `None`.
- Step-less clean record → `None`.
- Unchanged cases: clean `False`→`True`, clean `True`→`None`, fault `False`→`False`, fault `None`→`None`.
- `summarize()` with missing clean records asserting undefined GT and unchanged FP/precision.

No code or historical artifact was changed for this finding.
