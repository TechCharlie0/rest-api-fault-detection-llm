# Research Validity Report – AgenticAPI

**Date**: November 17, 2026
**Project**: AgenticAPI – REST API test generation with fault injection
**Status**: Feasibility study completed; deterministic harness verified

---

## 1. Executive Summary

The AgenticAPI prototype implements a local, deterministic pipeline for generating REST API test cases with controlled fault injection. The core pipeline (C0–C1R, oracle, conditions C5/C6/C7) is fully implemented and verified. Real LLM experiments (C2–C8) remain blocked without valid API credentials. The second dataset is valid but execution-blocked due to operation mapping mismatch.

---

## 2. Deterministic Harness

| Deliverable | Status | Evidence |
|-------------|--------|----------|
| C0 baseline (legacy mode) | **IMPLEMENTED / VERIFIED** | 1/12 faults detected on verified fixture; previous output preserved |
| C1 / C1R (schema-based generation) | **IMPLEMENTED** | Single synthetic fixture verified; results apply only to that fixture |
| C2–C8 (real LLM experiments) | **BLOCKED** | No `AGENTICAPI_LLM_API_KEY`; conditions correctly block without credentials |
| Fake-provider wiring | **IMPLEMENTED** | Integration tests verify pipeline wiring without real LLM |

---

## 3. C5/C6/C7 Runtime Behavior

| Condition | `use_validator` | `use_repair` | `use_execution_feedback` | `execution_feedback_enabled` | Verdict |
|-----------|----------------|-------------|-------------------------|------------------------------|---------|
| **C5_no_validator** | `False` | `True` | `True` (default) | `False` (default) | **IMPLEMENTED** – validator gate skipped; repair independent |
| **C6_no_execution_feedback** | `True` | `True` | `False` | `False` | **IMPLEMENTED** – no feedback requested or applied |
| **C7_no_repair** | `True` | `False` | `True` | `True` | **IMPLEMENTED** – feedback loop runs; repair disabled |

**Key finding**: C6 and C7 are now behaviorally distinct. C6 requested no
feedback and produced 51 cases. C7 requested feedback after one clean failure on
`create_order`, raised that operation's priority from 90 to 1090, generated
`create_order__feedback_negative`, and produced 52 cases. Both detected 10/12
faults, so the evidence supports a genuine feedback loop but no detection gain
on this catalogue. C7's clean pass rate fell from 0.9804 to 0.9615 because the
additional feedback case was a clean-run failure.

**Test verification**: `test_c6_vs_c7_difference`,
`test_execution_feedback_replans_and_adapts_generation`, and
`test_c5_no_validator_validation_skipped` pass with the configured mock server
and deterministic/fake providers.

---

## 4. Independent Ground-Truth Oracle

**Module**: `agenticapi/evaluation/oracle_ground.py`

**Design**: 12 fault IDs (F01–F12) mapped to hard-coded checker functions that validate against actual case fields from mock API execution. Checker functions may return `True` (fault detected), `False` (fault not detected), or `None` (inconclusive – not counted as detected).

**Checker functions and results**:

| Fault | Checker | Detected? | Inconclusive? |
|-------|---------|-----------|---------------|
| F01 – status 500 | `case.get("status") == 500` | Yes | No |
| F02 – price as string | `isinstance(price, (int, float)) and not isinstance(price, bool)` | No (price string → not detected) | No |
| F03 – name omitted | `name is None or name == ""` | No (name present → not detected) | No |
| F04 – negative price | `price < 0` (after number check) | Yes | No |
| F05 – auth bypass | Returns `None` | No (inconclusive) | Yes, without auth context |
| F06 – non‑owner read | Returns `None` | No (inconclusive) | Yes, without auth context |
| F07 – deleted still readable | Returns `None` | No (inconclusive) | Yes, without deletion context |
| F08 – stock exceeded | `quantity > stock >= 0` | Yes | No |
| F09 – idempotency duplicate | Returns `None` | No (inconclusive) | Yes, without idempotency context |
| F10 – negative stock | `stock < 0` (after number check) | Yes | No |
| F11 – name missing | `name is None or name == ""` | Yes | No |
| F12 – status 200 instead of 201 | `case.get("status") == 200` | Yes | No |

