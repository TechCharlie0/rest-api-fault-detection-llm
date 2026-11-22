# Global Budget Enforcement Audit

## Verdict

**APPROVAL REQUIRED.** Do not enforce a global `max_cases_total` cap in Day11.1.

The observed overruns are real, but the existing project documentation treats the configured budget as a nominal/LLM-output budget rather than a final post-generation quota. Turning it into a hard cap changes case selection, operation coverage, feedback-condition behavior, and comparability with all historical artifacts.

## Observed Overruns

- `C1_schema` phase4-final: 51 generated cases with configured total budget 12 → `51/12 = 4.25`.
- `D7_execution_feedback` Day8: 8 generated cases with configured total budget 7 → `8/7 = 1.142857`.
- Other conditions with `per_op=8` and total budget 7 can also produce 8 cases because the per-operation cap wins.

## Lifecycle Evidence

- Config default: `agenticapi/models.py:468` (`max_cases_per_operation=8`) and `:474` (`max_cases_total=80`).
- Runner → orchestrator path: `agenticapi/evaluation/runner.py:25-31`, `agenticapi/agents/orchestrator.py:80-101`.
- Planner applies `max_cases_per_operation` per operation (`agenticapi/agents/planner.py:74-111`) and clamps LLM plans to the per-operation cap (`planner.py:160-166`).
- Planner ordering is deterministic (`planner.py:187`), but feedback operations get priority `+1000` (`planner.py:99-100`).
- Deterministic generation applies only `item.max_cases` (`agenticapi/agents/generator.py:867-903`).
- Fallback returns all deterministic cases when enabled (`generator.py:825-848`).
- LLM schema sets `maxItems = max_cases_total` only to avoid token truncation (`generator.py:786-798`), and parsing clips raw output before validation (`generator.py:948-953`), so invalid raw cases consume slots.
- Dedupe keeps the first `(operation_id, technique)` pair (`generator.py:748-757`); feedback is appended after dedupe (`generator.py:857,902`).
- Orchestration feedback can append more cases and increments `cases_generated` (`orchestrator.py:243-310`).
- Repair replaces invalid cases rather than appending (`agenticapi/agents/repairer.py:40-92`, `orchestrator.py:147-175`).
- `cases_generated` is len of generated cases plus adaptations (`orchestrator.py:144,306`), not a clamped final count.

## Why This Is Not a Safe Fix

- `scripts/day10_statistical_analysis.py:1179-1182` explicitly records that configured budget is not a guaranteed quota and that coverage above 1 is retained.
- `artifacts/day10-statistical-analysis/DAY10_FINAL_REPORT.md:187` and `validity_and_limitations.md:23` preserve the same interpretation.
- A final `cases[:max_cases_total]` clip would drop operation/technique coverage and can remove the feedback case under study for `D7_execution_feedback`.
- It would change `cases_generated`, `generation_coverage`, condition behavior, and all cross-condition comparisons.
- There is no documented survivor rule for choosing which cases to keep when several sources exceed the cap.
- Repair replacement means the final executable count is smaller than the generated count; clipping before or after repair gives different experiments.

## C0_legacy

- `agenticapi/evaluation/baselines.py:10-30` yields exactly one functional case per operation.
- That fits the default 80-case total and the 7-case Shop-v2 configurations, verified by `tests/test_runner.py:174`.
- Declaring a larger C0 budget would change the condition policy and still require explicit approval.

## Required Approval Decision

Explicit approval is needed for:

1. Whether `max_cases_total` is a raw LLM-output budget, a final generated-case budget, or a final executable-case budget.
2. Which source wins when deterministic, LLM, and feedback cases compete for slots.
3. Whether invalid cases and repair replacements count against the cap.
4. Whether C0_legacy receives a larger explicit budget.
5. Whether historical artifacts must be regenerated under a new versioned directory.

No code or historical artifact was changed for this finding.
