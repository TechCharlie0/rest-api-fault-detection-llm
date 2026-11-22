# Day12 Final Report

## Objective

Design a corrected, auditable evaluation matrix under the approved Day11.3 two-budget accounting and tri-state ground-truth policies, without running experiments or modifying historical work.

## Baseline and Scope

- Verified HEAD: `bd84d12c86149061cb88d1f1447b55cabcf2385d`; branch `main`.
- Verified remote: `origin https://github.com/TechCharlie0/rest-api-fault-detection-llm.git`.
- Initial full status: 10182 entries; 29 modified, 10153 untracked, 0 deleted.
- Initial manifest: 19544 files; SHA-256 `c2a66ce8642a09ab95d2fe0b77d0499e52eba3b78e0dd0cd67a28458c92c036d`.
- Historical hashes: 16/16 unchanged.
- Scope: design, configs, manifest, validation outputs, report. No source, test, config-under-`configs/`, dataset, or documentation changes.

## Methodology

- Confirmed Day11.3 accounting: `max_cases_total` bounds deduplicated base cases; feedback is separately accounted and may exceed the base budget; repair replacements do not consume a base slot; no C0-specific exception.
- Confirmed tri-state GT: `True`, `False`, `None`; unresolved evidence is excluded from binary denominators; zero comparable denominator yields `None`; oracle gap remains GT `True` and oracle not detected.
- Corrected base budget: 7 unique cases, at most 1 per operation.
- Seeds: 1, 2, 3.
- Comparable groups: deterministic generation, LLM baseline vs single-variable ablations, measurement ablation, cross-domain robustness.
- Excluded conditions: `C6_no_execution_feedback`, `C7_no_repair`, `C0_legacy`, `C0_full_oracle`, and `C9`–`C13`.
- Corrected datasets: Shop v2 and DeskOps. Historical Shop v1 vs v2 is not treated as independent replication.

## Files Created or Modified

Created only under `artifacts/day12-corrected-evaluation-design/`:

- `IMPLEMENTATION_PLAN.md`
- `day12_corrected_shop_v2.json`
- `day12_corrected_deskops.json`
- `day12_corrected_deterministic_shop_v2.json`
- `day12_run_manifest.json`
- `historical_comparison_invalidity.csv`
- `validate_day12_design.py`
- `validation_results.json`
- `experiment_matrix.csv`
- `config_hashes.csv`
- `DAY12_FINAL_REPORT.md`

No pre-existing file was modified.

## Implementation Details

- All configs use `max_cases_total=7`, `max_cases_per_operation=1`, `max_cost_usd=0.0`, and `allow_llm_fallback=false`.
- LLM configs require local Ollama `qwen2.5:1.5b` via environment variables; config-file provider/model values are not authoritative in the current CLI.
- A deterministic-only Shop v2 config was added as a safe fallback if local Ollama is unavailable.
- `validate_day12_design.py` validates config parsing, condition IDs, excluded conditions, dataset/mock pairing, unique positive seeds, budget constraints, local-only provider policy, and emits machine-readable outputs.
- `experiment_matrix.csv` contains 54 condition-seed rows derived from the validated configs.

## Experiments Performed

No experiments were run. This day performed design, configuration validation, and static checks only.

## Actual Results

- Config validation: 3 configs passed; 0 errors.
- Experiment matrix: 54 rows.
- Focused Day11.3 tests: 8 passed.
- Ruff: `All checks passed!` with `--no-cache`.
- Mypy: `Success: no issues found in 56 source files`.
- Secret scan: `no credential-like strings found in scanned files`.
- Manifest delta from Day12 baseline: 11 added files, 0 removed, 0 changed.
- Current status after Day12: 10192 entries; 29 modified, 10163 untracked, 0 deleted.

## Tests and Verification

Commands run:

- `python artifacts/day12-corrected-evaluation-design/validate_day12_design.py`
- `python -m pytest tests/test_day11_3_methodology.py -q`
- `python -m ruff check --no-cache agenticapi tests`
- `python -m mypy agenticapi`
- `python scripts/check_secrets.py`

All passed.

## Limitations and Unresolved Issues

- Corrected runs have not yet been executed.
- Local Ollama and model availability are not yet verified.
- The CLI ignores `output_dir`; Day13 must use a programmatic runner with `Settings.artifacts_dir` pointed at the Day13 output root so new runs stay in a Day13 directory.
- The validation script checks design consistency, not empirical sufficiency or statistical power.
- Corrected results will not be directly comparable to historical aggregates produced under pre-Day11.3 semantics.

## Historical Preservation Status

- Historical datasets and artifact directories: 16/16 hashes unchanged.
- Manifest delta from baseline before Day12: only new Day12 files; 0 changed and 0 removed pre-existing files.
- No cache or user file was deleted or cleaned.
- No historical result was overwritten.

## Git HEAD and Status

- HEAD: `bd84d12c86149061cb88d1f1447b55cabcf2385d`.
- Branch: `main`.
- Status after Day12: 10192 entries; 29 modified, 10163 untracked, 0 deleted.
- No commit or push was performed.

## Explicit Next-Day Dependencies

- Day13 must first check local Ollama/model availability without paid APIs or production requests.
- If Ollama is unavailable, Day13 must run only the deterministic fallback config and document the LLM limitation.
- Day13 run directories must be unique under `artifacts/day13-corrected-execution/runs/` and must never reuse historical paths.
- Day13 must capture provider/model, seeds, budgets, generation accounting, failures, runtime, and manifests.
