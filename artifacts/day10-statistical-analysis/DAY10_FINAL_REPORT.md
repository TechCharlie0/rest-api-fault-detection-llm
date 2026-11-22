# Day 10 Statistical Analysis and Cross-Dataset Evaluation

## AUDIT

- Repository: `<repo-root>`
- Git HEAD: `bd84d12c86149061cb88d1f1447b55cabcf2385d`
- Git branch: `main`
- Pre-change Day 10 status: 10134 entries; 27 modified, 10107 untracked, 0 deleted.
- Pre-change manifest: 19495 files; SHA-256 `fab17e65dfe5881fc55a428ae3a87bbfbbfbc92056c063b497b6a2c73e688abe`.
- No reset, stash, checkout, revert, deletion, commit, push, package installation, paid API call, or external production API call was performed.
- Research artifacts were read only; new files are confined to `artifacts/day10-statistical-analysis/`, `scripts/day10_statistical_analysis.py` and this verification record.
- The only pre-existing file changed by tooling was the non-research Ruff cache entry `.ruff_cache/0.14.6/14780313363954777744`; no dataset, annotation, source, report or historical experiment file changed.

## SCOPE AND SELECTION

Canonical per-seed output was selected from final reports and run manifests. Superseded, blocked, smoke, intermediate and retry directories were preserved but excluded from statistics.

| Experiment | Dataset | Run directory | Seeds | Records | Comparability |
| --- | --- | --- | --- | --- | --- |
| phase4_final | Shop API v1 | artifacts/runs/20261118T090640Z-phase4-final | 1-5 | 20 | within-dataset; full-budget v1 primary comparison |
| day4_ablation | Shop API v1 | artifacts/day4/runs/20261120T123821Z-day4-ablation | 1-1 | 7 | within-dataset; historical single-seed v1 ablation |
| day4_2_v2_aligned | Shop API v2 | artifacts/day4-2-v2-aligned/runs/20261120T180258Z-day4-2-v2-aligned | 1-1 | 1 | within-dataset; aligned v2 full-budget reference |
| day5_seed_study | Shop API v2 | artifacts/day5-seed-study/runs/20261120T181124Z-day5-seed-study | 1-10 | 20 | within-dataset; full-budget v2 seed study |
| day6_equal_budget | Shop API v2 | artifacts/day6-equal-budget/runs/20261121T060506Z-day6-equal-budget | 1-10 | 50 | within-dataset; v2 equal-budget final combined run |
| day7_ablation | Shop API v2 | artifacts/day7-ablation/runs/20261121T065022Z-day7-ablation | 1-10 | 60 | within-dataset; v2 equal-budget single-variable ablations |
| day8_second_dataset | DeskOps Facilities Repair API | artifacts/day8-second-dataset/runs/20261121T125027Z-day8-second-dataset | 1-10 | 80 | cross-dataset; independent DeskOps equal-budget replication |
| oracle_day3 | Shop API v1 | artifacts/runs/20261120T121237Z-oracle-day3 | 1-1 | 8 | within-dataset oracle defect audit; one seed and mixed budgets |

Counted records: 246 inventory rows = 246 completed per-seed condition runs, including the one-seed oracle defect audit.

Excluded run directories with condition artifacts:

