# Budget Implementation

Status: APPROVED POLICY IMPLEMENTED

## Applied changes

- `agenticapi/agents/generator.py`
  - Added `GENERATION_ACCOUNTING_KEY` and `_empty_generation_accounting()`.
  - `_dedupe()` records duplicate generated cases by the existing `(operation_id, technique)` identity.
  - `_cap_base_cases()` applies `max_cases_total` to deduplicated base cases only.
  - `GeneratorAgent.run()` generates deterministic base candidates, caps the base set, then appends execution-feedback cases outside the cap.
  - `_parse_cases()` records raw LLM attempts, budgeted raw attempts, and invalid raw entries before dropping them.
  - `_deterministic()` records raw deterministic attempts and unusable deterministic candidates.
  - LLM fallback still uses deterministic candidates to fill uncovered slots; the final dedupe/cap happens in `finish()`.
- `agenticapi/agents/orchestrator.py`
  - Snapshots initial generation accounting before feedback adaptation.
  - Treats the second generator invocation as the feedback adaptation pass; every case ID not already executed is added as a feedback adaptation and marked with `metadata["adaptation"] = "execution_feedback"`.
  - Writes `generation_accounting.json` per run.
  - Adds explicit base, feedback, total, final-executable, repair-replacement, raw-attempt, invalid, and duplicate metrics under `metrics["case_budget"]`.
- `agenticapi/evaluation/runner.py`
  - Aggregates the new `case_budget` and unresolved-ground-truth fields.
  - Adds the new fields to `results.csv`.

## Preserved semantics

- Invalid generated cases are recorded and consume LLM budget slots because raw LLM entries are sliced to `max_cases_total` before parsing.
- Repair replacements do not consume another base slot; repair metrics are separate.
- Duplicate identity remains `(operation_id, technique)`, matching the pre-existing generator behavior.
- `C0_legacy` and `C0_full_oracle` continue to use the shared configured budget; no new exception was introduced.
- Feedback is separately counted and is not clipped by the base cap. This supersedes `artifacts/day11-2-corrected-evaluation/budget_policy_and_coverage_audit.md:5`.

## Verification

- `tests/test_day11_3_methodology.py` covers base capping before feedback, invalid LLM entries, duplicate accounting, repair accounting invariance, aggregate fields, and tri-state GT.
- Full suite: 136 passed.
