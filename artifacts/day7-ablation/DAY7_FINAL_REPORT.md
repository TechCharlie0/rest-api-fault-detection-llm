# Day 7 Final Report - Complete Ablation Study

Date: 2026-11-21

## 1. Objective and run identity

- Audit and run a single-variable ablation study for planner, validator, execution feedback, repair and oracle choice on `datasets/shop_openapi3_v2.json`.
- Canonical run dir: `artifacts/day7-ablation/runs/20261121T065022Z-day7-ablation`.
- Config: `configs/day7_ablation.json`.
- Dataset SHA-256: `cb105d2b393f062153910b6b97e003e9fa45f47ec205ecab31a9b79917fc3f9b`.
- Baseline condition: `C3_multi_llm` (unchanged).

## 2. Git state

- Initial: HEAD `bd84d12c86149061cb88d1f1447b55cabcf2385d`, 59 porcelain entries (23 modified, 36 untracked), no deletions, branch `main...origin/main`.
- Final: HEAD `bd84d12c86149061cb88d1f1447b55cabcf2385d`, 62 porcelain entries (24 modified, 38 untracked), deletions=0, branch `## main...origin/main`.
- No commit, push, reset, stash, checkout or revert was performed.

## 3. Ablation validity matrix

| Condition | Component | Verdict | Changed vs baseline | Decision |
|---|---|---|---|---|
| `C3_multi_llm` | baseline | VALID_BASELINE | none | Use as unchanged Day 7 baseline (7-case equal budget, canonical oracle, seeds 1-10). |
| `C4_no_planner` | planner | VALID | use_planner=False | Include as single-variable planner ablation. |
| `C5_no_validator` | validator | VALID_AFTER_FIX | use_validator=False | Include as single-variable validator ablation; fix is confined to use_validator=False + repair path. |
| `C6_no_execution_feedback` | execution_feedback | INVALID_NO_OP | use_execution_feedback=False (execution_feedback_enabled remains False in baseline) | Exclude from causal ablation; document as no-op. |
| `C7_no_repair` | repair | CONFOUNDED | use_repair=False and execution_feedback_enabled=True | Exclude from causal ablation; use D7_no_repair instead. |
| `C8_status_oracle` | oracle_choice | VALID | oracle_mode=status | Include as single-variable oracle-scoring ablation. |
| `D7_execution_feedback` | execution_feedback | VALID | execution_feedback_enabled=True | Include as single-variable execution-feedback ablation. |
| `D7_no_repair` | repair | VALID | use_repair=False | Include as single-variable repair ablation. |
| `C9_oracle_status_only through C13_oracle_false_positive_bias` | oracle_choice | CONFOUNDED_HISTORICAL | full-budget deterministic pipeline (80 cases / 8 per operation) plus oracle_variant; different audit_group and no LLM agents | Report separately as historical oracle-variant defect audit; do not mix into Day 7 causal ablation. |

Runtime evidence for each row is in `ablation-validity-matrix.json`.

## 4. Changed files

- Modified: `agenticapi/agents/orchestrator.py` (validator-ablation repair re-filter fix).
- Modified: `agenticapi/evaluation/conditions.py` (C5 description; new D7 conditions).
- Modified: `tests/test_pipeline.py` (single-variable spec checks and runtime ablation tests).
- Modified: `docs/research_design.md` and `docs/research_validity_report.md` (Day 7 addenda).
- New: `configs/day7_ablation.json`.
- New: `artifacts/day7-ablation/` (runs, analysis, CSV, validity matrix, this report).
- No existing tracked artifact or historical result directory was overwritten or deleted.

## 5. Verification

- pytest: 101 passed in 9.54s
- ruff check agenticapi tests: All checks passed
- mypy agenticapi: Success, no issues in 48 source files
- scripts/check_secrets.py: no credential-like strings found
- git HEAD unchanged; no commit/push/reset/stash/checkout/revert; no deletions

## 6. Completion counts and run locations

- `C3_multi_llm`: 10/10 COMPLETED; artifacts under `artifacts/day7-ablation/runs/20261121T065022Z-day7-ablation/C3_multi_llm/seed-*`; statuses=['COMPLETED'].
- `C4_no_planner`: 10/10 COMPLETED; artifacts under `artifacts/day7-ablation/runs/20261121T065022Z-day7-ablation/C4_no_planner/seed-*`; statuses=['COMPLETED'].
- `C5_no_validator`: 10/10 COMPLETED; artifacts under `artifacts/day7-ablation/runs/20261121T065022Z-day7-ablation/C5_no_validator/seed-*`; statuses=['COMPLETED'].
- `C8_status_oracle`: 10/10 COMPLETED; artifacts under `artifacts/day7-ablation/runs/20261121T065022Z-day7-ablation/C8_status_oracle/seed-*`; statuses=['COMPLETED'].
- `D7_execution_feedback`: 10/10 COMPLETED; artifacts under `artifacts/day7-ablation/runs/20261121T065022Z-day7-ablation/D7_execution_feedback/seed-*`; statuses=['COMPLETED'].
- `D7_no_repair`: 10/10 COMPLETED; artifacts under `artifacts/day7-ablation/runs/20261121T065022Z-day7-ablation/D7_no_repair/seed-*`; statuses=['COMPLETED'].

## 7. Per-condition statistics (10-seed mean)

