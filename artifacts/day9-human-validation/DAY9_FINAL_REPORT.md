# Day 9 Final Report: Human-Validation Infrastructure

Date: 2026-11-22
Repository: `<repo-root>`
Git HEAD: `bd84d12c86149061cb88d1f1447b55cabcf2385d`
Status: **implementation complete; human data collection PENDING**

## 1. Objective and scope

Day 9 adds a reproducible, blinded human-validation workflow for AgenticAPI. It does **not**
claim that human validation was completed. No reviewers, annotations, adjudications, agreement
scores or human-validated conclusions were created.

The workflow samples only the canonical Day 7 and Day 8 runs, produces a blinded review package,
keeps source identity in a private mapping, and provides a standard-library analyzer that will
compute raw agreement and Cohen's kappa only if genuine reviewer files are supplied.

## 2. Sampling frame and procedure

Canonical sources:

- Day 7: `artifacts/day7-ablation/runs/20261121T065022Z-day7-ablation` (Shop v2).
- Day 8: `artifacts/day8-second-dataset/runs/20261121T125027Z-day8-second-dataset` (DeskOps Facilities Repair API).

`scripts/day9_build_sample.py` uses a fixed 28-slot table with stable IDs `HV-0001`-`HV-0028`.
Each slot reads actual case/result artifacts; no result or label was inferred from a report.
Slots 1-14 use Day 7 and slots 15-28 use Day 8.

Achieved sample:

- Total: 28; Day 7: 14; Day 8: 14; skipped: 0.
- Categories: `clean_pass` 10, `clean_fail` 6, `detected_fault` 6, `invalid_case` 5, `incomplete_assertions` 1.
- Conditions: `C3_multi_llm` 5, `C4_no_planner` 5, `C5_no_validator` 4,
  `C8_status_oracle` 3, `D7_execution_feedback` 4, `D7_no_repair` 3,
  `C1_schema` 2, `C1R_randomized` 2.

This is a purposive diagnostic sample, not a probability sample. It must not be weighted as a
population estimate.

## 3. Blinding design

The blinded package maps Shop v2 to `API-A` and DeskOps to `API-B`, and labels runs only as
`Run A`/`Run B`. It exposes request steps, assertions, expected status, outcomes, status codes
and neutral evidence notes.

Excluded from the blinded package: condition names, fault IDs, automated predictions or
detected-fault lists, seed/source paths, ground-truth fields and mapping metadata.
A scan of every file in `artifacts/day9-human-validation/blinded_review_package/` found no
condition labels, fault IDs (`F01`, `F12`, `L01`, `L06`), prediction fields or source paths.

Private provenance remains only in:

- `artifacts/day9-human-validation/sample_mapping_private.csv`
- `artifacts/day9-human-validation/sampling_log.json`

## 4. Reviewer materials

The blinded package contains:

- `blinded_sample.csv` — 28 neutral evidence rows.
- `reviewer1_template.csv` — blank independent reviewer 1 sheet.
- `reviewer2_template.csv` — blank independent reviewer 2 sheet.
- `adjudication_template.csv` — blank third-reviewer sheet.
- `annotation_guidelines.md` — label vocabulary and decision rules.
- `reviewer_instructions.md` — completion and return rules.
- `README.md` — package manifest.

Reviewer IDs are blank and cannot be fabricated by the builder. `sample_id` values are fixed and
validated against the `HV-\d{4}` pattern and duplicate detection.

## 5. Annotation schema

`agenticapi.evaluation.human_validation.py` defines the shared schema:

- Metadata: `sample_id`, `reviewer_id`.
- Judgments: `case_validity`, `operation_input_validity`, `assertion_correctness`,
  `expected_result_correctness`, `run_b_failure_genuine`, `false_positive_classification`,
  `overall_quality`, `confidence`, `comments_evidence`.
- Adjudication: `sample_id`, `field`, `adjudicated_label`, `adjudicator_ids`,
  `consensus_reached`, `notes`.

Allowed labels are validated in the guidelines and analyzer. Blank, `UNCLEAR` and
`NOT_APPLICABLE` values are excluded from agreement denominators rather than treated as
agreement.

## 6. Agreement analysis

`scripts/day9_analyze_annotations.py` computes:

- Pair count and raw agreement per field.
- Cohen's kappa per field, with `None` when undefined.
- Missing-pair and unclear/not-applicable counts.
- Adjudication status (`PENDING` when no adjudication rows exist).

No confidence intervals were added because the sample is small and purposive.

Running the analyzer on the current blank templates produced:

```text
NO_HUMAN_DATA: annotation templates contain no reviewer judgments
No agreement outputs were generated.
```

`annotation_analysis.json` and `agreement_summary.csv` were confirmed absent. Human agreement
metrics are therefore **NOT REPORTED**.

## 7. Files created