| Run directory | Records | Statuses |
| --- | --- | --- |
| artifacts/day4-1-v2-aligned/runs/20261120T171657Z-day4-1-v2-aligned | 1 | COMPLETED: 1 |
| artifacts/day4/runs/20261120T123837Z-day4-v2 | 1 | COMPLETED: 1 |
| artifacts/day6-equal-budget/runs/20261121T013142Z-day6-equal-budget | 32 | BLOCKED: 1, COMPLETED: 31 |
| artifacts/day6-equal-budget/runs/20261121T014313Z-day6-equal-budget | 31 | BLOCKED: 1, COMPLETED: 30 |
| artifacts/day6-equal-budget/runs/20261121T020005Z-day6-equal-budget | 34 | BLOCKED: 1, COMPLETED: 33 |
| artifacts/day6-equal-budget/runs/20261121T022028Z-day6-equal-budget | 32 | BLOCKED: 1, COMPLETED: 31 |
| artifacts/day6-equal-budget/runs/20261121T041413Z-day6-equal-budget | 40 | COMPLETED: 40 |
| artifacts/day6-equal-budget/runs/20261121T051743Z-day6-equal-budget | 50 | COMPLETED: 50 |
| artifacts/day7-ablation/runs/20261121T063500Z-day7-smoke-c5 | 1 | BLOCKED: 1 |
| artifacts/day7-ablation/runs/20261121T063714Z-day7-smoke-c5b | 1 | COMPLETED: 1 |
| artifacts/day8-second-dataset/runs/20261121T124931Z-day8-second-dataset | 20 | COMPLETED: 20 |
| artifacts/day8-second-dataset/runs/20261121T175524Z-day8-c8-seed-1 | 1 | BLOCKED: 1 |
| artifacts/day8-second-dataset/runs/20261121T175542Z-day8-c8-seed-2 | 1 | BLOCKED: 1 |
| artifacts/day8-second-dataset/runs/20261121T175600Z-day8-c8-seed-3 | 1 | BLOCKED: 1 |
| artifacts/day8-second-dataset/runs/20261121T175619Z-day8-c8-seed-4 | 1 | BLOCKED: 1 |
| artifacts/day8-second-dataset/runs/20261121T175637Z-day8-c8-seed-5 | 1 | BLOCKED: 1 |
| artifacts/day8-second-dataset/runs/20261121T175655Z-day8-c8-seed-6 | 1 | BLOCKED: 1 |
| artifacts/day8-second-dataset/runs/20261121T175714Z-day8-c8-seed-7 | 1 | BLOCKED: 1 |
| artifacts/day8-second-dataset/runs/20261121T175747Z-day8-c8-seed-10 | 1 | BLOCKED: 1 |
| artifacts/day8-second-dataset/runs/20261121T175747Z-day8-c8-seed-8 | 1 | BLOCKED: 1 |
| artifacts/day8-second-dataset/runs/20261121T175747Z-day8-c8-seed-9 | 1 | BLOCKED: 1 |
| artifacts/day8-second-dataset/runs/20261121T175907Z-day8-c8-seed-1-retry | 1 | BLOCKED: 1 |
| artifacts/day8-second-dataset/runs/20261121T175907Z-day8-c8-seed-10-retry | 1 | BLOCKED: 1 |
| artifacts/day8-second-dataset/runs/20261121T175907Z-day8-c8-seed-2-retry | 1 | COMPLETED: 1 |
| artifacts/day8-second-dataset/runs/20261121T175907Z-day8-c8-seed-3-retry | 1 | COMPLETED: 1 |
| artifacts/day8-second-dataset/runs/20261121T175907Z-day8-c8-seed-4-retry | 1 | COMPLETED: 1 |
| artifacts/day8-second-dataset/runs/20261121T175907Z-day8-c8-seed-5-retry | 1 | BLOCKED: 1 |
| artifacts/day8-second-dataset/runs/20261121T175907Z-day8-c8-seed-6-retry | 1 | COMPLETED: 1 |
| artifacts/day8-second-dataset/runs/20261121T175907Z-day8-c8-seed-7-retry | 1 | BLOCKED: 1 |
| artifacts/day8-second-dataset/runs/20261121T175907Z-day8-c8-seed-8-retry | 1 | COMPLETED: 1 |
| artifacts/day8-second-dataset/runs/20261121T175907Z-day8-c8-seed-9-retry | 1 | COMPLETED: 1 |
| artifacts/day8-second-dataset/runs/20261121T184124Z-day8-c8-retry2 | 2 | COMPLETED: 2 |
| artifacts/day8-second-dataset/runs/20261121T184133Z-day8-c8-seed-1-retry2 | 1 | COMPLETED: 1 |
| artifacts/day8-second-dataset/runs/20261121T185156Z-day8-c8-seed-10-retry2 | 1 | BLOCKED: 1 |
| artifacts/day8-second-dataset/runs/20261122T020258Z-day8-c8-seed-10-retry3 | 1 | COMPLETED: 1 |
| artifacts/runs/20261117T170014Z-cli-smoke | 3 | COMPLETED: 3 |
| artifacts/runs/20261117T170256Z-baseline | 30 | BLOCKED: 21, COMPLETED: 9 |
| artifacts/runs/20261117T170447Z-final-baseline | 30 | BLOCKED: 21, COMPLETED: 9 |
| artifacts/runs/20261117T170741Z-report | 30 | BLOCKED: 21, COMPLETED: 9 |
| artifacts/runs/20261117T171353Z-audit-final | 30 | BLOCKED: 21, COMPLETED: 9 |
| artifacts/runs/20261117T174347Z-v2-test | 1 | COMPLETED: 1 |
| artifacts/runs/20261117T174549Z-v2-test | 1 | FAILED: 1 |
| artifacts/runs/20261117T174550Z-v2-test | 1 | FAILED: 1 |
| artifacts/runs/20261118T081137Z-phase4-pilot-c2b | 1 | BLOCKED: 1 |
| artifacts/runs/20261118T081201Z-phase4-pilot-c2c | 1 | COMPLETED: 1 |
| artifacts/runs/20261118T081840Z-phase4-pilot-c3a | 1 | COMPLETED: 1 |
| artifacts/runs/20261118T083304Z-phase4-pilot-c2d | 1 | COMPLETED: 1 |
| artifacts/runs/20261118T083725Z-phase4-pilot-c3b | 1 | COMPLETED: 1 |
| artifacts/runs/20261118T085356Z-phase4-pilot-c3c | 1 | COMPLETED: 1 |
| artifacts/runs/20261118T090628Z-phase4-check-c1 | 2 | COMPLETED: 2 |
| artifacts/runs/20261118T175016Z-c0-verified-20261118 | 3 | COMPLETED: 3 |
| artifacts/runs/20261118T190209Z | 3 | COMPLETED: 3 |
| artifacts/runs/20261120T085155Z-audit-day1 | 3 | COMPLETED: 3 |

