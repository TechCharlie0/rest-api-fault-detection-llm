# Independent Day10 Statistical Check

## Method

All calculations were redone from raw per-seed `condition_result.json` files, independent of `scripts/day10_statistical_analysis.py` outputs. No experiments were rerun and no repository files were modified.

## Inventory

246 canonical records were verified, all `COMPLETED`, with 0 missing, 0 duplicates, and 0 non-completed records:

| Experiment | Records |
| --- | ---: |
| phase4_final | 20 |
| day4_ablation | 7 |
| day4_2_v2_aligned | 1 |
| day5_seed_study | 20 |
| day6_equal_budget | 50 |
| day7_ablation | 60 |
| day8_second_dataset | 80 |
| oracle_day3 | 8 |

Canonical directories match the documented final runs. Superseded, blocked, smoke, intermediate, and retry directories are excluded. Noncanonical records found in the audited roots: 411 (BLOCKED 105, COMPLETED 304, FAILED 2). Thirteen additional condition files outside the eight audited roots were also correctly excluded.

## Recalculation Results

- 820 descriptive cells (mean, median, sample standard deviation, min, max across 20 metrics) matched Day10 to `1e-6`.
- 27 core inventory fields matched cell-by-cell.
- 264 baseline deltas matched.
- 9 cross-dataset rows matched.
- Clean pass rate, false alarm rate, fault detection rate, detection-with-opportunity, generation coverage, and execution coverage reproduced exactly.
- Precision, recall, and F1 from `metrics.fault_level_matrix` are internally consistent (`tp/(tp+fp)`, `tp/opportunity_faults`, harmonic mean) for all 246 records. Day10 correctly blanks undefined values.
- Dataset SHA-256 values for the three canonical datasets matched.

## Oracle Audit

- `C1_equal_budget`: `5/12 = 0.416667`.
- `C1_full_budget`: `10/12 = 0.833333`.
- Reported inflation: `0.4166`, confirmed in raw records, `summary.json`, and both audit CSVs.

The "ranking reversal" claim is **not** confirmed as an effect. `C10_oracle_too_strong` and `C1_full_budget` both have detection rate `0.8333`. `scripts/oracle_audit_report.py:52` sorts by `(-detection_rate, condition)`, so `C10...` wins an alphabetical tie and is marked `ranking_reversal: true`. This is tie-breaking, not a genuine rank change caused by oracle choice. The budget/provenance gap reflected by `0.4167` versus `0.8333` is real, but it should not be presented as proof that oracle variants reverse rankings.

## Interpretation Caveats

1. Raw metrics store `0.0` for precision/recall/F1 when opportunity is zero; Day10 blanks these. This is a defensible reporting choice but differs from a naive raw average and from Day7's own report.
2. The oracle inflation compares equal-budget and full-budget runs; budget is confounded with case count and opportunity count (5 versus 10 opportunities).
3. Seeds are repeated runs of one synthetic specification, so no significance claim is warranted.

## Bottom Line

Day10 arithmetic, inventory, and cross-dataset deltas are verified. The only confirmed interpretation error is the oracle ranking-reversal claim. Budget-anomaly values are correctly reported but reveal genuine implementation defects documented in `day10_budget_audit.md`.
