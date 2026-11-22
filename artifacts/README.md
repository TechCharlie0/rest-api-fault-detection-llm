# Artifacts

This directory holds preserved research evidence. The git-ignored `runs/` tree
contains original per-run evidence, while named directories are retained as
historical records. Do not delete or rewrite these directories: blocked, aborted,
and partial runs are part of the audit trail.

## Original audit run

`runs/20261117T171353Z-audit-final`

This is the original historical run described in the first README results
section:

- Config: `configs/default.json`
- Seeds: 1, 2, 3
- Conditions: `C0`–`C8`
- Result: 9 completed condition/seed runs; 21 blocked because no LLM provider
  was configured; 0 failed.
- `C0_legacy`: 15 cases, clean pass 1.0, 1/12 faults detected with the historical
  `status < 500` oracle.
- `C1_schema` and `C1R_randomized`: 51 cases, clean pass 1.0, 12/12 faults
  detected in that preserved run.
- `C2`–`C8`: `BLOCKED` in this original run.

At the run root:

- `summary.json` — aggregate metrics
- `results.csv` — per-condition/seed rows
- `charts/pass_rate.svg`, `charts/fault_detection.svg`
- `SHA256SUMS` — 488-file artifact integrity manifest (`sha256sum -c SHA256SUMS`)

Each condition/seed directory contains analysis, plan, raw/executable cases,
validation, generated tests, clean results, fault results, traces, and
`condition_result.json`.

`coverage.json` records the original local test coverage run (aggregate 80%).

## Day5–Day8 primary runs

These are later, separate experiments. They are not replacements for the
original audit run and should not be pooled with it.

| Stage | Primary evidence | What it contains |
|---|---|---|
| Day5 equal-budget seed study | `day5-seed-study/runs/20261120T181124Z-day5-seed-study` | Shop v2, deterministic provider, seeds 1–10, C1_schema and C1R_randomized, 80-case configured base budget; 10/10 completed each. |
| Day6 equal-budget LLM comparison | `day6-equal-budget/runs/20261121T051743Z-day6-equal-budget` and `day6-equal-budget/runs/20261121T060506Z-day6-equal-budget` | Local Ollama `qwen2.5:1.5b`, seeds 1–10, shared seven-case ceiling; C3 and C2 final batches. Only the final C2 re-run is used in the Day6 analysis. |
| Day7 ablation study | `day7-ablation/runs/20261121T065022Z-day7-ablation` | Shop v2, six conditions, seeds 1–10, 60/60 completed; single-variable ablation conditions with a shared seven-case ceiling. |
| Day8 second dataset | `day8-second-dataset/runs/20261121T125027Z-day8-second-dataset/summary.json` | Synthetic DeskOps API, eight conditions, seeds 1–10, 80/80 completed; a separate synthetic domain, not a real-world replication. |

Read the corresponding `DAY6_FINAL_REPORT.md`, `DAY7_FINAL_REPORT.md`, and
`DAY8_FINAL_REPORT.md`, plus `day5-seed-analysis.json`, before interpreting any
run directory. Metrics are descriptive; repeated seeds are not independent
datasets.

## Corrected evaluation and audit artifacts

Day9–Day11 transitional audits are retained for provenance. The final corrected
evaluation and audit trail is:

| Directory | Purpose |
|---|---|
| `day12-corrected-evaluation-design/` | Corrected configs, matrices, and exclusion rules; no experiments were run. |
| `day13-corrected-execution/` | Corrected deterministic runs, partial Shop LLM run, provider evidence, and limitation report. |
| `day14-integrity-reproducibility/` | Integrity checks and deterministic reproducibility comparisons. |
| `day15-comparative-analysis/` | Descriptive analysis of 12 primary deterministic rows; 6 partial-run rows are supplementary. |
| `day16-ablation-robustness-audit/` | Ablation coverage and robustness audit; no causal-effect claims. |
| `day17-human-validation-audit/` | Annotation-integrity audit and a blinded but blank reviewer package. |
| `day18-focused-fixes/` | Ground-truth completeness fixes, documentation correction, regression tests, and verification. |
| `day19-research-evidence-consolidation/` | Evidence matrix, claim ledger, limitations, and structured paper material. |
| `day20-final-audit/` | Final audit, file/experiment inventories, verification results, preservation report, and release readiness. |

Start with `day20-final-audit/FINAL_PROJECT_AUDIT.md` and
`day20-final-audit/RELEASE_READINESS.md` for the final status.

## Supplementary retries and partial runs

Some directories preserve failed, blocked, timed-out, or retry evidence rather
than primary results:

- Day6 aborted full-run attempts remain under `day6-equal-budget/runs/`; the
  final analysis uses only the stated primary batches.
- Day8 blocked and timed-out C8 attempts are preserved separately; only
  completed C8 results were merged into the primary 80-run summary.
- Day13's corrected Shop LLM run is partial and was aborted after Ollama read
  timeouts; it is not a completed matrix.
- Day14 rerun directories support reproducibility checks and do not replace the
  Day13 originals.
- Day15's six rows from the partial Shop LLM run are supplementary only.
- Day17's human-validation package contains blinded materials and blank
  templates; it contains no reviewer labels.

These records are retained so that missing evidence remains visible and is not
mistaken for a negative result.

## Preservation notes

`artifacts/runs/` is git-ignored, but named historical evidence directories are
retained in the repository where present. The Day20 final audit records the
final verification and preservation checks. No artifact cleanup or deletion is
recommended; blocked and partial evidence is part of the research record.