## METHOD

- Source of truth: each `condition_result.json`; summary JSON/CSV artifacts were used to select canonical runs and to cross-check provenance only.
- Statistics: count, mean, median, sample standard deviation, minimum and maximum over seeds within one experiment/condition/dataset.
- Missing values are blank; they are never converted to zero.
- `generation_coverage = cases_generated / max_cases_total` when a budget exists; `execution_coverage = cases_executed / cases_generated` when generated cases exist.
- `fault_detection_rate` is detected faults divided by the full catalogue; it is not a miss rate.
- `fault_detection_rate_with_opportunity`, recall and F1 are blank when a condition has zero fault opportunities; no-opportunity faults are not counted as missed.
- Precision is blank when no fault-pair decision exists; values in `metrics.fault_level_matrix` were used instead of the top-level `None` placeholders.
- No statistically significant findings are claimed. Seeds are repeated runs of one synthetic specification, not independent datasets.

## INVENTORY CHECKS

| Experiment | Expected | Observed | Missing | Duplicates | Non-completed |
| --- | --- | --- | --- | --- | --- |
| phase4_final | 20 | 20 | 0 | 0 | 0 |
| day4_ablation | 7 | 7 | 0 | 0 | 0 |
| day4_2_v2_aligned | 1 | 1 | 0 | 0 | 0 |
| day5_seed_study | 20 | 20 | 0 | 0 | 0 |
| day6_equal_budget | 50 | 50 | 0 | 0 | 0 |
| day7_ablation | 60 | 60 | 0 | 0 | 0 |
| day8_second_dataset | 80 | 80 | 0 | 0 | 0 |
| oracle_day3 | 8 | 8 | 0 | 0 | 0 |

The oracle audit has one seed per condition. `artifacts/oracle-audit/` CSV/JSON files are derived summaries cross-checked against the per-seed run, not independent evidence.

## RESULTS

Descriptive means by experiment and condition. Blank cells are missing or undefined, not zero.

