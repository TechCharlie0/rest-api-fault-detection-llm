# Day 9 Final Audit and Honest Reporting

Date: 2026-11-22  
Repository: `<repo-root>`  
Git HEAD: `bd84d12c86149061cb88d1f1447b55cabcf2385d`

Status: **infrastructure complete; annotation files structurally complete; independent human validation NOT completed.**

## 1. Audit scope and method

This audit inspected the existing Day 9 artifacts without recreating infrastructure and without modifying annotation CSVs, analysis outputs, source datasets, contracts, scripts, or historical artifacts. The only repository deliverable changed by this audit is this report.

Artifacts examined:

- `artifacts/day9-human-validation/blinded_review_package/reviewer1_template.csv`
- `artifacts/day9-human-validation/blinded_review_package/reviewer2_template.csv`
- `artifacts/day9-human-validation/blinded_review_package/reviewer2_workspace/reviewer2_template.csv`
- `artifacts/day9-human-validation/blinded_review_package/reviewer2_workspace/reviewer2_template.csv.save`
- `artifacts/day9-human-validation/blinded_review_package/reviewer2_workspace/reviewer2_template.csv.save.1`
- `artifacts/day9-human-validation/blinded_review_package/reviewer1_template_before_human_review.csv`
- `artifacts/day9-human-validation/blinded_review_package/adjudication_template.csv`
- `artifacts/day9-human-validation/reviewer-analysis/annotation_analysis.json`
- `artifacts/day9-human-validation/reviewer-analysis/agreement_summary.csv`
- `scripts/day9_analyze_annotations.py`
- `agenticapi/evaluation/human_validation.py`

The generated analysis was reproduced into `/tmp/day9-final-audit-repro` using the current R1 file and the R2 workspace file; both reproduced outputs were byte-identical to the committed workspace artifacts.

## 2. Completed infrastructure

The Day 9 workflow infrastructure is present and functional:

- `agenticapi/evaluation/human_validation.py` defines the shared schema, ID validation, CSV I/O, no-human-data guard, and agreement computation.
- `scripts/day9_build_sample.py` builds the stable 28-sample blinded package from canonical Day 7 and Day 8 runs.
- `scripts/day9_analyze_annotations.py` computes raw agreement, Cohen's kappa, missing-pair counts, unclear/not-applicable counts, and adjudication status.
- `tests/test_day9_human_validation.py` covers sample validation, no-human-data refusal, and agreement behavior.
- `artifacts/day9-human-validation/` contains the protocol, guidelines, sampling log, private mapping, reviewer package, analysis outputs, and reports.
- `artifacts/day9-human-validation/blinded_review_package/` contains contracts, blinded sample evidence, reviewer templates, adjudication template, and instructions.

The analyzer correctly refuses to generate agreement outputs when both templates contain no judgments. It also excludes blank, `UNCLEAR`, and `NOT_APPLICABLE` pairs from agreement denominators rather than treating them as agreement.

## 3. Annotation inventory and structural audit

Allowed label values were checked against `annotation_guidelines.md`:

- `case_validity`: `VALID`, `INVALID`, `UNCLEAR`
- `operation_input_validity`: `VALID`, `INVALID`, `UNCLEAR`
- `assertion_correctness`: `CORRECT`, `INCORRECT`, `NOT_APPLICABLE`, `UNCLEAR`
- `expected_result_correctness`: `CORRECT`, `INCORRECT`, `UNCLEAR`
- `run_b_failure_genuine`: `YES`, `NO`, `NOT_APPLICABLE`, `UNCLEAR`
- `false_positive_classification`: `GENUINE_FALSE_POSITIVE`, `CORRECT_FAILURE`, `CASE_DEFECT`, `NOT_APPLICABLE`, `UNCLEAR`
- `overall_quality`: `MEANINGFUL`, `NOT_MEANINGFUL`, `UNCLEAR`
- `confidence`: `HIGH`, `MEDIUM`, `LOW`

