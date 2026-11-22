# Budget Policy and Coverage Audit

## Approved Policy

`max_cases_total` should apply to the final unique generated test-case set across deterministic, LLM, fallback, and feedback paths. Invalid generated cases count; repair replacements do not consume extra slots; feedback may use only remaining slots.

## Coverage Impact

### C1_schema

- Budget: 12.
- Current deterministic plan: 51 unique `(operation_id, technique)` cases.
- Existing generation order: planner priority, then operation ID (`agenticapi/agents/planner.py:187`), then technique order.
- A 12-case clip drops 39 cases and cannot cover all 15 Shop v1 operations.
- This changes the condition from broad schema/technique coverage to an arbitrary prefix of that coverage.

### Day8 D7_execution_feedback

- Budget: 7.
- Base cases: 7.
- Feedback case: 1, appended after dedupe (`agenticapi/agents/generator.py:857,902`; `orchestrator.py:243-310`).
- A 7-case final cap preserves existing order only by removing the feedback case under study.
- Reserving a feedback slot requires deciding which base case loses coverage.

### C0_legacy

- One functional case per operation (`agenticapi/evaluation/baselines.py:10-30`).
- Fits Shop v2's 7-operation budget.
- Under a 12-case Shop v1 budget, 3 of 15 operations would be dropped.
- `C0_full_oracle` explicitly declares 15 (`agenticapi/evaluation/conditions.py:47-48`), so a shared 12-case cap would change condition distinctions.

### Invalid and Repaired Cases

- LLM raw output is clipped before validation (`generator.py:953`), so invalid cases consume slots.
- Repair replaces cases by `case_id` (`repairer.py:40-92`; `orchestrator.py:147-175`), so cap placement before or after repair changes final coverage.

## Fairness Conclusion

A deterministic selection rule exists only after choosing a new methodology. "Preserve existing order wherever possible" conflicts with "avoid operation starvation" and "keep feedback behavior" in the observed cases.

**STOP** is mandatory. See `approval_required_changes.md` for alternatives.