| Experiment | Condition | n | Gen cover | Exec cover | Clean pass | False alarm | Opportunities | Detected | Detection | Detection w/ opp | FP | Seconds |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| phase4_final | C0_legacy | 5 | 1.250000 | 1 | 1 | 0 | 5 | 1 | 0.083333 | 0.200000 | 0 | 0.822612 |
| phase4_final | C1_schema | 5 | 4.250000 | 1 | 1 | 0 | 10 | 10 | 0.833333 | 1 | 0 | 2.878228 |
| phase4_final | C2_single_llm | 5 | 1 | 1 | 0.750000 | 0.250000 | 6 | 5 | 0.416667 | 0.833333 | 1 | 238.110012 |
| phase4_final | C3_multi_llm | 5 | 1 | 0.916667 | 0.454545 | 0.545455 | 7 | 4 | 0.333333 | 0.571429 | 6 | 510.090805 |
| day4_ablation | C0_legacy | 1 | 0.187500 | 1 | 1 | 0 | 5 | 1 | 0.083333 | 0.200000 | 0 | 0.734900 |
| day4_ablation | C1R_randomized | 1 | 0.637500 | 1 | 0.980392 | 0.019608 | 10 | 10 | 0.833333 | 1 | 0 | 2.625493 |
| day4_ablation | C1_equal_budget | 1 | 1 | 1 | 1 | 0 | 5 | 5 | 0.416667 | 1 | 0 | 0.739078 |
| day4_ablation | C1_full_budget | 1 | 0.637500 | 1 | 0.980392 | 0.019608 | 10 | 10 | 0.833333 | 1 | 0 | 2.556175 |
| day4_ablation | C1_schema | 1 | 0.637500 | 1 | 0.980392 | 0.019608 | 10 | 10 | 0.833333 | 1 | 0 | 2.628408 |
| day4_ablation | C6_no_execution_feedback | 1 | 0.637500 | 1 | 0.980392 | 0.019608 | 10 | 10 | 0.833333 | 1 | 0 | 2.647589 |
| day4_ablation | C7_no_repair | 1 | 0.650000 | 1 | 0.961538 | 0.038462 | 10 | 10 | 0.833333 | 1 | 0 | 2.608107 |
| day4_2_v2_aligned | C1_schema | 1 | 0.212500 | 1 | 1 | 0 | 4 | 4 | 0.666667 | 1 | 0 | 0.484663 |
| day5_seed_study | C1R_randomized | 10 | 0.212500 | 1 | 0.964706 | 0.035294 | 4 | 4 | 0.666667 | 1 | 0 | 0.462665 |
| day5_seed_study | C1_schema | 10 | 0.212500 | 1 | 1 | 0 | 4 | 4 | 0.666667 | 1 | 0 | 0.462803 |
| day6_equal_budget | C0_legacy | 10 | 1 | 1 | 1 | 0 | 1 | 0 | 0 | 0 | 0 | 0.219271 |
| day6_equal_budget | C1R_randomized | 10 | 1 | 1 | 0.914286 | 0.085714 | 1 | 1 | 0.166667 | 1 | 0 | 0.209601 |
| day6_equal_budget | C1_schema | 10 | 1 | 1 | 1 | 0 | 1 | 1 | 0.166667 | 1 | 0 | 0.272500 |
| day6_equal_budget | C2_single_llm | 10 | 1 | 1 | 0.585714 | 0.414286 | 1 | 0.100000 | 0.016667 | 0.100000 | 0.900000 | 92.836590 |
| day6_equal_budget | C3_multi_llm | 10 | 1 | 0.571429 | 1 | 0 | 0 | 0 | 0 |  | 0 | 248.978683 |
| day7_ablation | C3_multi_llm | 10 | 1 | 0.571429 | 1 | 0 | 0 | 0 | 0 |  | 0 | 334.764046 |
| day7_ablation | C4_no_planner | 10 | 1 | 1 | 0.700000 | 0.300000 | 1 | 0.900000 | 0.150000 | 0.900000 | 0.100000 | 137.094344 |
| day7_ablation | C5_no_validator | 10 | 1 | 1 | 0.571429 | 0.428571 | 1 | 0 | 0 | 0 | 1 | 296.583886 |
| day7_ablation | C8_status_oracle | 10 | 1 | 0.571429 | 1 | 0 | 0 | 0 | 0 |  | 0 | 301.148679 |
| day7_ablation | D7_execution_feedback | 10 | 1 | 0.571429 | 1 | 0 | 0 | 0 | 0 |  | 0 | 271.772807 |
| day7_ablation | D7_no_repair | 10 | 1 | 0.571429 | 1 | 0 | 0 | 0 | 0 |  | 0 | 207.753495 |
| day8_second_dataset | C1R_randomized | 10 | 1 | 1 | 1 | 0 | 3 | 2 | 0.333333 | 0.666667 | 0 | 0.191566 |
| day8_second_dataset | C1_schema | 10 | 1 | 1 | 1 | 0 | 3 | 2 | 0.333333 | 0.666667 | 0 | 0.291092 |
| day8_second_dataset | C3_multi_llm | 10 | 1 | 1 | 0.857143 | 0.142857 | 3 | 2 | 0.333333 | 0.666667 | 0 | 265.634709 |
| day8_second_dataset | C4_no_planner | 10 | 1 | 1 | 1 | 0 | 3 | 2 | 0.333333 | 0.666667 | 0 | 153.683491 |
| day8_second_dataset | C5_no_validator | 10 | 1 | 1 | 0.857143 | 0.142857 | 3 | 2 | 0.333333 | 0.666667 | 0 | 346.439681 |
| day8_second_dataset | C8_status_oracle | 10 | 1 | 1 | 0.857143 | 0.142857 | 3 | 1 | 0.166667 | 0.333333 | 0 | 1276.932140 |
| day8_second_dataset | D7_execution_feedback | 10 | 1.142857 | 1 | 0.875000 | 0.125000 | 3 | 2 | 0.333333 | 0.666667 | 0 | 651.581911 |
| day8_second_dataset | D7_no_repair | 10 | 1 | 1 | 0.857143 | 0.142857 | 3 | 2 | 0.333333 | 0.666667 | 0 | 402.170725 |
| oracle_day3 | C0_full_oracle | 1 | 1 | 1 | 1 | 0 | 5 | 5 | 0.416667 | 1 | 0 | 0.755129 |
| oracle_day3 | C10_oracle_too_strong | 1 | 0.637500 | 1 | 1 | 0 | 10 | 10 | 0.833333 | 1 | 0 | 2.638456 |
| oracle_day3 | C11_oracle_auth_blind | 1 | 0.637500 | 1 | 1 | 0 | 10 | 8 | 0.666667 | 0.800000 | 0 | 2.536010 |
| oracle_day3 | C12_oracle_state_blind | 1 | 0.637500 | 1 | 1 | 0 | 10 | 8 | 0.666667 | 0.800000 | 0 | 2.691423 |
| oracle_day3 | C13_oracle_false_positive_bias | 1 | 0.637500 | 1 | 0.372549 | 0.627451 | 10 | 6 | 0.500000 | 0.600000 | 5 | 2.619017 |
| oracle_day3 | C1_equal_budget | 1 | 1 | 1 | 1 | 0 | 5 | 5 | 0.416667 | 1 | 0 | 0.753231 |
| oracle_day3 | C1_full_budget | 1 | 0.637500 | 1 | 1 | 0 | 10 | 10 | 0.833333 | 1 | 0 | 2.643877 |
| oracle_day3 | C9_oracle_status_only | 1 | 0.637500 | 1 | 1 | 0 | 10 | 6 | 0.500000 | 0.600000 | 0 | 2.514452 |