| Artifact | Rows | Filled judgment rows | Reviewer IDs | Header/columns | IDs | Labels | Comments |
| --- | ---: | ---: | --- | --- | --- | --- | --- |
| `reviewer1_template.csv` | 28 | 28 | `R1` × 28 | 11 columns, correct header | HV-0001–HV-0028, unique, in order | all allowed | 28/28 non-empty |
| `reviewer2_template.csv` (main package) | 28 | 0 | blank × 28 | 11 columns, correct header | HV-0001–HV-0028, unique, in order | blank | 0/28 non-empty |
| `reviewer2_workspace/reviewer2_template.csv` | 28 | 28 | `R2` × 28 | 11 columns, correct header | HV-0001–HV-0028, unique, in order | all allowed | 28/28 non-empty |
| `reviewer2_workspace/reviewer2_template.csv.save.1` | 28 | 28 | `R2` × 28 | 11 columns, correct header | HV-0001–HV-0028, unique, in order | all allowed | 28/28 non-empty |
| `reviewer2_workspace/reviewer2_template.csv.save` | 9 | 9 | `R2` × 9 | 11 columns, correct header | partial draft | all allowed | 9/9 non-empty |
| `adjudication_template.csv` | 0 | 0 | n/a | 6 columns, correct header | n/a | n/a | n/a |

Structural conclusion:

- The current R1 file and the R2 workspace file are structurally valid completed annotation CSVs.
- The main package R2 template remains blank; the completed R2 judgments exist only in the `reviewer2_workspace/` copy and its save files.
- No duplicate IDs, missing IDs, extra columns, missing comments, or out-of-vocabulary labels were found in the two completed files.
- No adjudication rows exist.

## 4. Provenance and annotation status

### R1

`reviewer1_template_before_human_review.csv` preserves the prior state in which 25 rows were marked `AI_PRELIMINARY_NOT_HUMAN_VALIDATION` with `AI_PRELIMINARY_REVIEW_REQUIRED` in `comments_evidence`. The current `reviewer1_template.csv` has 28 rows labeled `R1` and no preliminary marker. All 25 previously marked rows changed in reviewer ID, labels, and/or comments.

This audit does **not** verify that the current R1 file was produced by a genuinely independent human reviewer. It is structurally valid, but its provenance must be documented before it is used as human-validation evidence.

### R2

The R2 annotations in `reviewer2_workspace/reviewer2_template.csv` were **assisted**. They must **not** be presented as independent inter-reviewer validation unless a genuinely independent reviewer actually completed them under the blinded protocol and that provenance is recorded. The save files show a partial draft followed by a complete draft; they do not establish reviewer independence.

No row in any completed file was marked human-approved by this audit.

### Independence finding

The current R1 and assisted R2 files have identical labels in all eight judgment fields for all 28 samples:

- `case_validity`: 0 differences
- `operation_input_validity`: 0 differences
- `assertion_correctness`: 0 differences
- `expected_result_correctness`: 0 differences
- `run_b_failure_genuine`: 0 differences
- `false_positive_classification`: 0 differences
- `overall_quality`: 0 differences
- `confidence`: 0 differences

This perfect label alignment reinforces that the outputs must be treated as an exploratory comparison, not independent human agreement.

## 5. Generated agreement analysis verification

The existing analysis artifacts were regenerated with:

```bash
python3 scripts/day9_analyze_annotations.py \
  --reviewer1 artifacts/day9-human-validation/blinded_review_package/reviewer1_template.csv \
  --reviewer2 artifacts/day9-human-validation/blinded_review_package/reviewer2_workspace/reviewer2_template.csv \
  --output-dir /tmp/day9-final-audit-repro
```

Both outputs were byte-identical to:

- `artifacts/day9-human-validation/reviewer-analysis/annotation_analysis.json`
- `artifacts/day9-human-validation/reviewer-analysis/agreement_summary.csv`

Therefore the generated JSON and CSV correctly reflect the R1 file and the assisted R2 workspace file. They do **not** establish human inter-reviewer validity. The generator's `"status": "HUMAN_ANALYSIS"` and `"human_annotations_received": true` fields are mechanical labels from the script; for study interpretation they are superseded by this audit's classification: **EXPLORATORY_ASSISTED_COMPARISON_ONLY**.

Adjudication remains `PENDING`, consistent with the empty adjudication template. No adjudicated labels were fabricated.

## 6. Exploratory comparison results

These results are reported only as an exploratory comparison of two non-independent/shared-provenance annotation files.

