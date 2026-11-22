# Fixes Applied

## Applied

### False-positive metric implementation

File: `agenticapi/evaluation/metrics.py`

Change: the FP comprehension now requires the fault to be undetected, matching `docs/evaluation.md:23,47-48`.

```diff
         if fault_details[fault_id]["clean_fail_case_ids"]
+        and not fault_details[fault_id]["detected"]
```

This is the only source-behavior change made in Day11.1.

## Tests Added

New file: `tests/test_false_positive_regression.py`.

Five tests cover corrected FP behavior, detected faults with clean-fail cases, undefined GT values, zero denominators, and unchanged ERROR/INVALID handling.

## Not Applied

- No global `max_cases_total` enforcement; approval required.
- No differential ground-truth `None` change; approval required.
- No regeneration or backfill of historical outputs.
- No document changes outside the new Day11.1 report directory.
- No commit, push, package installation, external API call, or experiment rerun.

## Baseline Distinction

`agenticapi/evaluation/metrics.py` already had pre-existing working-tree modifications before Day11.1, including injectable `exercises_fault` and `differential_gt` callbacks. Day11.1 added only the single FP condition shown above.

## Verification

- Full suite: 128 passed.
- Focused FP suite: 13 passed.
- Broader targeted suite: 56 passed.
- Ruff `--no-cache`: passed.
- Mypy: passed, 56 source files.
- Secret scan: passed.