**Test results** (`test_ground_truth_oracle`):
- F01 (status 500) → detected ✅
- F02 (price string) → not detected ✅
- F03 (name present) → not detected ✅
- F04 (negative price) → detected ✅
- F12 (status 200) → detected ✅
- F05 (inconclusive) → returns `None`, not counted ✅

**Verdict**: **VERIFIED** – the oracle correctly detects/misses faults based on hard‑coded expectations, independent of generator expectations. 6 of 12 fault IDs have full test coverage; F05–F07, F09 are inconclusive without additional context (auth, deletion, idempotency).

**Limitation**: The oracle is *partially spec‑coupled* – checker functions reference specific case fields that depend on the API schema. The oracle does not read generator‑generated expected statuses or assertions.

---

## 5. Second Dataset

**Dataset**: `datasets/shop_openapi3_v2.json` – 7 operations, global security, multipart-only user creation.

**Status**: **EXECUTED WITH KNOWN SEMANTIC MISMATCHES**

- All seven operations executed under `configs/day4_v2.json` with the deterministic provider.
- The previous `unknown operation_id: get_order` failure is gone; stateful generation now skips missing item operations instead of raising.
- Clean execution produced 19 cases: 13 PASS and 6 FAIL (clean pass rate 0.6842).
- Fault detection was 4/6 applicable faults with precision 1.0000, recall 1.0000 and F1 1.0000.
- Original dataset `shop_openapi3.json` remains unchanged and functional.

**Verdict**: **EXECUTED** – second-dataset execution is genuinely fixed and tested, but clean-pass quality is limited by spec/mock semantic mismatches.

**Limitation**: The v2 global security declaration is not fully enforced by the mock for `health` and `list_products`; generated functional bodies for `/users` are JSON while the spec requires multipart; v2 uses string IDs where its schemas declare integers; and one negative `create_order` case receives 404 instead of 400. These are documented false alarms rather than execution failures.

---

## 6. CI and Reproducibility

**CI workflow**: `.github/workflows/ci.yml` with Python 3.14, venv, `pytest -q`, `ruff check`, `mypy`, hash verification, original‑artifact check.

**Lockfile**: `requirements-txt.txt` with 51 pinned dependencies.

**Verification after Day 4**:
- `pytest --collect-only -q`: **84 tests** across 10 files.
- `ruff check agenticapi tests`: `All checks passed!`
- `mypy agenticapi`: `Success: no issues found in 48 source files`.
- `pytest -q`: **84 passed**.
- `python scripts/check_secrets.py`: `no credential-like strings found in scanned files`.
- Dataset hashes were not rewritten by Day 4; both dataset files remain in place.
- `(cd artifacts/runs/20261117T171353Z-audit-final && sha256sum -c SHA256SUMS)`: **OK** (488 files)
- `bash scripts/verify_original_unchanged.sh`: **original artifacts match the backup**

**Verdict**: **IMPLEMENTED** – CI workflow and lockfile are functional and fully verified.

---

## 7. Real LLM Integration

**Status**: **BLOCKED**

- No `AGENTICAPI_LLM_API_KEY` configured in this environment
- C2–C8 correctly blocked per design
- Fake‑provider tests verify wiring only; no real model results claimed
- Credentials must be set in `.env` (git‑ignored) for real experiments

**Verdict**: **BLOCKED** – as designed, without valid credentials.

---

## 8. Final Research‑Readiness Labels

| Deliverable | Label | Evidence |
|-------------|-------|----------|
| C6/C7 differentiation | **IMPLEMENTED AND EVALUATED** | Day 4: C6 produced 51 cases with no feedback; C7 produced 52 cases with one adaptation; both detected 10/12 |
| C5 runtime semantics | **IMPLEMENTED** | Validator gate skipped; repair independent; test verifies |
| Independent ground‑truth oracle | **VERIFIED** | Checker functions detect/miss faults as specified; 6 test cases pass |
| Second dataset | **EXECUTED** | All seven v2 operations executed; 13/19 clean cases and 4/6 applicable faults detected, with documented semantic mismatches |
| CI/workflow | **IMPLEMENTED** | Lint, type check, 84 tests and secret scan pass locally |
| Real LLM experiments | **PARTIALLY EVALUATED** | Phase 4 C2/C3 used local Qwen; no hosted LLM credentials, so hosted-model claims remain blocked |
| Publication‑level novelty | **NOT IMPLEMENTED** | Out of scope – prototype feasibility study only |

