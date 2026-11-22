# Day 13 Final Report — Corrected Execution

## 1. Scope and Objective
- Execute the approved Day12 corrected evaluation design using only local resources.
- Preserve every historical artifact and every failed or partial run.
- Record exact completed, blocked, and missing condition-seed evidence without substituting estimates.
- Do not make comparative or significance claims from incomplete matrices.

## 2. Resource Check
- Local Ollama binary: `/usr/local/bin/ollama`.
- Local endpoint: `http://127.0.0.1:11434`; status `available`.
- Target model `qwen2.5:1.5b`: available.
- No API key was present in the environment; no paid API, production endpoint, or external service was used.
- Provider check recorded in `artifacts/day13-corrected-execution/provider_availability.json`.

## 3. Commands Executed
- `python artifacts/day13-corrected-execution/run_day13.py`
  - Terminated by the 30-minute tool timeout after the deterministic Shop config completed and during the Shop LLM config.
  - Partial output was preserved; no directory was reused or overwritten.
- `python artifacts/day13-corrected-execution/run_day13_deterministic_deskops.py`
  - Completed in `2.033` seconds.
- `python artifacts/day13-corrected-execution/summarize_day13.py`
  - Produced `day13_experiment_inventory.csv` and `day13_run_summary.json`.
- `python -m pytest tests/test_day11_3_methodology.py -q`
  - Result: `8 passed`.
- `python -m ruff check --no-cache artifacts/day13-corrected-execution/*.py`
  - Result: `All checks passed!`.

## 4. Inputs and Configurations
- `artifacts/day12-corrected-evaluation-design/day12_corrected_deterministic_shop_v2.json`
  - Deterministic conditions only; seeds `1, 2, 3`; budget `max_cases_total=7`, `max_cases_per_operation=1`.
- `artifacts/day12-corrected-evaluation-design/day12_corrected_shop_v2.json`
  - Full Shop v2 LLM condition matrix; seeds `1, 2, 3`.
- `artifacts/day12-corrected-evaluation-design/day12_corrected_deskops.json`
  - Full DeskOps LLM condition matrix; not completed because the LLM path was already demonstrably timing out.
- `artifacts/day13-corrected-execution/day13_deterministic_deskops.json`
  - New Day13 resource-limited fallback; deterministic conditions `C1_schema` and `C1R_randomized`; seeds `1, 2, 3`; `max_llm_calls=0`; `max_cost_usd=0.0`.
- All runner code pointed `Settings.artifacts_dir` into `artifacts/day13-corrected-execution/runs/`, avoiding the CLI limitation where config `output_dir` is ignored.

## 5. Completed Evidence
- Deterministic Shop v2 run:
  - `artifacts/day13-corrected-execution/runs/day12_corrected_deterministic_shop_v2/runs/20261122T065202Z-day12_corrected_deterministic_shop_v2`
  - 6 of 6 condition-seeds `COMPLETED`; `0` LLM calls; `7` generated and `7` executed cases per condition-seed; `41` unresolved GT case pairs per condition-seed.
- Deterministic DeskOps fallback run:
  - `artifacts/day13-corrected-execution/runs/day13-corrected-deterministic-deskops/runs/20261122T072438Z-day13-corrected-deterministic-deskops`
  - 6 of 6 condition-seeds `COMPLETED`; `0` LLM calls; `7` generated and `7` executed cases per condition-seed; `40` unresolved GT case pairs per condition-seed.
- Partial Shop v2 LLM run:
  - `artifacts/day13-corrected-execution/runs/day12_corrected_shop_v2/runs/20261122T065203Z-day12_corrected_shop_v2`
  - `C1_schema` and `C1R_randomized`: 6 of 6 condition-seeds `COMPLETED`; `0` LLM calls; `7` generated and `7` executed cases per condition-seed; `41` unresolved GT case pairs.
  - `C3_multi_llm`: 3 of 3 seeds `BLOCKED`; `5` LLM calls each; no executed cases.
- Totals recorded by `day13_run_summary.json`: 3 run roots, 21 observed condition-seed rows, 15 missing condition-seed rows.

