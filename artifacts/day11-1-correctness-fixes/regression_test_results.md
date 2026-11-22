# Regression Test Results

## Commands and Results

| Command | Result |
|---|---|
| `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q` | 128 passed |
| `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest tests/test_false_positive_regression.py tests/test_research_eval.py -q` | 13 passed |
| `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest tests/test_agents.py tests/test_runner.py tests/test_pipeline.py tests/test_security.py tests/test_oracle_variants.py -q` | 56 passed |
| `python3 -m ruff check --no-cache agenticapi scripts tests` | All checks passed! |
| `python3 -m mypy agenticapi` | Success: no issues found in 56 source files |
| `python3 scripts/check_secrets.py` | no credential-like strings found in scanned files |
| `python3 scripts/day10_statistical_analysis.py --output-dir /tmp/day11-1/day10-repro --verification-json artifacts/day10-statistical-analysis/verification_results.json` | Wrote 6 generated outputs; 0 byte mismatches against Day10 originals |

## New Tests

Added `tests/test_false_positive_regression.py` with five tests:

1. `test_false_positive_requires_undetected_fault`
2. `test_no_false_positive_when_detected_fault_has_clean_failure`
3. `test_undefined_ground_truth_remains_distinct_from_zero`
4. `test_zero_denominators_keep_zero_rates`
5. `test_error_and_invalid_outcomes_stay_separate_from_false_positives`

These cover corrected FP behavior, undefined values, zero denominators, and unchanged ERROR/INVALID handling.

## Reproducibility Note

`artifacts/day10-statistical-analysis/verification_results.json` is an input to the rerun and was not regenerated; its preserved SHA-256 is `48ca59fe0b257a3ca16263a622d291abed715ab277b98dcdb58efa66cd74c532`. The six generated Day10 outputs were byte-identical.

No package installation, paid API, external production API, experiment rerun, commit, push, or historical overwrite occurred.
