# Historical Preservation Report

## Git Baseline and Final State

- HEAD before and after: `bd84d12c86149061cb88d1f1447b55cabcf2385d`
- Branch: `main`
- Remote unchanged: `origin https://github.com/TechCharlie0/rest-api-fault-detection-llm.git`
- Baseline status: 10149 entries; 27 modified, 10122 untracked, 0 deleted.
- Final status: 10159 entries; 27 modified, 10132 untracked, 0 deleted.
- Every baseline status entry is still present. The 10 new Git-visible entries are:
  - `artifacts/day11-1-correctness-fixes/DAY11_1_FINAL_REPORT.md`
  - `artifacts/day11-1-correctness-fixes/approval_required_changes.md`
  - `artifacts/day11-1-correctness-fixes/baseline_phase1_report.md`
  - `artifacts/day11-1-correctness-fixes/budget_enforcement_audit.md`
  - `artifacts/day11-1-correctness-fixes/differential_ground_truth_audit.md`
  - `artifacts/day11-1-correctness-fixes/false_positive_metric_audit.md`
  - `artifacts/day11-1-correctness-fixes/fixes_applied.md`
  - `artifacts/day11-1-correctness-fixes/historical_preservation_report.md`
  - `artifacts/day11-1-correctness-fixes/regression_test_results.md`
  - `tests/test_false_positive_regression.py`

No commit, push, reset, stash, checkout, revert, clean, or destructive deletion was performed.

## Manifest Comparison

Baseline manifest: 19511 files, SHA-256 `3b3d725f93f52fa8abd371d56beae8f36383329d5e5daf59c481e747408cd2e5`.

Final no-`.git` manifest: 19522 files (the manifest contains this report, so its own hash is intentionally not recorded inside it).

Delta:

- Added (11):
  - `artifacts/day11-1-correctness-fixes/DAY11_1_FINAL_REPORT.md`
  - `artifacts/day11-1-correctness-fixes/approval_required_changes.md`
  - `artifacts/day11-1-correctness-fixes/baseline_phase1_report.md`
  - `artifacts/day11-1-correctness-fixes/budget_enforcement_audit.md`
  - `artifacts/day11-1-correctness-fixes/differential_ground_truth_audit.md`
  - `artifacts/day11-1-correctness-fixes/false_positive_metric_audit.md`
  - `artifacts/day11-1-correctness-fixes/fixes_applied.md`
  - `artifacts/day11-1-correctness-fixes/historical_preservation_report.md`
  - `artifacts/day11-1-correctness-fixes/regression_test_results.md`
  - `tests/test_false_positive_regression.py`
  - `tests/__pycache__/test_false_positive_regression.cpython-314-pytest-9.2.0.pyc` (ignored by Git)
- Removed: 0.
- Changed (4):
  - `agenticapi/evaluation/metrics.py` — intentional FP fix.
  - `.mypy_cache/3.12/agenticapi/evaluation/metrics.meta.json` — tool cache.
  - `.pytest_cache/v/cache/nodeids` — tool cache.
  - `agenticapi/evaluation/__pycache__/metrics.cpython-314.pyc` — tool cache.

The pre-existing Ruff cache file `.ruff_cache/0.14.6/14780313363954777744` was not changed in Day11.1; Ruff was run with `--no-cache`.

## Dataset Hashes

All matched:

- `datasets/shop_openapi3.json`: `4a1d500a6203521748be0972bd78505bcd4483fb252c475f0c583e386941f74b`
- `datasets/shop_openapi3_v2.json`: `cb105d2b393f062153910b6b97e003e9fa45f47ec205ecab31a9b79917fc3f9b`
- `datasets/deskops_openapi3.json`: `7a8b3147f77a55962a84d6a2143a32d20909d15c06d65a40c3843705fface5b6`

## Historical Directory Hashes

All matched using `find <dir> -type f -print0 | sort -z | xargs -0 sha256sum | sha256sum`:

- `artifacts/day4`: `9d3cc81da5440a7640f2270c901492e2abec76572eb8544e5b18c6adc6ae0cdb`
- `artifacts/day4-1-v2-aligned`: `6070ab58a9eeed599672e1a384e9148b85ba0cfd756131b5499e319c8beda090`
- `artifacts/day4-2-v2-aligned`: `8ae15a4e8c24dc47cb9d29c3ea8d4bd6c3c8fffa8c581f27267192fe30ade9de`
- `artifacts/day5-seed-study`: `d8d410b9871b29899146c3ea39b374e1ce8b3705d4501863f1d05d05ee06dc5c`
- `artifacts/day6-equal-budget`: `1b0067dbfabfc933aef897fa0ac48631b05ddb14dd2be82dbb05b4baf05e70c3`
- `artifacts/runs`: `c656bf5a40e6e4a817d014a8af23ae7df1e4f3b9f22df7413baba2890486e993`
- `artifacts/oracle-audit`: `be3579fb065f04ea5df163c6ef8c88ef3c9d3020f66aee78f0ef1ad6c40f915e`
- `artifacts/day7-ablation/runs/20261121T065022Z-day7-ablation`: `d8a116024762bab506552c8bea93dc3f60b6caac96bf390092b6e5c6657c6de5`
- `artifacts/day8-second-dataset/runs/20261121T125027Z-day8-second-dataset`: `ff6cc103b7c4faae45866af196b32c4cd972997866b79e86332c116682391e4f`

Day10 artifacts were also preserved; rerunning into `/tmp/day11-1/day10-repro` produced six generated files with zero byte mismatches, and `verification_results.json` remained unchanged.

No historical result, annotation, dataset, run manifest, Day10 output, or Day11 audit output was overwritten.
