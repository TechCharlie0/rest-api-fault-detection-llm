# Budget Accounting and Metrics

Status: APPROVED POLICY IMPLEMENTED

## Per-run accounting artifact

`generation_accounting.json` records:

| Field | Meaning |
|---|---|
| `initial` | Accounting snapshot from the first generator invocation. |
| `feedback` | Accounting snapshot from the feedback adaptation invocation, when feedback ran. |
| `feedback_cases_generated_total` | Initial feedback cases plus feedback adaptation cases. |
| `final_executable_cases` | Cases executed after validation, policy checks, and repair. |

Each snapshot contains `source`, `budget_limit`, `raw_generated_attempts`, `raw_attempts_within_budget`, `llm_raw_attempts`, `invalid_generated_cases`, `duplicate_generated_cases`, `base_cases_before_cap`, `base_cases_after_cap`, `base_cases_dropped_by_cap`, and `feedback_cases_generated`.

## `metrics["case_budget"]`

| Field | Meaning |
|---|---|
| `max_cases_total` | Configured base budget. |
| `max_cases_per_operation` | Configured per-operation limit. |
| `generation_source` | `deterministic`, `deterministic_fallback`, or `llm`. |
| `feedback_generation_source` | Source of the feedback adaptation generator call. |
| `raw_generated_attempts` | Raw attempts across initial and feedback generation calls. |
| `raw_attempts_within_budget` | Raw attempts considered within the budget. |
| `invalid_generated_cases` | Raw generated entries that could not become cases. |
| `duplicate_generated_cases` | Entries removed by the existing dedupe identity. |
| `unique_generated_cases` / `base_cases_before_cap` | Unique base cases before clipping. |
| `base_cases_after_cap` / `base_generated_cases` | Base cases retained after clipping. |
| `base_cases_dropped_by_cap` | Base cases removed by clipping. |
| `feedback_generated_cases` | Feedback cases generated across both invocations. |
| `feedback_added_cases` | New feedback cases added after the base cap. |
| `feedback_executed_cases` | New feedback cases that became executable. |
| `total_generated_cases` | `base_generated_cases + feedback_generated_cases`. |
| `final_generated_cases` | Total generated cases recorded on the condition result. |
| `final_executable_cases` | Cases actually executed. |
| `repair_replaced_cases` | Repair replacements, accounted separately from the base cap. |
| `accounting` | Full nested initial/feedback snapshots. |

This is not an equal-total-execution-budget comparison: feedback is additive under the approved Day11.3 policy.
