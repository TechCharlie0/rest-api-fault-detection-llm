# AgenticAPI — Day 11 Final Technical Audit

## Scope

This audit reviewed Day 10 budget anomalies, independently recomputed Day 10 statistics, reviewed source code, evaluated research validity, audited reproducibility, and ran tests/security checks. It is read-only with respect to research artifacts and source code: no historical experiment was rerun, no methodology was changed, no packages were installed, no paid or external production API was called, and no commit or push was made.

The confirmed budget-enforcement and metric-definition defects below could change historical interpretations. They are documented, not fixed. Approval is required before any methodology-changing fix.

## Git State

- Repository: `<repo-root>`
- HEAD before and after audit: `bd84d12c86149061cb88d1f1447b55cabcf2385d`
- Branch: `main`
- Remote: `origin https://github.com/TechCharlie0/rest-api-fault-detection-llm.git` (fetch and push)
- Day 11 baseline status: 10142 entries; 27 modified, 10115 untracked, 0 deleted.
- Final status: 10149 entries; 27 modified, 10122 untracked, 0 deleted. The 7 added entries are the audit deliverables.
- Day 11 baseline manifest: 19504 files; SHA-256 `9f406e92f3b0907802f610bf5a14b4f8f200bd94321d875ef11638bd534a29c6`.
- Final manifest comparison: all 19504 baseline files unchanged and 0 missing; only the 7 audit documents were added.

## Confirmed Findings

1. `max_cases_total` is only fully enforced on the LLM generation path. Deterministic generation caps cases per operation but not globally, so phase4 `C1_schema` generated 51 cases against a configured ceiling of 12 (`4.25x`). This is a genuine budget-enforcement defect plus a metric-interpretation issue.
2. Execution-feedback adaptation appends generated cases after generation without a remaining-budget clamp, so Day8 `D7_execution_feedback` generated 8 cases against a 7-case ceiling (`1.142857x`). No duplicate case IDs or duplicate `(operation_id, technique)` pairs were found for either anomaly.
3. Day10 arithmetic is reproducible: 246 canonical records, 820 descriptive cells, 264 condition deltas, 9 cross-dataset rows, and 27 core inventory fields matched independent recalculation with zero discrepancies.
4. Day10's oracle "ranking reversal" is a tie artifact: `C10_oracle_too_strong` and canonical `C1_full_budget` both have detection rate `0.8333`; alphabetical tie-breaking in `scripts/oracle_audit_report.py:52` ranks `C10...` first. The claimed ranking effect is unsupported, although the `0.4167` versus `0.8333` budget/oracle-provenance gap is confirmed.
5. FP computation in `agenticapi/evaluation/metrics.py:180-185` counts faults with any clean failure as false positives, contradicting `docs/evaluation.md` which requires the fault not to be in the detected set. Precision/F1 derived from this could change if corrected; stop for approval.
6. Differential ground truth maps missing/inconclusive clean evidence to `False` rather than `None` (`agenticapi/evaluation/ground_truth.py:317-322`, `agenticapi/evaluation/deskops_domain.py:308-313`), potentially turning unresolved cases into confirmed detections.
7. Statistical significance is not claimed and is not warranted: seeds are repeated runs of one synthetic specification, not independent datasets.
8. Day9 R2 annotations are assisted and R1 provenance is unverified; identical R1/R2 labels are shared-provenance evidence, not independent human agreement.

## Verification

- Full pytest: `123 passed in 13.16s`.
- Targeted tests (`tests/test_agents.py`, `tests/test_runner.py`, `tests/test_pipeline.py`, `tests/test_security.py`, `tests/test_oracle_variants.py`): 56 passed.
- Ruff with `--no-cache`: `All checks passed!`
- Mypy: `Success: no issues found in 56 source files`.
- Secret scan: `no credential-like strings found in scanned files`.
- Day10 analysis reproducibility: 7 generated files compared byte-for-byte against an independent rerun; 0 mismatches.
- 12 historical dataset/experiment hashes matched their Day10 baselines.
- Day11 baseline manifest comparison after all checks: 0 baseline files changed and 0 missing before deliverables were written.

## Ruff Cache Change

The pre-existing Ruff cache file `.ruff_cache/0.14.6/14780313363954777744` changed during Day10, before the Day11 baseline:

- Day10 baseline: `f5ca72da6f4d1b37b9cfc12a412667cd6b3dca6b3172d9cb804ed325540f10d4`
- Day11 baseline and current: `e395fe3d614674de9053cf0f165d393c6ed01940d63ea4bb1008088f663a6c97`
- Current size: 258 bytes; content preview names `scripts/day10_statistical_analysis.py`.

It was not cleaned or deleted. Day11 Ruff checks used `--no-cache` and did not change it further.

## Files

Deliverables created under `artifacts/day11-technical-audit/`:

- `artifacts/day11-technical-audit/DAY11_FINAL_REPORT.md`
- `artifacts/day11-technical-audit/day10_budget_audit.md`
- `artifacts/day11-technical-audit/day10_statistics_independent_check.md`
- `artifacts/day11-technical-audit/code_review_findings.md`
- `artifacts/day11-technical-audit/research_validity_audit.md`
- `artifacts/day11-technical-audit/reproducibility_audit.md`
- `artifacts/day11-technical-audit/fixes_applied.md`

Pre-existing tracked files modified before Day 11 and preserved unchanged by Day 11 (27):

- `README.md`
- `agenticapi/agents/generator.py`
- `agenticapi/agents/oracle.py`
- `agenticapi/agents/orchestrator.py`
- `agenticapi/agents/planner.py`
- `agenticapi/evaluation/conditions.py`
- `agenticapi/evaluation/fault_runner.py`
- `agenticapi/evaluation/faults.py`
- `agenticapi/evaluation/metrics.py`
- `agenticapi/evaluation/oracle_ground.py`
- `agenticapi/evaluation/runner.py`
- `agenticapi/llm/schemas.py`
- `agenticapi/mock_api/server.py`
- `agenticapi/mock_api/store.py`
- `agenticapi/models.py`
- `configs/default.json`
- `datasets/shop_openapi3_v2.json`
- `docs/index.md`
- `docs/limitations.md`
- `docs/research_design.md`
- `docs/research_validity_report.md`
- `tests/test_agents.py`
- `tests/test_llm.py`
- `tests/test_mock_api.py`
- `tests/test_pipeline.py`
- `tests/test_runner.py`
- `tests/test_spec.py`

No tracked source, test, config, dataset, annotation, historical report, or experiment artifact was modified by Day 11.

## Decision Point

Stop for user approval before applying any budget-enforcement, metric-definition, differential-ground-truth, or ablation-definition change. Do not write the paper. Do not start Day 12.
