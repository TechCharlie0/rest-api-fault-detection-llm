# Regression Test Results

## Status

**NO NEW TESTS RUN OR ADDED IN DAY11.2.**

Phase 1 stopped before source changes. No budget, ground-truth, metric, serialization, or integration tests were created because the required semantics and survivor rule were not approved.

## Preserved Day11.1 Baseline

Day11.1 previously recorded:

- Full suite: 128 passed.
- FP-focused suite: 13 passed.
- Broader targeted suite: 56 passed.
- Ruff `--no-cache`: All checks passed!
- Mypy: Success, no issues found in 56 source files.
- Secret scan: no credential-like strings found.

These results were not rerun in Day11.2 to avoid cache changes after a read-only STOP.

## Planned but Not Created

Budget tests would cover deterministic overruns, LLM at/above budget, fallback, feedback with zero and partial remaining slots, repair replacement, invalid cases, duplicates, stable ordering, operation coverage, condition-specific propagation, and C0_legacy equal-budget behavior.

Ground-truth tests would cover confirmed positive/negative, missing/step-less/inconclusive clean records, mixed evidence, serialization, downstream metrics, oracle-gap, spurious-detection, agreement, zero vs undefined, and backward compatibility.

None were implemented because their expected values require additional approval.
