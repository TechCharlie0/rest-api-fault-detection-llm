# Day11.1 Phase 1 Baseline and Read-Only Audit

## Git Baseline

- Repository: `<repo-root>`
- HEAD before changes: `bd84d12c86149061cb88d1f1447b55cabcf2385d`
- Branch: `main`
- Remote: `origin https://github.com/TechCharlie0/rest-api-fault-detection-llm.git` (fetch and push)
- Full status before changes: 10149 entries; 27 modified, 10122 untracked, 0 deleted.
- Baseline manifest: 19511 files; SHA-256 `3b3d725f93f52fa8abd371d56beae8f36383329d5e5daf59c481e747408cd2e5`.
- Day11's 7 audit documents and Day10's 8 new files were present and preserved before this phase.

Day11 reports were read in full before any source inspection or edit:

- `artifacts/day11-technical-audit/DAY11_FINAL_REPORT.md`
- `artifacts/day11-technical-audit/day10_budget_audit.md`
- `artifacts/day11-technical-audit/day10_statistics_independent_check.md`
- `artifacts/day11-technical-audit/code_review_findings.md`
- `artifacts/day11-technical-audit/research_validity_audit.md`
- `artifacts/day11-technical-audit/reproducibility_audit.md`
- `artifacts/day11-technical-audit/fixes_applied.md`

## Decision Summary

| Area | Current Finding | Category |
| --- | --- | --- |
| Global budget enforcement | Reconfirmed: deterministic, fallback and feedback paths can exceed `max_cases_total`; enforcing a global cap changes case selection, operation coverage, condition behavior, and historical comparability. | APPROVAL REQUIRED |
| False-positive calculation | Reconfirmed: `metrics.py:180-184` counts any fault with clean failures as FP, while `docs/evaluation.md:23,47-48` requires the fault not to be in the detected set. | SAFE FIX (implementation of documented definition) |
| Differential ground truth | Reconfirmed: missing/inconclusive clean evidence becomes `False` at `ground_truth.py:317-322` and `deskops_domain.py:308-313`. Three-state support exists in helpers, but the differential unresolved-evidence interpretation is underdefined. | APPROVAL REQUIRED |

## Budget Contract Evidence

- Config path: `agenticapi/evaluation/runner.py:25-31` → `agenticapi/agents/orchestrator.py:80-101` → `agenticapi/models.py:468,474`.
- Planner order is deterministic (`agenticapi/agents/planner.py:187`) and feedback operations get priority `+1000` (`planner.py:99-100`).
- Deterministic generation applies only per-operation caps (`agenticapi/agents/generator.py:875-900`); fallback returns all deterministic cases (`generator.py:825-848`).
- LLM schema and parse slice constrain only raw LLM output (`generator.py:786-798,948-953`); invalid raw cases consume slots before validation.
- Dedupe keeps first `(operation_id, technique)` (`generator.py:748-757`); feedback is appended after dedupe (`generator.py:857,902`).
- Orchestration feedback can append more cases and increments `cases_generated` (`agenticapi/agents/orchestrator.py:243-310`).
- Repair replaces invalid cases and does not increase the count (`agenticapi/agents/repairer.py:40-92`, `agenticapi/agents/orchestrator.py:147-175`).
- Day10 explicitly retained coverage above 1 rather than clipping (`scripts/day10_statistical_analysis.py:1179-1182`).
- C0_legacy yields one functional case per operation (`agenticapi/evaluation/baselines.py:10-30`) and fits the default 80 or the 7-case Shop-v2 configurations; it does not inherently require a larger budget, but changing it would still be a condition-policy decision.

Because clipping would drop operation coverage, can remove the feedback case under study, and would redefine reported `cases_generated`/`generation_coverage`, no budget fix will be applied in Day11.1.

## False-Positive Contract Evidence

- `docs/evaluation.md:23`: FP is a flagged-but-undetected fault with `clean_fail_case_ids` and not in the detected set.
- `docs/evaluation.md:47-48`: same two-condition rule in the matrix section.
- `docs/evaluation.md:26,28,29`: precision, F1 and accuracy derive from that FP.
- `agenticapi/evaluation/metrics.py:180-184` omits the `not detected` condition, allowing a fault to be both TP and FP.
- Callers/consumers: `agenticapi/agents/orchestrator.py:347-357`, `agenticapi/evaluation/runner.py:172-195,286-289,344-353`, `scripts/day10_statistical_analysis.py:210-242,378-400,434-437`.
- No existing test asserts FP, precision, F1, or accuracy; `tests/test_research_eval.py:70-71` asserts only TP/FN.

The documentation is unambiguous, so the minimal code correction implements existing documented behavior rather than inventing a new metric definition. Historical outputs will not be regenerated.

Measured historical impact without regeneration: 7 of 518 `condition_result.json` files have overlap and would change FP/TN/precision/F1/accuracy. These are 5 phase4-final C3 seed files, 1 phase4 pilot C3 seed, and 1 oracle-day3 C13 seed. TP, FN, recall, detection rates, case pairs and GT fields are unaffected.

## Differential Ground-Truth Evidence

- Three-state helpers are explicit at `agenticapi/evaluation/ground_truth.py:172-178` and `oracle_ground.py:136-140,171-184`.
- Differential functions return `None` for some missing signals (`ground_truth.py:313-314`) but `False` for missing clean records (`ground_truth.py:317-320`) and treat inconclusive clean signals as true (`ground_truth.py:322`).
- DeskOps mirrors this behavior (`agenticapi/evaluation/deskops_domain.py:297-313`).
- Metrics pass missing clean records to GT (`metrics.py:126-154`) but skip `None` values at `:143`, so a change to `None` would alter `ground_truth_observed`, `oracle_gap` and `spurious_detection`, not TP/FP/FN/precision/recall.
- Downstream `None` hazards include `ground_truth.py:320`, `deskops_domain.py:311,329`, `metrics.py:128,146-154`, and `oracle_ground.py:198-204`.
- Documentation describes clean-pass + fail-under-fault GT (`docs/evaluation.md:63-86`, `README.md:831-840`) but does not define how unresolved differential evidence should be represented.

Because no approved interpretation exists for unresolved differential ground truth, no ground-truth behavior will be changed in Day11.1.

## Scope for Code Changes

Only the FP implementation correction and focused regression tests are authorized by this Phase 1 audit as safe. Budget and ground-truth changes are documented for explicit approval in `approval_required_changes.md`.
