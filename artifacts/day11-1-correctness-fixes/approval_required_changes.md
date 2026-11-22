# Approval-Required Changes

No change in this category was applied during Day11.1.

## 1. Global Budget Enforcement

- Files: `agenticapi/agents/generator.py`, `agenticapi/agents/orchestrator.py`, `agenticapi/agents/planner.py`, `agenticapi/models.py`.
- Proposal: enforce `max_cases_total` across deterministic, LLM, fallback, and feedback-generated cases.
- Why blocked: no documented survivor rule; clipping would change operation coverage, feedback-condition behavior, `cases_generated`, `generation_coverage`, and historical comparability.
- Approval questions:
  - Is the cap raw LLM output, final generated cases, or final executable cases?
  - Which source wins when deterministic, LLM, and feedback cases compete?
  - Do invalid cases and repair replacements count against the cap?
  - Should C0_legacy get a larger explicit budget?
  - Should corrected artifacts be regenerated into a new versioned directory?

## 2. Differential Ground Truth for Unresolved Evidence

- Files: `agenticapi/evaluation/ground_truth.py:317-322`, `agenticapi/evaluation/deskops_domain.py:308-313`.
- Proposal: map missing/inconclusive clean evidence to `None` instead of `False`, and treat inconclusive clean signals as unresolved.
- Why blocked: the three-state helper is documented, but the differential unresolved-evidence rule is not. This would be a new methodological interpretation.
- Approval questions:
  - Should missing clean records be `None` or `False`?
  - Should a step-less or inconclusive clean record be `None`?
  - How should `oracle_gap`, `spurious_detection`, and agreement be reported when GT is unresolved?
  - Should historical GT fields remain untouched and be documented as superseded?

## Historical Data

No historical dataset, annotation, run artifact, report, or manifest was modified or regenerated in Day11.1. Future regenerations must use a new versioned directory and must not overwrite Day4–Day10 artifacts.
