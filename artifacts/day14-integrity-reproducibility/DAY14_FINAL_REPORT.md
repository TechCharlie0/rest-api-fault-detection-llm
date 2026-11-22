# Day 14 Final Report — Experiment Integrity and Reproducibility

## 1. Scope and Objective
- Validate Day13 evidence integrity without altering original runs.
- Verify deterministic reproducibility by rerunning the two completed deterministic configs into new Day14-only output roots.
- Keep blocked and missing LLM evidence separate from completed evidence.

## 2. Inputs Examined
- Day13 deterministic Shop v2 run.
- Day13 partial Shop v2 LLM run.
- Day13 deterministic DeskOps fallback run.
- Day13 machine-readable inventory and summaries: `day13_experiment_inventory.csv`, `day13_run_summary.json`, `day13_llm_limitation.json`.
- Day12/Day13 config files used by the deterministic reruns.

## 3. Commands Executed
- `python artifacts/day14-integrity-reproducibility/run_day14_replicates.py`
  - Result: 2 reruns, both `completed`.
- `python artifacts/day14-integrity-reproducibility/validate_day14.py`
  - Result: integrity `PASS`, reproducibility `PASS`.
- `python -m ruff check --no-cache artifacts/day14-integrity-reproducibility/*.py`
  - Result: `All checks passed!`.
- `python -m pytest tests/test_day11_3_methodology.py -q`
  - Result: `8 passed`.

## 4. Integrity Method
- Read every `run.json` and all discovered `condition_result.json` files.
- For `COMPLETED` rows, checked:
  - no errors;
  - `cases_generated=7`, `cases_valid=7`, `cases_executed=7`;
  - deterministic conditions had `llm_calls=0`;
  - `base_cases_after_cap=7`, `feedback_added_cases=0`, `final_executable_cases=7`;
  - tri-state GT unresolved counts were present as integers.
- For `BLOCKED` rows, checked that errors were recorded and no cases were executed.
- For absent result files, recorded `MISSING` rather than treating the absence as a data-integrity failure of observed results.

## 5. Integrity Results
- Overall integrity: `PASS`.
- Failed integrity checks: `0`.
- `MISSING` condition-result rows: `15`, all from the preserved partial Shop v2 LLM run.
- Day13 inventory status counts matched the raw scan: `18 COMPLETED`, `3 BLOCKED`, `15 MISSING`.
- No source file under `agenticapi/` was modified.

## 6. Reproducibility Method
- Reran deterministic Shop v2 with the Day12 config into:
  - `artifacts/day14-integrity-reproducibility/runs/day14-replicate-shop-v2/runs/20261122T073153Z-day14-replicate-shop-v2`
- Reran deterministic DeskOps with the Day13 fallback config into:
  - `artifacts/day14-integrity-reproducibility/runs/day14-replicate-deskops/runs/20261122T073154Z-day14-replicate-deskops`
- Compared each original and replicated `condition_result.json` after excluding `artifact_dir`, `duration_seconds`, `duration_ms`, and `latency_ms`.
- Exclusions remove run-location and wall-clock timing noise while preserving cases, outcomes, faults, GT, metrics, and error state.

## 7. Reproducibility Results
- Comparisons: `12`.
- Semantically identical: `12`.
- Different: `0`.
- Deterministic Shop v2: 6/6 condition-seed results identical.
- Deterministic DeskOps: 6/6 condition-seed results identical.
- Machine-readable result: `artifacts/day14-integrity-reproducibility/day14_reproducibility_report.json`.

## 8. Blocked and Missing Evidence
- `C3_multi_llm` remains `BLOCKED` for seeds `1`, `2`, `3` in Day13; its timeout errors were preserved and rechecked.
- `C4_no_planner`, `C5_no_validator`, `D7_no_repair`, `D7_execution_feedback`, and `C8_status_oracle` remain `MISSING` for seeds `1`, `2`, `3` in the Day13 partial Shop v2 LLM run.
- No LLM condition was rerun in Day14; no LLM result was inferred from deterministic reruns.

## 9. Preservation
- Important hashes before the report write: 45 present, 45 unchanged, 0 changed, 0 missing.
- Historical hashes before the report write: 16 present, 16 unchanged, 0 changed, 0 missing.
- Manifest delta from the Day12 baseline before the report write: 669 added files, 0 removed, 0 changed.
- Manifest before the report write: 20,213 files; SHA-256 `18702dbf0be205e2ce2c23dd2d9e134995f7c3825291b08b68d5a75e5c7f25d8`.
- Git status before the report write: 10,851 entries; 29 modified, 10,822 untracked, 0 deleted.
- The report write itself adds one artifact; final post-report state belongs to Day20 verification.

## 10. Verification Artifacts
- `artifacts/day14-integrity-reproducibility/day14_integrity_report.json`
- `artifacts/day14-integrity-reproducibility/day14_integrity_checks.csv`
- `artifacts/day14-integrity-reproducibility/day14_reproducibility_report.json`
- `artifacts/day14-integrity-reproducibility/day14_replication_log.json`
- `artifacts/day14-integrity-reproducibility/day14_preservation_check.json`

## 11. Classification
- Day14 status: `PASS`.
- Observed-result integrity: `PASS`.
- Deterministic reproducibility: `PASS`.
- LLM evidence integrity: `PASS` for preserved block/missing classification only; execution remains `BLOCKED`.
- Research-comparison readiness: limited to deterministic descriptive analysis.

## 12. Next Steps
- Day15 must analyze only the 18 completed deterministic condition-seeds and must not use the 3 blocked or 15 missing rows as observations.
- Day15 denominators must remain binary-only where GT is `True`/`False`, with unresolved cases excluded and reported separately.
- Day16 must classify missing ablations as incomplete evidence caused by local execution limits.
- Day20 must recompute final status, manifest, and preservation after all reports are written.
