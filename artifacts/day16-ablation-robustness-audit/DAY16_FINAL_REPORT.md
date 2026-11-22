# Day 16 Final Report — Ablation and Robustness Audit

## 1. Scope and Objective
- Audit the Day12 ablation design against actually executed evidence.
- Separate deterministic robustness observations from incomplete LLM ablation evidence.
- Preserve blocked and missing rows as limitations rather than treating them as negative results.

## 2. Inputs
- `artifacts/day12-corrected-evaluation-design/day12_run_manifest.json`.
- Day13 deterministic Shop v2 run, partial Shop v2 LLM run, and deterministic DeskOps run.
- Day15 primary analysis rows and group summaries.
- Day14 integrity and reproducibility reports.

## 3. Method
- Built one inventory row for every planned group/domain/condition/seed.
- Assigned each row its observed status from `condition_result.json` when present, otherwise `MISSING`.
- Marked only `COMPLETED` rows usable as observations.
- Computed seed-level min, max, range, and mean for deterministic robustness fields.
- Did not run new experiments and did not modify source code or historical artifacts.

## 4. Ablation Coverage
- Total inventoried condition-seeds: 78.
- Observed statuses: 24 `COMPLETED`, 6 `BLOCKED`, 48 `MISSING`.
- `deterministic_generation`: `COMPLETE`, 12/12 completed.
- `llm_baseline_vs_single_variable_ablations`: `BLOCKED`, 0/15 completed; 3 blocked `C3_multi_llm`, 12 missing.
- `measurement_ablation`: `BLOCKED`, 0/3 completed; all `C8_status_oracle` missing.
- `cross_domain_robustness`: `PARTIAL`, 12/48 completed; 3 blocked, 33 missing.

## 5. Deterministic Robustness
- Shop v2 `C1_schema` and `C1R_randomized`: detection-with-opportunity range `0.0`; precision/recall/F1 ranges `0.0`; oracle-gap and spurious-detection ranges `0.0`; operation-coverage range `0.0`.
- DeskOps `C1_schema` and `C1R_randomized`: detection-with-opportunity range `0.0`; precision/recall/F1 ranges `0.0`; oracle-gap and spurious-detection ranges `0.0`; operation-coverage range `0.0`.
- Shop v2 `C1R_randomized` valid-test-rate range: `0.142857`.
- All other deterministic groups had valid-test-rate range `0.0`.
- These are seed-level stability descriptions only, not significance or generalization claims.

## 6. Ablation Limits
- No completed LLM baseline exists.
- No completed planner ablation, validator ablation, repair ablation, execution-feedback ablation, or status-oracle measurement ablation exists.
- Therefore no ablation effect size, direction, interaction, or causal interpretation is available.
- `C6_no_execution_feedback` and `C7_no_repair` remain excluded for invalid/no-op or confounded design reasons.
- Legacy/oracle-defect conditions remain excluded.

## 7. Blocked and Missing Evidence
- `C3_multi_llm` seeds `1`, `2`, `3` are `BLOCKED` because of local Ollama read timeouts.
- `C4_no_planner`, `C5_no_validator`, `D7_no_repair`, `D7_execution_feedback`, and `C8_status_oracle` are `MISSING` in Shop v2.
- All non-deterministic DeskOps conditions are `MISSING` because the full DeskOps LLM matrix was not attempted after the timeout evidence.
- Missing evidence was not counted as failure, zero effect, or negative outcome.

## 8. Verification
- `python artifacts/day16-ablation-robustness-audit/audit_day16.py` completed successfully.
- `python -m ruff check --no-cache artifacts/day16-ablation-robustness-audit/*.py` → `All checks passed!`.
- `python -m pytest tests/test_day11_3_methodology.py -q` → `8 passed`.
- Important hashes before the report write: 45 present, 45 unchanged, 0 changed, 0 missing.
- Historical hashes before the report write: 16 present, 16 unchanged, 0 changed, 0 missing.
- Manifest delta from the Day12 baseline before the report write: 683 added files, 0 removed, 0 changed.
- Manifest before the report write: 20,227 files; SHA-256 `76b077cedb44e942a78ff51e967cfb97c045f11a2e830b11f6d811379cc887fa`.
- Git status before the report write: 10,865 entries; 29 modified, 10,836 untracked, 0 deleted.

## 9. Machine-Readable Artifacts
- `artifacts/day16-ablation-robustness-audit/day16_ablation_inventory.csv`
- `artifacts/day16-ablation-robustness-audit/day16_robustness_summary.csv`
- `artifacts/day16-ablation-robustness-audit/day16_ablation_robustness_results.json`
- `artifacts/day16-ablation-robustness-audit/day16_preservation_check.json`

## 10. Compliance
- No unresolved GT case entered a binary denominator.
- No blocked or missing condition-seed was used as an observation.
- No unsupported significance, causal, ablation, or cross-domain claim was made.
- No paid, production, or external service was used.
- No historical artifact was modified or deleted.

## 11. Classification
- Day16 status: `PASS WITH LIMITATIONS`.
- Deterministic robustness audit: `PASS`.
- LLM ablation audit: `BLOCKED`.
- Causal/ablation effect reporting: `NOT_PERFORMED`.

## 12. Next Steps
- Day17 must audit human-review and annotation integrity without inventing reviewers or agreement.
- Day18 must fix only focused, evidence-backed defects and preserve historical outputs.
- Day19 must consolidate claims with explicit incomplete-evidence limitations.
- Day20 must complete final verification, inventory, and release-readiness classification.