Full per-metric counts, medians, standard deviations, minima and maxima are in `descriptive_statistics.csv`. Structured deltas against each experiment's stated baseline are in `condition_comparison.json`.

## CROSS-DATASET COMPARISON

Only same-condition, same-7-case-ceiling comparisons between Shop and DeskOps are reported below. Differences are descriptive.

| Condition | Shop run | DeskOps run | Shop pass | DeskOps pass | Shop det. w/ opp | DeskOps det. w/ opp | Delta det. | Shop FP | DeskOps FP | Descriptive label |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| C1_schema | day6_equal_budget | day8_second_dataset | 1 | 1 | 1 | 0.666667 | -0.333333 | 0 | 0 | detection present on both datasets |
| C1R_randomized | day6_equal_budget | day8_second_dataset | 0.914286 | 1 | 1 | 0.666667 | -0.333333 | 0 | 0 | detection present on both datasets |
| C3_multi_llm | day6_equal_budget | day8_second_dataset | 1 | 0.857143 |  | 0.666667 |  | 0 | 0 | inconclusive or no comparable opportunity |
| C3_multi_llm | day7_ablation | day8_second_dataset | 1 | 0.857143 |  | 0.666667 |  | 0 | 0 | inconclusive or no comparable opportunity |
| C4_no_planner | day7_ablation | day8_second_dataset | 0.700000 | 1 | 0.900000 | 0.666667 | -0.233333 | 0.100000 | 0 | detection present on both datasets |
| C5_no_validator | day7_ablation | day8_second_dataset | 0.571429 | 0.857143 | 0 | 0.666667 | 0.666667 | 1 | 0 | not replicated descriptively |
| C8_status_oracle | day7_ablation | day8_second_dataset | 1 | 0.857143 |  | 0.333333 |  | 0 | 0 | inconclusive or no comparable opportunity |
| D7_execution_feedback | day7_ablation | day8_second_dataset | 1 | 0.875000 |  | 0.666667 |  | 0 | 0 | inconclusive or no comparable opportunity |
| D7_no_repair | day7_ablation | day8_second_dataset | 1 | 0.857143 |  | 0.666667 |  | 0 | 0 | inconclusive or no comparable opportunity |

