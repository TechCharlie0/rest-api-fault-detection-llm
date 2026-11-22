# Budget Enforcement Implementation

## Status

**BLOCKED — NOT IMPLEMENTED.**

No budget-enforcement source change was applied in Day11.2.

The approved policy defines the cap target (final unique generated cases) but not the survivor rule. Implementing a clip would require choosing a new operation-selection methodology, which is an explicit STOP condition.

## Files Not Changed

- `agenticapi/agents/generator.py`
- `agenticapi/agents/orchestrator.py`
- `agenticapi/agents/planner.py`
- `agenticapi/models.py`
- `agenticapi/evaluation/conditions.py`
- `agenticapi/evaluation/baselines.py`
- `configs/*.json`

## Why Implementation Stopped

- Deterministic generation produces 51 unique `(operation_id, technique)` cases for C1_schema with budget 12.
- Existing order is planner priority then operation ID; a stable `[:12]` clip would starve later operations and techniques.
- Day8 D7 feedback case is appended last; a 7-case final cap under existing order removes the feedback case under study.
- C0_legacy has one case per operation; under a 12-case budget over 15 operations, operations would be dropped. `C0_full_oracle` explicitly declares 15.
- Invalid cases consume LLM slots before validation, and repair replaces cases after validation. Choosing pre-validation or post-repair accounting changes the experiment.
- No documented rule determines whether feedback, LLM, or deterministic cases win competing slots.

## Candidate Rules Requiring Approval

Listed without selection:

1. Stable global `[:N]` clip after all appends.
2. Source-priority reservation: feedback → LLM → deterministic.
3. Coverage-first round-robin by operation, then technique.
4. Technique-fair rotation with per-operation cap retained.
5. Derived per-operation quota `N / operation_count` with deterministic tie-break.
6. Two-budget design with base cases and separately counted feedback adaptations.
7. Cap over final executable cases after repair with an explicit replacement rule.
8. Keep the budget nominal and rename Day10 `generation_coverage` to budget utilization.

No rule was chosen or applied.