| Field | n compared | Raw agreement | Cohen's kappa | Excluded pairs | Interpretation |
| --- | ---: | ---: | ---: | ---: | --- |
| `case_validity` | 28 | 1.0 | 1.0 | 0 | Mechanically identical labels; not independent agreement. |
| `operation_input_validity` | 28 | 1.0 | 1.0 | 0 | Mechanically identical labels; not independent agreement. |
| `assertion_correctness` | 19 | 1.0 | 1.0 | 9 | 9 pairs excluded as unclear/not applicable. |
| `expected_result_correctness` | 28 | 1.0 | undefined | 0 | Both reviewers used only `CORRECT`; kappa denominator is zero. |
| `run_b_failure_genuine` | 0 | undefined | undefined | 28 | No comparable pairs. |
| `false_positive_classification` | 0 | undefined | undefined | 28 | No comparable pairs. |
| `overall_quality` | 28 | 1.0 | 1.0 | 0 | Mechanically identical labels; not independent agreement. |

### Undefined kappa

`expected_result_correctness` has raw agreement 1.0 but undefined Cohen's kappa because both files assign `CORRECT` to all 28 samples. Expected agreement is therefore 1.0, making the kappa denominator `1 - expected_agreement = 0`. Kappa cannot be computed in that situation.

### Zero-comparable-pair fields

`run_b_failure_genuine` and `false_positive_classification` have `n = 0` because all 28 pairs are `UNCLEAR`, `NOT_APPLICABLE`, or otherwise non-comparable. The analyzer reports `"note": "no comparable pairs"` and leaves `raw_agreement`, `expected_agreement`, and `kappa` empty/null. No kappa should be inferred for these fields.

## 7. Limitations

- R2 annotations were assisted and are not independent human validation.
- R1 provenance is not independently verified for the 25 rows that replaced the AI-preliminary snapshot.
- All eight judgment fields are label-identical between R1 and R2, so kappa 1.0 values are not meaningful evidence of independent agreement.
- The 28 samples are purposive, small, and class-imbalanced; no confidence intervals are reported.
- Run B failure correctness and false-positive classification have no comparable pairs because available evidence was insufficient.
- The main `reviewer2_template.csv` is blank; completed R2 data is only in the workspace copy.
- The analyzer does not itself enforce the allowed label vocabulary; structural validation was performed separately in this audit.
- No third reviewer has adjudicated disagreements; adjudication status remains pending.

## 8. Work required for genuine independent validation

1. Provision two genuinely independent reviewers with fresh blank copies of the blinded package only.
2. Record reviewer provenance, completion dates, and confirmation that the private mapping and prior annotations were not consulted.
3. Verify both returned CSVs structurally and confirm all labels are in the allowed vocabulary.
4. If disagreements remain, have a third independent reviewer complete `adjudication_template.csv`; otherwise keep adjudication pending.
5. Re-run `scripts/day9_analyze_annotations.py` using the genuine independent files and report kappa only for fields with comparable pairs.
6. Explain any undefined kappa or zero-comparable-pair fields in the final study report.
7. Do not describe AgenticAPI as human-validated until those steps are completed.

## 9. Verification results

Commands run during this audit:

| Command | Result |
| --- | --- |
| `python3 -m pytest` | `123 passed in 13.77s` |
| `python3 -m ruff check agenticapi scripts tests` | `All checks passed!` |
| `python3 -m mypy agenticapi` | `Success: no issues found in 56 source files` |
| `python3 scripts/check_secrets.py` | `no credential-like strings found in scanned files` |
| R1/R2 structural audit | passed |
| Analysis reproduction | `annotation_analysis.json` and `agreement_summary.csv` byte-identical |
| Adjudication check | template empty; status `PENDING` retained |

Historical dataset and artifact hashes were recomputed and all matched the prior baselines:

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

## 10. Files changed by this audit

New repository file:

- `artifacts/day9-human-validation/DAY9_FINAL_AUDIT_REPORT.md`

Modified repository files by this audit: none.

No annotation CSV, analysis JSON/CSV, contract, script, test, dataset, historical artifact, or report other than this audit report was modified. Temporary audit outputs were written only under `/tmp/day9-final-audit-*`.

## 11. Git state

HEAD before and after this audit: `bd84d12c86149061cb88d1f1447b55cabcf2385d`.

Git status before modification: `10133` entries total; `27` modified, `10106` untracked, `0` deleted.

Git status after this report: `10134` entries total; `27` modified, `10107` untracked, `0` deleted. The only new status entry is `?? artifacts/day9-human-validation/DAY9_FINAL_AUDIT_REPORT.md`.

No commit, push, reset, stash, checkout, revert, deletion, destructive cleanup, package installation, paid API call, or external production API call was performed.