An independent dataset increases confidence only where the direction is preserved; absolute rates are not attributed to a single variable because schema, fault catalogue, authorization rules and mock state differ.

## ORACLE AUDIT

The derived oracle-audit summaries report an equal-budget fair score of 0.4167 versus a canonical full-budget reported score of 0.8333, an inflation of 0.4166. `C10_oracle_too_strong` outranks canonical `C1_full_budget` in the audit ranking, so oracle choice materially affects reported rankings. These are descriptive audit findings from one seed.

Some conditions generate more cases than the nominal configured ceiling: phase4 C1_schema averages 4.25x its 12-case setting, and Day 8 D7_execution_feedback averages 1.14x its 7-case setting. Generation coverage above 1 is retained as observed rather than clipped.

## VALIDITY

See `validity_and_limitations.md` for confirmed, suspected, unresolved and corrected threats. Most importantly: Day 9 R2 annotations were assisted, R1 provenance is not independently verified, and the identical R1/R2 labels are not independent human-validation evidence.

## VERIFICATION

| Check | Result | Detail |
| --- | --- | --- |
| py_compile | PASS | scripts/day10_statistical_analysis.py compiles. |
| pytest | PASS | 123 passed in 13.02s. |
| ruff | PASS | ruff check agenticapi scripts tests: All checks passed. |
| mypy | PASS | mypy agenticapi: Success, no issues found in 56 source files. |
| secret_scan | PASS | scripts/check_secrets.py: no credential-like strings found in scanned files. |
| dataset_hashes | PASS | 3 dataset SHA-256 values match baseline. |
| historical_hashes | PASS | 12 dataset and experiment hashes match baseline using find/sort/sha256sum method. |
| canonical_inventory | PASS | 246 expected and 246 observed completed per-seed condition records; 0 missing, 0 duplicates, 0 non-completed. |
| manifest_no_overwrite | PARTIAL | 19494 of 19495 pre-existing files unchanged; 0 missing; 1 changed file is Ruff cache .ruff_cache/0.14.6/14780313363954777744. |
| reproducibility | PASS | Rerun to /tmp/day10-repro.XIJ5Xd produced byte-identical outputs to artifacts/day10-statistical-analysis. |
| git_state | PASS | HEAD bd84d12c86149061cb88d1f1447b55cabcf2385d, branch main, 10142 status entries: 27 modified, 10115 untracked, 0 deleted; 8 new entries are the Day 10 script, six analysis outputs and this verification record. |

## FILES

- `experiment_inventory.csv`
- `descriptive_statistics.csv`
- `cross_dataset_comparison.csv`
- `condition_comparison.json`
- `validity_and_limitations.md`
- `verification_results.json`
- `scripts/day10_statistical_analysis.py`

## NEXT STEP

Report these results to the user and wait for approval. Do not write the research paper or start Day 11.
