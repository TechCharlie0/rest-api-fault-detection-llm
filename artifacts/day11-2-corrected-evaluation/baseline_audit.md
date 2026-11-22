# Day11.2 Baseline Audit

## Git Baseline

- Repository: `<repo-root>`
- HEAD: `bd84d12c86149061cb88d1f1447b55cabcf2385d`
- Branch: `main`
- Remote: `origin https://github.com/TechCharlie0/rest-api-fault-detection-llm.git` (fetch and push)
- Full `git status --short -uall` baseline: 10159 entries; 27 modified, 10132 untracked, 0 deleted.
- Baseline manifest: 19522 files, SHA-256 `0535b811eb36dc411c302082fdeef04ac67ac43314686900338debcf21f9e985`.
- Baseline snapshots: `/tmp/day11-2/head_before.txt`, `branch_before.txt`, `remote_before.txt`, `status_before.txt`, `manifest_before.tsv`, `key_hashes_before.txt`.

No repository source, config, test, dataset, annotation, report, or historical artifact was changed before this report.

## Reports Read

All Day11 and Day11.1 reports were read before source inspection:

- Day11: `DAY11_FINAL_REPORT.md`, `day10_budget_audit.md`, `day10_statistics_independent_check.md`, `code_review_findings.md`, `research_validity_audit.md`, `reproducibility_audit.md`, `fixes_applied.md`.
- Day11.1: `DAY11_1_FINAL_REPORT.md`, `baseline_phase1_report.md`, `budget_enforcement_audit.md`, `false_positive_metric_audit.md`, `differential_ground_truth_audit.md`, `regression_test_results.md`, `historical_preservation_report.md`, `approval_required_changes.md`, `fixes_applied.md`.

## Day11.1 FP Fix Verified

- `agenticapi/evaluation/metrics.py:180-185` now requires `not fault_details[fault_id]["detected"]` before counting FP.
- `tests/test_false_positive_regression.py` contains five tests covering corrected FP behavior, undefined GT, zero denominators, and unchanged ERROR/INVALID handling.
- Day11.1 recorded 128 full-suite tests passing, 13 focused FP tests passing, and 56 broader targeted tests passing.
- No FP behavior was changed in Day11.2.

## Budget Lifecycle Trace

- Config defaults: `agenticapi/models.py:468` per-operation cap 8, `:474` total 80.
- Config filtering and propagation: `agenticapi/evaluation/runner.py:25-31,70-78`; condition overrides at `agenticapi/agents/orchestrator.py:80-83`; budget metadata at `:367-372`.
- Planner: per-operation `max_cases` at `agenticapi/agents/planner.py:74-111`; feedback priority `+1000` at `:99-101`; deterministic sort `(-priority, operation_id)` at `:187`.
- Deterministic generation: `agenticapi/agents/generator.py:867-903`, capped only by `item.max_cases`.
- LLM generation: schema `maxItems` at `generator.py:786-798`; raw-output slice before validation at `:948-953`; invalid raw cases consume slots.
- Fallback: `generator.py:825-848` returns all deterministic cases when enabled.
- Dedupe: first-wins `(operation_id, technique)` at `generator.py:748-757`; applied at `:856` and `:901`. `models.py:514-523` has a different `case_id` dedupe helper, unused by these paths.
- Feedback: `generator.py:760-783`, appended at `:857,:902`; second-pass orchestrator adaptation at `orchestrator.py:243-310`, with `cases_generated` increased at `:306` and no remaining-budget clamp.
- Repair: `agenticapi/agents/repairer.py:40-92,100-167` replaces by `case_id`; orchestrator uses `list(repair.cases)` at `:147-175`, so repair cannot increase the unique-case count.
- Final executable construction: `orchestrator.py:140-202,305`; no central global cap.
- C0_legacy: `agenticapi/evaluation/baselines.py:10-30` produces one functional case per operation; `tests/test_runner.py:172-178` verifies 7 cases for Shop v2.

## Budget Fairness Finding