## 6. Failures and Limitations
- `C3_multi_llm` seeds `1`, `2`, and `3` were `BLOCKED` with the preserved error: `LLM generation blocked: LLM generation failed: Ollama request failed: HTTPConnectionPool(host='127.0.0.1', port=11434): Read timed out. (read timeout=180.0)`.
- Each blocked `C3_multi_llm` seed lasted approximately `528.55` seconds.
- The 30-minute execution window expired during `C4_no_planner`; its directory exists without `condition_result.json` and is preserved as partial.
- Missing from the partial Shop v2 LLM run: `C4_no_planner`, `C5_no_validator`, `D7_no_repair`, `D7_execution_feedback`, and `C8_status_oracle`, each for seeds `1`, `2`, `3`.
- The full DeskOps LLM matrix was not attempted; only the deterministic subset was run.
- Local model availability does not imply adequate throughput; resource-limited evidence is documented in `day13_llm_limitation.json`.

## 7. Methodological Compliance
- No paid API, production request, package install, external database write, or unrelated file modification was used.
- The two-budget policy was not violated: all completed deterministic condition-seeds recorded `base_cases_after_cap=7`, `feedback_added_cases=0`, and `final_executable_cases=7`.
- Tri-state unresolved GT counts were recorded separately for completed deterministic runs; unresolved cases were not converted into negatives.
- No condition means, FP/FN rates, oracle-gap rates, ablation effects, significance tests, or cross-domain claims are reported from the incomplete LLM matrix.
- Invalid/confounded Day12 comparison classes remain excluded.

## 8. Evidence Integrity and Preservation
- Failed and partial run directories were preserved unchanged; no retry reused an existing run directory.
- `day13_runner_log.json` records the completed deterministic Shop run.
- `day13_runner_stdout.log` is empty because the first config's completion output was buffered when the tool timeout terminated the command.
- `day13_run_summary.json` and `day13_experiment_inventory.csv` distinguish `COMPLETED`, `BLOCKED`, and `MISSING` rows.
- Important hashes before the report write: 45 present, 45 unchanged, 0 changed, 0 missing.
- Historical hashes before the report write: 16 present, 16 unchanged, 0 changed, 0 missing.
- Manifest delta from the Day12 baseline before the report write: 410 added files, 0 removed, 0 changed.
- Manifest before the report write: 19,954 files; SHA-256 `de660083e9c341aa76c829671f4629f91394a4bd2b0518b3f070d8c8e7506854`.
- Git status before the report write: 10,592 entries; 29 modified, 10,563 untracked, 0 deleted.
- The report write itself adds one artifact; the post-report state must be recomputed in Day20.

## 9. Verification
- Day11.3 regression tests still pass: `8 passed`.
- Ruff passes on all Day13 helper scripts: `All checks passed!`.
- Preservation checks are machine-readable in `artifacts/day13-corrected-execution/day13_preservation_check.json`.
- No source file under `agenticapi/` was modified during Day13.

## 10. Decisions and Deviations
- Continued LLM execution was stopped because the observed 180-second per-call timeout made the matrix non-completable under the available local resource constraints.
- A new deterministic DeskOps config was created under Day13 instead of rerunning or modifying Day12 configs.
- The deterministic fallback does not replace the missing LLM ablations; it only supplies reproducible cross-domain deterministic evidence.
- No methodology, metric definition, or Day12 config was changed.

## 11. Classification
- Day13 status: `PASS WITH LIMITATIONS`.
- Completed deterministic execution: `PASS`.
- LLM execution: `BLOCKED` due local Ollama read timeouts.
- Historical preservation: `PASS`.
- Comparative inference readiness: `BLOCKED` for LLM conditions; deterministic-only descriptions are permitted.

## 12. Next Steps
- Day14 must validate experiment integrity and reproducibility using only observed `COMPLETED` rows; `BLOCKED` and `MISSING` rows must remain excluded from statistical denominators.
- Day15 must not compare LLM conditions or claim ablation effects from the incomplete matrix.
- Day16 must record the missing ablations as a resource limitation, not as evidence of condition failure.
- Day20 must recompute final status, manifest, and preservation checks after all Day13–Day20 reports are written.