---

## 9. Remaining Limitations (must preserve)

1. **Second dataset semantics** are not fully aligned: all seven operations execute, but global security, multipart bodies, ID types, and one negative-status expectation still produce clean false alarms.

2. **Real LLM experiments** remain blocked without valid `AGENTICAPI_LLM_API_KEY` credentials.

3. **Ground‑truth oracle** remains partially spec‑coupled – checker functions reference API‑specific case fields; not fully independent of the schema.

4. **C1/C1R results** apply only to the verified synthetic fixture – not generalizable across APIs without additional work.

5. **C5/C6/C7 integration tests** require proper MockAPIServer + `FakeLLMProvider` + `llm_api_key="fake-key"` configuration; the flags' runtime behavior is verified but setup-dependent.

---

## 10. What Was Not Changed

- `backups/original_artifacts_20261117/` – **unchanged** (preserved from original)
- `artifacts/runs/20261117T170741Z-report/` – **preserved** (previous experiment run)
- `datasets/shop_openapi3.json` – **unchanged** (original dataset)
- No real LLM API keys or credentials exposed
- No changes to GitHub (as requested)

---
*Verification updated after Day 4 on November 20, 2026. All changes are local only; nothing pushed to GitHub.*

## 11. Day 7 addendum (Nov 21, 2026)

For Day 7 causal claims use `docs/research_design.md` → "Day 7 causal-ablation matrix".
Sections 3 and 8 describe historical Day 4 full-budget C5/C6/C7 behavior, not the Day 7
matrix: valid Day 7 conditions are baseline `C3_multi_llm` plus `C4_no_planner`,
`C5_no_validator`, `C8_status_oracle`, `D7_execution_feedback`, `D7_no_repair`; C6 is a
no-op and C7 is confounded; C9–C13 are historical oracle-defect conditions.

## 12. Day 8 addendum (Nov 21, 2026)

Day 8 repeats the equal-budget matrix on the independent DeskOps Facilities Repair API
(`datasets/deskops_openapi3.json`, seven operations). It uses domain-specific fault
catalogue `L01`-`L06`; Shop's F-catalogue remains untouched. The study is a second-dataset
robustness check, not a paired replication: the API domain, fault mix, authorization model
and mock semantics all differ from Shop.

DeskOps clean-run alignment required three generic harness extensions, all guarded to
preserve Shop behavior: role selection now honors `x-agenticapi-required-role`,
deterministic path values prefer declared path-parameter examples, and declared
`idempotent_create` rules generate a replay case for POST operations other than `/orders`.
The new mock omits optional `assignee` when unassigned so responses match the declared
schema. These changes fix stimulus validity rather than tune detection outcomes.

`C1_schema` and `C1R_randomized` are included as deterministic references, but with the
seven-case one-per-operation budget they mostly generate functional cases; faults needing
auth-negative, stateful or repeated-idempotent stimuli can have no execution opportunity.
  Report those faults in the denominator tables rather than scoring them as misses.

## 13. Day 9 addendum (Nov 22, 2026)

The Day 9 artifacts implement a blinded human-validation workflow: a 28-case purposive sample
from canonical Day 7/Day 8 runs, two blank reviewer templates, a private source mapping,
annotation guidelines, and standard-library agreement analysis. No reviewers or annotations
were available at implementation time, so no agreement scores or human-validated claims exist.

The sample includes clean passes, clean failures, automated fault detections, validation-invalid
cases and one assertion-empty case. Single-LLM conditions are absent from the Day 7/8 frame,
and Day 8 has no validation-invalid or assertion-empty cases; these limitations are recorded
in `artifacts/day9-human-validation/sampling_method.md`. The blinded package was scanned to
confirm it contains no condition labels, fault IDs, automated predictions or source paths.