The approved policy says the cap applies to final unique generated cases, but it does not determine which cases survive when multiple generation sources compete.

- Phase4 C1_schema: 51 planned unique cases against budget 12; a simple `[:12]` clip drops 39 cases and starves later operations/techniques.
- Day8 D7_execution_feedback: 7 base cases plus 1 feedback case against budget 7; feedback is appended last, so preserving existing order and enforcing 7 necessarily deletes the feedback case under study.
- C0_legacy with a 12-case budget over 15 operations drops operations; `C0_full_oracle` explicitly declares 15 at `conditions.py:47-48`.
- Invalid-case accounting differs depending on whether clipping happens before validation or after repair.
- Historical reports intentionally record `generation_coverage > 1` (`scripts/day10_statistical_analysis.py:1179-1182`), so enforcement redefines `cases_generated`, `generation_coverage`, and all comparisons.

This is a mandatory STOP condition: implementing the cap requires a new operation-selection methodology.

## Ground-Truth Lifecycle Trace

- Differential GT: `agenticapi/evaluation/ground_truth.py:305-322`; missing clean record returns `False` at `:317-320`; `clean_signal is not True` treats inconclusive clean evidence as true at `:322`.
- DeskOps mirror: `agenticapi/evaluation/deskops_domain.py:297-313`, with the same `else False` and `is not True` patterns.
- Flat checker three-state support: `agenticapi/evaluation/oracle_ground.py:171-205`; test examples at `tests/test_research_eval.py:89-99` and `tests/test_deskops_alignment.py:218-233`.
- Metrics consumption: `agenticapi/evaluation/metrics.py:126-154`; `None` values are skipped at `:143`, then `any(values)` collapses at `:146`; GT output fields at `:168-174` and `:256-261`.
- Serialization: `agenticapi/agents/orchestrator.py:404` → `agenticapi/models.py:72-76`; `None` becomes JSON `null`.
- Binary matrix and denominators: `metrics.py:177-191`; GT does not affect TP/FP/FN/TN, precision, recall, or F1.
- Documentation: `docs/evaluation.md:63-86,154-163` defines only clean-pass + fail-under-fault and binary `oracle_gap`/`spurious_detection`/`agreements`; `docs/research_design.md:66-81` lists only binary metrics. No documented rule covers unresolved `None`, mixed/conflicting evidence, or unresolved-count reporting.

This is a mandatory STOP condition: unresolved-evidence metric interpretations are not supported by existing documented definitions.

## Corrected Evaluation Feasibility

- Deterministic conditions can run locally without network or credentials using `DeterministicProvider` (`orchestrator.py:84-90`, `provider.py:330-367`).
- LLM conditions require a configured provider (`orchestrator.py:123-131`); no API key is configured and local Ollama has no installed models. A model pull would require network/cache changes.
- A full corrected matrix is therefore not currently feasible locally without changing resources or the matrix. Deterministic-only corrected runs would be partial and must be labeled incomplete.
- `scripts/day10_statistical_analysis.py` hardcodes historical canonical paths; any corrected analysis must use a new `--output-dir` and must not overwrite Day10 outputs.

## Historical Hash Verification

All checked hashes match Day11.1 baselines:

- Datasets: `shop_openapi3.json` `4a1d500a…f74b`, `shop_openapi3_v2.json` `cb105d2b…f9b`, `deskops_openapi3.json` `7a8b3147…face5b6`.
- `artifacts/day10-statistical-analysis/verification_results.json`: `48ca59fe0b257a3ca16263a622d291abed715ab277b98dcdb58efa66cd74c532`.
- Historical directories: Day4, Day4-1, Day4-2, Day5, Day6, `artifacts/runs`, `oracle-audit`, Day7 canonical run, Day8 canonical run, Day10 analysis, Day11 audit, and Day11.1 fixes all match their preserved hashes.

## Decision

STOP before Phase 2 and Phase 3. No source change, corrected run, historical overwrite, test run, lint run, typecheck, secret scan, commit, push, package installation, paid API, or external production API call was performed in Day11.2.
