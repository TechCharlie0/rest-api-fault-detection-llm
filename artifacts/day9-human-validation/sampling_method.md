# Day 9 Sampling Method

## Sampling frame

The review sample was built from the canonical Day 7 and Day 8 runs only:

- Day 7: `artifacts/day7-ablation/runs/20261121T065022Z-day7-ablation`, Shop v2, conditions `C3_multi_llm`, `C4_no_planner`, `C5_no_validator`, `C8_status_oracle`, `D7_execution_feedback`, `D7_no_repair`.
- Day 8: `artifacts/day8-second-dataset/runs/20261121T125027Z-day8-second-dataset`, DeskOps, conditions `C1_schema`, `C1R_randomized`, `C3_multi_llm`, `C4_no_planner`, `C5_no_validator`, `C8_status_oracle`, `D7_execution_feedback`, `D7_no_repair`.

The source of each case is `cases_executable.json`, with paired `clean_results.json`,
`clean_execution.json`, `fault_results.json`, `fault_execution.json`, `validation.json`, and
`condition_result.json`. No result was inferred from a summary report.

## Selection procedure

`scripts/day9_build_sample.py` applies a fixed slot table of 28 requested cases. For each slot,
the script filters the named seed directory to the requested category, sorts candidates by
`case_id`, and selects the first candidate not already used. Stable IDs are assigned by slot
position (`HV-0001`–`HV-0028`), so IDs do not shift if a slot is unavailable. Seeds are fixed
at 1, with Day 7 `C4_no_planner` seed 2 used for the only available F12 detection.

Categories:

- `clean_pass`: clean oracle outcome `PASS`.
- `clean_fail`: clean oracle outcome `FAIL`; reviewed as a possible false alarm or case defect.
- `detected_fault`: clean `PASS` and injected run `FAIL` for a fault listed in the automated `detected_faults` field.
- `invalid_case`: present in `validation.json["invalid"]`.
- `incomplete_assertions`: executable case with an empty `assertions` list.

## Achieved sample

- Total: 28 cases; Day 7 = 14, Day 8 = 14.
- By category: clean_pass 10, clean_fail 6, detected_fault 6, invalid_case 5, incomplete_assertions 1.
- By condition: `C3_multi_llm` 5, `C4_no_planner` 5, `C5_no_validator` 4, `C8_status_oracle` 3, `D7_execution_feedback` 4, `D7_no_repair` 3, `C1_schema` 2, `C1R_randomized` 2.
- All 28 requested slots were filled.

## Blinding

The blinded CSV exposes `api_fixture` only as `API-A`/`API-B`, neutral `Run A`/`Run B` labels,
the case request, assertions, expected status and observed status codes. Condition names,
fault IDs, automated verdicts, metrics and source paths are excluded. The private mapping is
stored outside the blinded package at `sample_mapping_private.csv`.

## Limitations

- This is a purposive diagnostic review set, not a probability sample. It does not estimate population-level defect rates and must not be weighted as if it did.
- Day 7 and Day 8 canonical runs contain no single-LLM condition; no single-LLM case was sampled. Day 6 `C2_single_llm` exists but was excluded to keep the sampling frame fixed.
- Day 8 has no validation-invalid or assertion-empty cases; invalid/incomplete examples come from Day 7 only.
- Only one incomplete-assertions case was available, so agreement on that category cannot be meaningfully estimated.
- The sample uses a small number of seeds and mostly one seed per condition; repeated LLM runs may differ.
- Human labels are not present. Until two independent reviewers return completed templates, this directory contains infrastructure only.
