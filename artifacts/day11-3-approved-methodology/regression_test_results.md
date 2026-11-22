# Regression Test Results

Status: APPROVED POLICY IMPLEMENTED

## Commands

```text
python -m pytest tests/test_day11_3_methodology.py -q
python -m pytest --tb=short -ra
python -m ruff check --no-cache agenticapi tests
python -m mypy agenticapi
python scripts/check_secrets.py
```

## Results

| Command | Result |
|---|---|
| Focused Day11.3 tests | 8 passed |
| Full test suite | 136 passed in 13.44s |
| Ruff | All checks passed |
| Mypy | Success: no issues found in 56 source files |
| Secret scan | no credential-like strings found in scanned files |

## Coverage

- Base budget capping after dedupe and before feedback.
- Feedback generated separately and additive beyond the cap.
- Invalid LLM entries consume budget slots.
- Duplicate generation identity is accounted.
- Repair does not change generation accounting.
- Aggregate base/feedback/total/final fields.
- Tri-state mixed, missing, step-less, and conflicting GT evidence.
- Unresolved pairs excluded from GT denominators.
- Undefined GT rates distinguish zero comparable faults.
- DeskOps tri-state GT.
- Existing Day11.1 FP regression suite remained passing within the full suite.

No corrected experiment matrix was executed.