- `agenticapi/evaluation/human_validation.py`
- `scripts/day9_build_sample.py`
- `scripts/day9_analyze_annotations.py`
- `tests/test_day9_human_validation.py`
- `artifacts/day9-human-validation/annotation_guidelines.md`
- `artifacts/day9-human-validation/reviewer_instructions.md`
- `artifacts/day9-human-validation/sampling_method.md`
- `artifacts/day9-human-validation/DAY9_FINAL_REPORT.md`
- `artifacts/day9-human-validation/sample_mapping_private.csv`
- `artifacts/day9-human-validation/sampling_log.json`
- `artifacts/day9-human-validation/blinded_review_package/README.md`
- `artifacts/day9-human-validation/blinded_review_package/annotation_guidelines.md`
- `artifacts/day9-human-validation/blinded_review_package/reviewer_instructions.md`
- `artifacts/day9-human-validation/blinded_review_package/blinded_sample.csv`
- `artifacts/day9-human-validation/blinded_review_package/reviewer1_template.csv`
- `artifacts/day9-human-validation/blinded_review_package/reviewer2_template.csv`
- `artifacts/day9-human-validation/blinded_review_package/adjudication_template.csv`

## 8. Files modified

- `docs/research_design.md` — Day 9 human-validation protocol addendum.
- `docs/research_validity_report.md` — Day 9 validity/limitations addendum.

No Day 3-Day 8 experiment results, reports, datasets or canonical artifacts were modified.

## 9. Test results and verification

Final commands and results:

- `python3 -m pytest -q`: **120 passed** (113 pre-existing plus 7 new Day 9 tests).
- `python3 -m ruff check agenticapi scripts tests`: **All checks passed**.
- `python3 -m mypy agenticapi`: **Success: no issues found in 56 source files**.
- `python3 scripts/check_secrets.py`: **no credential-like strings found in scanned files**.
- Analyzer no-data check: no agreement outputs written.
- Blinding scan: no forbidden condition, fault, prediction or source-path tokens in the blinded package.

New tests use synthetic in-memory/temporary rows only; no synthetic labels were written to Day 9
artifacts and no test result is presented as human data.

## 10. Historical artifact integrity

Expected hashes from Day 8 final verification were recomputed and matched:

| Artifact | SHA-256 |
| --- | --- |
| `datasets/shop_openapi3.json` | `4a1d500a6203521748be0972bd78505bcd4483fb252c475f0c583e386941f74b` |
| `datasets/shop_openapi3_v2.json` | `cb105d2b393f062153910b6b97e003e9fa45f47ec205ecab31a9b79917fc3f9b` |
| `datasets/deskops_openapi3.json` | `7a8b3147f77a55962a84d6a2143a32d20909d15c06d65a40c3843705fface5b6` |
| `artifacts/day4` | `9d3cc81da5440a7640f2270c901492e2abec76572eb8544e5b18c6adc6ae0cdb` |
| `artifacts/day4-1-v2-aligned` | `6070ab58a9eeed599672e1a384e9148b85ba0cfd756131b5499e319c8beda090` |
| `artifacts/day4-2-v2-aligned` | `8ae15a4e8c24dc47cb9d29c3ea8d4bd6c3c8fffa8c581f27267192fe30ade9de` |
| `artifacts/day5-seed-study` | `d8d410b9871b29899146c3ea39b374e1ce8b3705d4501863f1d05d05ee06dc5c` |
| `artifacts/day6-equal-budget` | `1b0067dbfabfc933aef897fa0ac48631b05ddb14dd2be82dbb05b4baf05e70c3` |
| `artifacts/runs` | `c656bf5a40e6e4a817d014a8af23ae7df1e4f3b9f22df7413baba2890486e993` |
| `artifacts/oracle-audit` | `be3579fb065f04ea5df163c6ef8c88ef3c9d3020f66aee78f0ef1ad6c40f915e` |
| Day 7 canonical run | `d8a116024762bab506552c8bea93dc3f60b6caac96bf390092b6e5c6657c6de5` |
| Day 8 canonical run | `ff6cc103b7c4faae45866af196b32c4cd972997866b79e86332c116682391e4f` |

## 11. Issues encountered and resolutions

- User-provided path `<repo-root>` was not a git repository and contained no Day 8 report; work used the actual repository `<repo-root>`.
- Initial builder script imported `REVIEWER_FIELDS` unused; removed.
- Ruff reported import ordering and formatting issues in new files; fixed with Ruff's safe fixer/formatter and re-ran full verification.
- Human annotations were unavailable; the analyzer correctly refused to generate agreement outputs. This is the expected PENDING state, not a failure.

## 12. Current Git status

After this report is written: branch `main`, `git status --porcelain` shows 78 entries total:
27 modified, 51 collapsed untracked paths, 0 deletions. The untracked count is the default
collapsed-directory view; it is not an all-files file count. The Day 9 additions account for
four new source/test files plus the new `artifacts/day9-human-validation/` tree; the remaining
entries are the preserved pre-existing Day 3-Day 8 working-tree state.

No commit, push, reset, stash, checkout, revert, destructive cleanup, package install, paid API
call or external production API call was performed.

## 13. Remaining work

Human validation itself remains PENDING:

1. Give two independent reviewers only the blinded package.
2. Collect their completed `reviewer1_template.csv` and `reviewer2_template.csv` without consulting the private mapping.
3. If they disagree, complete `adjudication_template.csv`.
4. Run:
   ```bash
   python3 scripts/day9_analyze_annotations.py \
     --reviewer1 <completed-reviewer1.csv> \
     --reviewer2 <completed-reviewer2.csv> \
     --adjudication <completed-adjudication.csv> \
     --output-dir artifacts/day9-human-validation
   ```
5. Update this report with the genuine reviewer count and agreement results only after real annotations exist. Until then, do not describe AgenticAPI as human-validated.
