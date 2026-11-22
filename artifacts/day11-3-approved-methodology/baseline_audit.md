# Day11.3 Baseline Audit

## Git Baseline

- Repository: `<repo-root>`
- HEAD: `bd84d12c86149061cb88d1f1447b55cabcf2385d`
- Branch: `main`
- Remote: `origin https://github.com/TechCharlie0/rest-api-fault-detection-llm.git` (fetch and push)
- Full `git status --short -uall` baseline: 10169 entries; 27 modified, 10142 untracked, 0 deleted.
- Baseline manifest: 19532 files, SHA-256 `4d08ff2fe6f820819ac4b5b592034f7f61ed208f3ac3c328d0f42665c5a3ded3`.
- Snapshots: `/tmp/day11-3/head_before.txt`, `branch_before.txt`, `remote_before.txt`, `status_before.txt`, `manifest_before.tsv`, `key_hashes_before.txt`.

No repository file was modified before this report.

## Reports Read and Verified

Read all 26 reports in:

- `artifacts/day11-technical-audit/` (7)
- `artifacts/day11-1-correctness-fixes/` (9)
- `artifacts/day11-2-corrected-evaluation/` (10)

Verified:

- `agenticapi/evaluation/metrics.py:180-185` still contains the Day11.1 FP fix (`and not fault_details[fault_id]["detected"]`).
- `tests/test_false_positive_regression.py` still contains five FP regression tests.
- Day11.2 performed no source changes and no corrected runs.
- Day11.2 budget/GT details were blocked pending the Day11.3 approvals now supplied.

## Budget Lifecycle Audit

- Config path: `agenticapi/evaluation/runner.py:25-31,70-79` → `agenticapi/agents/orchestrator.py:66-83,92-101`.
- Defaults: `agenticapi/models.py:468` per-operation cap 8; `:474` total 80.
- C0_legacy has no budget override (`agenticapi/evaluation/conditions.py:30-38`) and calls the same `GeneratorAgent.run` via `agenticapi/agents/baselines.py:10-30`; no exception is needed.
- Planner order: `agenticapi/agents/planner.py:99-101` feedback priority, `:187` deterministic sort by `(-priority, operation_id)`.
- Live case identity/dedupe: first-wins `(operation_id, technique.value)` at `agenticapi/agents/generator.py:748-757`, applied at `:856` and `:901`.
- LLM raw output is clipped before validation at `generator.py:953`, so invalid raw cases consume a base slot.
- Fallback paths return deterministic output (`generator.py:825-848`), so a cap inside `_deterministic()` covers them.
- Feedback cases are tagged `generated_by="execution_feedback"` at `generator.py:760-783`; first-round feedback is appended at `:857,:902`, second-round feedback at `orchestrator.py:243-310`.
- Repair replaces cases by `case_id` (`agenticapi/agents/repairer.py:100-167`; `orchestrator.py:147-175`) and cannot add a base slot.
- Result serialization: `agenticapi/models.py:485-508`; budget metadata currently in `orchestrator.py:367-372`; CSV fields in `agenticapi/evaluation/runner.py:264-382`.

Implementation conclusion: the two-budget design is compatible with existing identity semantics. The base cap belongs after dedupe and before feedback append inside `GeneratorAgent.run()`/`_deterministic()`; feedback remains separately appended and must not be clipped.

## Ground-Truth Lifecycle Audit

- Three-state helper signature: `agenticapi/evaluation/ground_truth.py:172-178`; DeskOps mirror: `agenticapi/evaluation/deskops_domain.py:224-294`.
- Current differential coercion: `ground_truth.py:317-322`; `deskops_domain.py:308-313`.
- Signature aggregation currently coerces mixed values with `any(...)` throughout `ground_truth.py` and `deskops_domain.py`.
- Metrics consume GT at `agenticapi/evaluation/metrics.py:126-154`; `None` values are dropped before `any(values)`.
- GT output fields: `metrics.py:168-174,256-261`; binary matrix: `:177-191`; zero denominators return `0.0`.
- Serialization already preserves `None` as JSON `null` via `agenticapi/models.py:57-76`.
- Runner aggregation/CSV currently has no GT unresolved/comparable columns (`agenticapi/evaluation/runner.py:102-250,264-382`).

### Oracle-Gap Mismatch Resolution

`docs/evaluation.md:84,159-160` describes oracle gaps with "clean-pass + fail pair" language. `agenticapi/evaluation/metrics.py:149-150` implements `oracle_gap` as differential GT `True` and oracle detection `False`.

The code interpretation is established by existing definitions:

- `ground_truth.py:1-8` defines differential evidence independently of oracle assertions.
- `docs/evaluation.md:83,85-86` already defines GT fields against that independent differential result.
- The documented validation-filtering example at `docs/evaluation.md:160` is only meaningful when filtered cases are present in raw records but absent from oracle results (`fault_runner.py:95-112`; `orchestrator.py:337,353-354`).
- A literal "oracle's own clean-pass + fail pair" reading would make `oracle_gap = detected ∧ ¬detected = ∅`, erasing the documented validation-filtering case.

Approved action: keep `metrics.py:149-150` semantics, update documentation wording, and apply unresolved `None` handling to the differential GT value. No new metric interpretation is introduced.

Implementation conclusion: the approved three-state policy is sufficient. Mixed/conflicting evidence resolves to `None`; unresolved records are excluded from binary GT outputs; comparable and unresolved counts are reported.

## Corrected Runs

No corrected experiment matrix is approved in Day11.3. Code and tests only.

## Stop Decision

No mandatory stop condition remains. Proceed with source changes under Day11.3 approval:

1. Cap base cases after dedupe in both generator return paths; leave feedback appended outside the cap.
2. Add explicit base/feedback/total and invalid/duplicate accounting.
3. Implement three-state evidence resolution in both GT domains and metrics.
4. Update docs for the oracle-gap wording and unresolved GT semantics.
5. Add regression tests and verify without corrected experiment runs.
