# Day 15 Final Report — Comparative Analysis with Valid Denominators

## 1. Scope and Objective
- Produce descriptive comparisons from complete deterministic evidence only.
- Use tri-state GT correctly: unresolved cases are excluded from binary denominators and reported separately.
- Avoid significance, causal, ablation, or domain-superiority claims.

## 2. Evidence Selection
- Primary rows: 12 completed condition-seeds from the dedicated Day13 deterministic Shop v2 and DeskOps runs.
- Supplementary rows: 6 completed condition-seeds found inside the preserved partial Shop v2 LLM run.
- Excluded from all comparisons: 3 `BLOCKED` and 15 `MISSING` condition-seeds from the partial LLM run, plus Day14 replications.
- All 18 completed deterministic rows were accounted for; supplementary rows were not pooled with primary rows.
- Machine-readable evidence: `day15_analysis_rows.csv`, `day15_supplementary_rows.csv`, `day15_comparative_results.json`.

## 3. Denominator Policy
- Binary detection denominators use `metrics.fault_level_matrix` and `metrics.ground_truth.comparable_faults`, where GT resolves cleanly to `True`/`False`.
- `unresolved_fault_count` and `unresolved_case_pairs` are reported separately.
- No unresolved case was counted as a negative, positive, FP, FN, oracle gap, or spurious detection.
- Primary detection rate field: `fault_detection_rate_with_opportunity`, not the broader `fault_detection_rate` that includes no-opportunity faults.

## 4. Group Summary — Shop v2
- `C1_schema`, n=3 seeds:
  - fault detection with opportunity: `1.0`.
  - precision/recall/F1: `1.0 / 1.0 / 1.0`.
  - comparable faults per seed: `1`; unresolved faults per seed: `5`.
  - oracle-gap rate: `0.0`; spurious-detection rate: `0.0`.
  - valid-test rate: `1.0`; operation coverage: `1.0`.
- `C1R_randomized`, n=3 seeds:
  - fault detection with opportunity: `1.0`.
  - precision/recall/F1: `1.0 / 1.0 / 1.0`.
  - comparable faults per seed: `1`; unresolved faults per seed: `5`.
  - oracle-gap rate: `0.0`; spurious-detection rate: `0.0`.
  - valid-test rate: `0.904762`; operation coverage: `1.0`.

## 5. Group Summary — DeskOps
- `C1_schema`, n=3 seeds:
  - fault detection with opportunity: `0.666667`.
  - precision/recall/F1: `1.0 / 0.666667 / 0.8`.
  - comparable faults per seed: `2`; unresolved faults per seed: `4`.
  - oracle-gap rate: `0.0`; spurious-detection rate: `0.0`.
  - valid-test rate: `1.0`; operation coverage: `1.0`.
- `C1R_randomized`, n=3 seeds:
  - fault detection with opportunity: `0.666667`.
  - precision/recall/F1: `1.0 / 0.666667 / 0.8`.
  - comparable faults per seed: `2`; unresolved faults per seed: `4`.
  - oracle-gap rate: `0.0`; spurious-detection rate: `0.0`.
  - valid-test rate: `1.0`; operation coverage: `1.0`.

## 6. Descriptive Deltas
- Within Shop v2, `C1_schema - C1R_randomized` mean detection with opportunity: `0.0`.
- Within DeskOps, `C1_schema - C1R_randomized` mean detection with opportunity: `0.0`.
- Across domains for `C1_schema`, `shop_v2 - deskops` mean detection with opportunity: `0.333333`.
- Across domains for `C1R_randomized`, `shop_v2 - deskops` mean detection with opportunity: `0.333333`.
- Shop v2 `C1R_randomized` valid-test rate is `0.095238` lower than `C1_schema` descriptively; no cause is inferred.
- All 36 descriptive deltas are recorded in `day15_comparative_results.json` with `inference: NOT_PERFORMED`.

## 7. Supplementary Consistency
- The 6 completed deterministic rows inside the partial Shop v2 LLM run matched the corresponding primary rows on all compared fields.
- Result: `PASS`, 6/6 matches; details in `day15_supplementary_consistency.json`.
- These rows were not used to increase sample size or alter primary group means.

## 8. Limitations
- Comparable-fault denominators are extremely small: `1` per Shop v2 seed and `2` per DeskOps seed.
- Unresolved fault counts are larger than comparable counts: `5` per Shop v2 seed and `4` per DeskOps seed.
- No LLM condition completed enough runs to support comparisons.
- No hypothesis tests, confidence intervals, bootstraps, effect-size claims, or causal explanations were run.
- The cross-domain descriptive difference must not be interpreted as domain superiority.

## 9. Verification
- `python artifacts/day15-comparative-analysis/analyze_day15.py` completed successfully.
- `python -m ruff check --no-cache artifacts/day15-comparative-analysis/*.py` → `All checks passed!`.
- `python -m pytest tests/test_day11_3_methodology.py -q` → `8 passed`.
- Important hashes before the report write: 45 present, 45 unchanged, 0 changed, 0 missing.
- Historical hashes before the report write: 16 present, 16 unchanged, 0 changed, 0 missing.
- Manifest delta from the Day12 baseline before the report write: 677 added files, 0 removed, 0 changed.
- Manifest before the report write: 20,221 files; SHA-256 `c02911ec6c45814a9dfab54a09e841e1c941497153ca20e96a25b96bf444e72b`.
- Git status before the report write: 10,859 entries; 29 modified, 10,830 untracked, 0 deleted.

## 10. Compliance
- No source file under `agenticapi/` was modified.
- No blocked or missing row entered a denominator.
- No unresolved GT case was coerced to `False`.
- No invalid/confounded Day12 comparison class was reintroduced.
- No paid or production service was used.

## 11. Classification
- Day15 status: `PASS WITH LIMITATIONS`.
- Descriptive analysis of completed deterministic evidence: `PASS`.
- Statistical inference: `NOT_PERFORMED`.
- LLM comparative analysis: `BLOCKED`.

## 12. Next Steps
- Day16 must audit ablation and robustness evidence using the same exclusion rules and must label missing LLM ablations as incomplete evidence.
- Day17 must validate annotation/human-review integrity without inventing reviewers or labels.
- Day18 must address only focused, evidence-backed implementation or documentation defects.
- Day19 must consolidate research evidence with explicit limitation statements.
- Day20 must recompute final post-report state and preservation.