| Condition | Gen | Valid | Exec | Ops covered | Clean pass | Detection | Detection w/ opportunity | F1 | Runtime s | LLM calls |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `C3_multi_llm` | 7.0 | 4.0 | 4.0 | 4.0 | 1.0 | 0.0 | 0.0 | 0.0 | 334.764 | 4.0 |
| `C4_no_planner` | 7.0 | 7.0 | 7.0 | 7.0 | 0.7 | 0.15 | 0.9 | 0.9 | 137.0943 | 2.0 |
| `C5_no_validator` | 7.0 | 7.0 | 7.0 | 7.0 | 0.5714 | 0.0 | 0.0 | 0.0 | 296.5839 | 4.0 |
| `C8_status_oracle` | 7.0 | 4.0 | 4.0 | 4.0 | 1.0 | 0.0 | 0.0 | 0.0 | 301.1487 | 4.0 |
| `D7_execution_feedback` | 7.0 | 4.0 | 4.0 | 4.0 | 1.0 | 0.0 | 0.0 | 0.0 | 271.7728 | 4.0 |
| `D7_no_repair` | 7.0 | 4.0 | 4.0 | 4.0 | 1.0 | 0.0 | 0.0 | 0.0 | 207.7535 | 3.0 |

Deltas versus the baseline mean:

| Ablation | Δ pass | Δ detection | Δ detection w/ opportunity | Δ F1 | Δ ops | Δ runtime s | Δ LLM calls |
|---|---:|---:|---:|---:|---:|---:|---:|
| `C4_no_planner` | -0.3 | 0.15 | 0.9 | 0.9 | 3.0 | -197.6697 | -2.0 |
| `C5_no_validator` | -0.4286 | 0.0 | 0.0 | 0.0 | 3.0 | -38.1801 | 0.0 |
| `C8_status_oracle` | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | -33.6153 | 0.0 |
| `D7_execution_feedback` | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | -62.9912 | 0.0 |
| `D7_no_repair` | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | -127.0105 | -1.0 |

## 8. Fault opportunity denominators

| Condition | Applicable faults | No-opportunity faults (mean) | Detected (mean) | Detection den. | Detection den. (with opportunity) | Observed no-opportunity sets |
|---|---:|---:|---:|---:|---:|---|
| `C3_multi_llm` | 6.0 | 6.0 | 0.0 | 6.0 | 0.0 | F04,F05,F08,F09,F11,F12 |
| `C4_no_planner` | 6.0 | 5.0 | 0.9 | 6.0 | 1.0 | F04,F05,F08,F09,F11; F04,F05,F08,F09,F12 |
| `C5_no_validator` | 6.0 | 5.0 | 0.0 | 6.0 | 1.0 | F04,F05,F08,F09,F12 |
| `C8_status_oracle` | 6.0 | 6.0 | 0.0 | 6.0 | 0.0 | F04,F05,F08,F09,F11,F12 |
| `D7_execution_feedback` | 6.0 | 6.0 | 0.0 | 6.0 | 0.0 | F04,F05,F08,F09,F11,F12 |
| `D7_no_repair` | 6.0 | 6.0 | 0.0 | 6.0 | 0.0 | F04,F05,F08,F09,F11,F12 |

No-opportunity faults are excluded from `detection_rate_with_opportunity`; they are never counted as misses. Where the with-opportunity denominator is zero, the implemented rate is 0.0 and is not statistically informative. Per-seed fault lists are in `day7-ablation-analysis.json` and `day7-seed-results.csv`.

## 9. Dataset and artifact hash verification

- `datasets/shop_openapi3.json`: `4a1d500a6203521748be0972bd78505bcd4483fb252c475f0c583e386941f74b`.
- `datasets/shop_openapi3_v2.json`: `cb105d2b393f062153910b6b97e003e9fa45f47ec205ecab31a9b79917fc3f9b`.
- `artifacts/day4`: `9d3cc81da5440a7640f2270c901492e2abec76572eb8544e5b18c6adc6ae0cdb` (MATCH).
- `artifacts/day4-1-v2-aligned`: `6070ab58a9eeed599672e1a384e9148b85ba0cfd756131b5499e319c8beda090` (MATCH).
- `artifacts/day4-2-v2-aligned`: `8ae15a4e8c24dc47cb9d29c3ea8d4bd6c3c8fffa8c581f27267192fe30ade9de` (MATCH).
- `artifacts/day5-seed-study`: `d8d410b9871b29899146c3ea39b374e1ce8b3705d4501863f1d05d05ee06dc5c` (MATCH).
- `artifacts/day6-equal-budget`: `1b0067dbfabfc933aef897fa0ac48631b05ddb14dd2be82dbb05b4baf05e70c3` (MATCH).
- `artifacts/runs`: `c656bf5a40e6e4a817d014a8af23ae7df1e4f3b9f22df7413baba2890486e993` (MATCH).
- `artifacts/oracle-audit`: `be3579fb065f04ea5df163c6ef8c88ef3c9d3020f66aee78f0ef1ad6c40f915e` (MATCH).
- `artifacts/day7-ablation/runs/20261121T065022Z-day7-ablation`: `d8a116024762bab506552c8bea93dc3f60b6caac96bf390092b6e5c6657c6de5` (new; Day 7 canonical run).

## 10. Limitations and next step

- Ten seeds are repeated runs of one synthetic specification, not independent datasets; statistics are descriptive and no significance test is claimed.
- The local `qwen2.5:1.5b` model is nondeterministic across runs; CPU-only Ollama timing varies and runtime deltas are not a resource-normalized benchmark.
- C6_no_execution_feedback remains a runtime no-op and C7_no_repair remains two-variable confounded; they are documented but excluded from causal claims.
- D7_execution_feedback enables the feedback path, but baseline clean pass rate was 1.0 in every seed, so no clean-run failure triggered replanning; this run shows no observable feedback adaptation, not proof that feedback cannot help.
- C9-C13 remain historical full-budget oracle-defect conditions and are not mixed into the Day 7 equal-budget causal matrix.
- Next step: if follow-up is desired, add independent specs or more seeds for inferential statistics, and keep D7_condition definitions as the canonical single-variable ablation set.
