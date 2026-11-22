# False-Positive Metric Audit

## Verdict

**SAFE FIX APPLIED.** The source now implements the already-documented FP definition.

Backfilling or regenerating historical numbers is a separate approval-required step and was not done.

## Documented Definition

- `docs/evaluation.md:23`: FP is a flagged-but-undetected fault; the fault has `clean_fail_case_ids` but is not in the detected set.
- `docs/evaluation.md:47-48`: same two-condition rule in the fault-level matrix section.
- `docs/evaluation.md:26,28,29`: precision, F1 and accuracy derive from that FP.

## Defect

`agenticapi/evaluation/metrics.py:180-184` counted any eligible fault with non-empty `clean_fail_case_ids`, regardless of whether the fault was detected.

Because `detected_ids` is computed from clean-pass cases (`metrics.py:89-100`) and `clean_fail_ids` from clean-fail cases (`metrics.py:101-105`), a single fault can be both detected and counted as FP.

## Correction Applied

The comprehension now includes the missing documented condition:

```python
fp = sum(
    1
    for fault_id in eligible
    if fault_details[fault_id]["clean_fail_case_ids"]
    and not fault_details[fault_id]["detected"]
)
```

`tn = max(0, opportunity_count - fp)` remains valid and becomes non-binding when FP is smaller.

## Callers and Downstream Consumers

- Direct caller: `agenticapi/agents/orchestrator.py:347-357`.
- Research test caller: `tests/test_research_eval.py:63-68,78-83`.
- Mean aggregation: `agenticapi/evaluation/runner.py:172-195`.
- CSV columns: `runner.py:286-289,344-353`.
- Day10 reader: `scripts/day10_statistical_analysis.py:210-242,378-400,434-437`.

No existing test asserted FP, precision, F1, or accuracy; only TP/FN were asserted at `tests/test_research_eval.py:70-71`.

## Regression Tests Added

New file: `tests/test_false_positive_regression.py`.

Coverage:

- A detected fault with a clean-fail case is not counted as FP.
- An undetected fault with a clean-fail case is counted as FP.
- `ground_truth_observed`, `oracle_gap`, and `spurious_detection` remain `None` when undefined.
- Zero denominators keep precision, recall, F1, and accuracy at documented zeros.
- ERROR and INVALID_TEST outcomes remain separate from FP.

Targeted result: 13 passed (`tests/test_false_positive_regression.py` plus `tests/test_research_eval.py`).

## Historical Impact Measured, Not Regenerated

7 of 518 `condition_result.json` files contain detected faults that also have clean-fail cases:

- 5 × `artifacts/runs/20261118T090640Z-phase4-final/C3_multi_llm/seed-{1..5}`: `fp 6→2`, `precision 0.4→0.6667`, `f1 0.4706→0.6154`, `accuracy 0.3571→0.6429`, `tn 1→5`.
- `artifacts/runs/20261118T085356Z-phase4-pilot-c3c/C3_multi_llm/seed-1`: `fp 6→5`, `precision 0.1429→0.1667`, `f1 0.1429→0.1538`, `accuracy 0.1429→0.2143`.
- `artifacts/runs/20261120T121237Z-oracle-day3/C13_oracle_false_positive_bias/seed-1`: `fp 5→4`, `precision 0.5455→0.6`, `f1 0.5714→0.6`, `accuracy 0.55→0.6`, `tn 5→6`.

TP, FN, recall, detection rates, case pairs, and ground-truth fields are unaffected.

Embedded affected values also exist in `results.csv`, `summary.json`, `condition_comparison.json`, `descriptive_statistics.csv`, `experiment_inventory.csv`, and documentation including `docs/evaluation.md`, `docs/results.md`, `docs/methodology.md`, and `docs/technical_report.md`. None were touched.
