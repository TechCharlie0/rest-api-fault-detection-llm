# AgenticAPI Project Guide

This guide is the practical entry point for the AgenticAPI repository. It summarizes what the project does, what has actually been verified, how to run it, where the results live, and which research gaps still need work.

**Status snapshot — 19 Nov 2026:** the deterministic harness and the Phase 4 single-agent/multi-agent pilot are complete. Conditions `C4`–`C8` are implemented or partially implemented but not evaluated in Phase 4. The Day 3 oracle reliability audit is complete; some older documents still say all LLM conditions are blocked, and those statements are stale relative to the Phase 4 results.

## 1. What the project does

AgenticAPI is a local, reproducible testbed for comparing REST API test-generation strategies under controlled fault injection. It normalizes OpenAPI/Swagger specifications, plans tests, generates cases, validates them, executes them against a local mock API, applies an oracle, and computes metrics.

The core comparison is:

- a conventional legacy baseline (`C0_legacy`);
- a deterministic schema-aware pipeline (`C1_schema`) and its randomized-value variant (`C1R_randomized`);
- a local single-agent LLM pipeline (`C2_single_llm`);
- a local multi-agent LLM pipeline (`C3_multi_llm`);
- confound controls (`C0_full_oracle`, `C1_equal_budget`, `C2_equal_budget`, `C3_equal_budget`, `C1_full_budget`) that match either the oracle or the case budget;
- oracle-defect conditions (`C9_oracle_status_only`, `C10_oracle_too_strong`, `C11_oracle_auth_blind`, `C12_oracle_state_blind`, `C13_oracle_false_positive_bias`) that hold the pipeline fixed and vary only the oracle;
- additional ablation conditions (`C4`–`C8`) that are available in code but not yet evaluated.

The current headline result is that schema-based testing detected `10/12` injected faults, a single LLM detected `5/12`, and the multi-agent pipeline detected `4/12`, using a local `qwen2.5:1.5b` model for the LLM conditions.

The Day 3 audit confirmed that oracle defects can move a fixed pipeline from `10/12` down to `6/12`–`8/12`, and one defective oracle variant ranked above the canonical full-budget condition by tie-break. The measured equal-budget control is `5/12`; the `0.4166` canonical-vs-equal-budget gap is therefore a budget/oracle confound that must be reported explicitly.

## 2. Current verified results

| Condition | Cases | Clean pass | Detected | Detection rate | Opportunity-adjusted | Status |
|---|---:|---:|---:|---:|---:|---|
| `C0_legacy` | 15 | 1.000 | 1/12 | 0.083 | 0.200 | Completed |
| `C1_schema` | 51 | 1.000 | 10/12 | 0.833 | 1.000 | Completed |
| `C1R_randomized` | 51 | 1.000 | 10/12 | 0.833 | 1.000 | Completed |
| `C2_single_llm` | 12 | 0.750 | 5/12 | 0.417 | 0.833 | Completed, Phase 4 |
| `C3_multi_llm` | 11 | 0.455 | 4/12 | 0.333 | 0.571 | Completed, Phase 4 |
| `C0_full_oracle` | 15 | 1.000 | 5/12 | 0.417 | 1.000 | Completed, audit control |
| `C1_equal_budget` | 15 | 1.000 | 5/12 | 0.417 | 1.000 | Completed, audit control |
| `C1_full_budget` | 51 | 1.000 | 10/12 | 0.833 | 1.000 | Completed, audit control |
| `C4`–`C8` | — | — | — | — | — | Not evaluated in Phase 4 |

Important interpretation notes:

- The original `C1` vs `C0` comparison is confounded by case count (`51` vs `15`) and oracle strength (full status/schema/state/rules oracle vs `status < 500`).
- The new audit controls match the oracle and the case budget: `C0_full_oracle` and `C1_equal_budget` both detect `5/12`, while `C1_full_budget` detects `10/12`, so the case budget is the larger driver in this controlled comparison.
- The five seeds used in Phase 4 produce identical per-condition outcomes; they are not five independent stochastic replicates.
- The mock API, fault catalogue, and oracle were authored together, so the result is a controlled feasibility finding, not evidence of real-world generality.
- The LLM result uses one small local model and one synthetic specification.

## 3. Quick start

### Setup

```bash
python3 -m venv .venv
. .venv/bin/activate
pip install -e ".[dev]"
```

### Verification commands

These were verified on 19 Nov 2026:

```bash
. .venv/bin/activate
ruff check agenticapi tests
mypy agenticapi
pytest -q
python scripts/check_secrets.py
```

Result: `ruff`, `mypy`, `pytest` (66 tests), and the secret scan all passed.

`make` is not installed in this environment, so use the direct commands above instead of `make check`, `make test`, or `make run`.

### Run experiments

```bash
. .venv/bin/activate
python -m agenticapi run --config configs/default.json --label full
python -m agenticapi run --config configs/smoke.json --label smoke
python -m agenticapi run --config configs/audit_equal_budget.json --label audit
```

The default configuration lists all conditions `C0`–`C8` plus the new audit controls. Without LLM credentials, LLM conditions are blocked or skipped according to the configuration. Phase 4 `C2`/`C3` results were produced separately with local Ollama at `http://localhost:11434` using `qwen2.5:1.5b`. The `audit_equal_budget` config runs the oracle-matched and 15-case budget-matched conditions.

## 4. Repository map

| Path | Purpose |
|---|---|
| `agenticapi/agents/` | Planner, generator, validator, repairer, oracle, orchestrator, and multi-agent wiring |
| `agenticapi/evaluation/` | Fault catalogue, ground-truth checks, metrics, baselines, runner, conditions, charts |
| `agenticapi/execution/` | Test execution against the local mock API and serialization helpers |
| `agenticapi/llm/` | OpenAI-compatible client, prompts, schemas, gateway, provider handling |
| `agenticapi/mock_api/` | Local loopback REST API and state store |
| `agenticapi/spec/` | OpenAPI/Swagger loading, graph building, schema resolution |
| `agenticapi/security.py` | Credential redaction and secret-safety helpers |
| `configs/default.json` | Main experiment configuration |
| `configs/smoke.json` | Smoke-test configuration |
| `configs/audit_equal_budget.json` | Confound-control configuration for oracle- and budget-matched conditions |
| `datasets/shop_openapi3.json` | Primary 15-operation OpenAPI 3 fixture |
| `datasets/petstore_swagger2.json` | Secondary Swagger 2.0 fixture |
| `datasets/shop_openapi3_v2.json` | Additional 8-operation fixture; valid but execution-blocked |
| `tests/` | Unit and integration tests |
| `artifacts/` | Generated run artifacts and summaries |
| `docs/` | Research design, methodology, results, limitations, and audit documents |
| `reports/` | Synthesized research reports outside the code documentation set |

## 5. Research conditions

| Condition | Description | Current status |
|---|---|---|
| `C0_legacy` | Legacy template generation, `status < 500` oracle | Evaluated |
| `C0_full_oracle` | Legacy template generation with the full oracle | Implemented; oracle-matched control |
| `C1_schema` | Deterministic schema-aware planning/generation/validation, full oracle | Evaluated |
| `C1_equal_budget` | `C1` capped at 15 cases with the full oracle | Implemented; budget-matched control |
| `C1_full_budget` | `C1` with an explicit 80-case cap | Implemented; budget control |
| `C1R_randomized` | `C1` with seeded randomized functional values | Evaluated |
| `C2_single_llm` | Single LLM agent pipeline | Evaluated in Phase 4 |
| `C2_equal_budget` | Single-agent LLM generation capped at 15 cases | Implemented; needs LLM provider |
| `C3_multi_llm` | Multi-agent LLM pipeline | Evaluated in Phase 4 |
| `C3_equal_budget` | Multi-agent LLM pipeline capped at 15 cases | Implemented; needs LLM provider |
| `C4_no_planner` | Planner ablation | Implemented, not evaluated |
| `C5_no_validator` | Validator gate ablation | Implemented, not evaluated |
| `C6_no_execution_feedback` | Execution-feedback ablation | Day 4: evaluated, feedback disabled |
| `C7_no_repair` | Repair ablation | Day 4: evaluated, feedback enabled, repair disabled |
| `C8_status_oracle` | Status-only oracle with LLM pipeline | Implemented, not evaluated |
| `C9_oracle_status_only` | Full-budget deterministic pipeline with status-only oracle defect | Evaluated in Day 3 audit |
| `C10_oracle_too_strong` | Full-budget deterministic pipeline with exact-status oracle defect | Evaluated in Day 3 audit |
| `C11_oracle_auth_blind` | Full-budget deterministic pipeline with auth-blind oracle defect | Evaluated in Day 3 audit |
| `C12_oracle_state_blind` | Full-budget deterministic pipeline with state-blind oracle defect | Evaluated in Day 3 audit |
| `C13_oracle_false_positive_bias` | Full-budget deterministic pipeline with false-positive-biased oracle | Evaluated in Day 3 audit |

Day 4 update: `C6` and `C7` are behaviorally distinct. The new
`execution_feedback_enabled` capability defaults to `False` and is enabled only
for `C7`. In the seed-1 ablation, C6 produced 51 cases with no feedback
adaptation; C7 detected one clean failure, reprioritized `create_order`, added
`create_order__feedback_negative`, and produced 52 cases. Both detected 10/12
faults, so the Day 4 evidence shows a real feedback loop but no detection gain
on this catalogue. The Day 3 variants changed only the oracle layer; they did
not alter the injected fault catalogue or `C6`/`C7` flags.

Day 4 artifacts live in `artifacts/day4/`. The controlled run used the
deterministic local provider and `configs/day4_ablation.json`; the second-dataset
run used `configs/day4_v2.json` and executed all seven v2 operations. Exact
metrics and per-operation status codes are in `artifacts/day4/day4-analysis.json`.

## 6. Known gaps and research weaknesses

These are the main issues to fix before presenting the work as publication-ready:

1. **One synthetic API.** Results come from a single 15-operation fixture. Add several real-world OpenAPI specifications from different domains.
2. **Author-made faults.** The 12 faults were authored with the mock API. Add faults from real bug reports, mutation testing, or an external benchmark.
3. **Confounded baseline.** `C1` uses more cases and a stronger oracle than `C0`. Matched-budget and same-oracle conditions are now implemented in `configs/audit_equal_budget.json`, but they still need a full evaluated result table.
4. **No independent replicates.** Seeds are deterministic and produce identical outcomes. Add true stochastic runs with different temperatures, models, and prompts, then report confidence intervals.
5. **One small LLM.** Phase 4 used local `qwen2.5:1.5b`. Add at least one stronger open model and one hosted model if credentials are available.
6. **Spec-coupled oracle.** The ground-truth checker references API-specific case fields. F05, F06, F07, and F09 are inconclusive without auth/deletion/idempotency context.
7. **Second dataset has semantic mismatches.** `datasets/shop_openapi3_v2.json` now executes all seven operations, but the mock/spec disagree on global security, multipart bodies, ID types, and one negative-status expectation.
8. **Most ablations remain unevaluated.** Day 4 evaluated `C6` and `C7`; `C4`, `C5`, and `C8` still need real runs before claims about planner, validator, repair, or oracle contributions.
9. **Documentation drift.** Phase 4 `C2`/`C3` and Day 4 `C6`/`C7` results are now documented; remaining stale sections need to be reconciled before submission.
10. **No human evaluation.** Oracle decisions are machine-only. Add manual validation of a sample of detections and false positives.

## 7. Highest-value next steps

If continuing the research, do these in order:

1. Reconcile the v2 spec/mock semantics so all generated cases pass clean execution.
2. Re-run the Day 4 ablation with multiple seeds and a stronger LLM to test whether feedback can improve detection, not merely change generation.
3. Unconfound `C0` vs `C1` with equal case budgets and equal oracle strength across more datasets.
4. Evaluate `C4`, `C5`, and `C8` and report confidence intervals.
5. Re-run `C2` and `C3` with true stochastic settings and at least one stronger LLM.
6. Add a human-validated sample of oracle decisions.
7. Write the results as a bounded feasibility study: do not claim generality, LLM superiority, or publication-level novelty beyond the evidence.

## 8. Documentation index

- [Research design](./research_design.md)
- [Architecture](./architecture.md)
- [Methodology](./methodology.md)
- [Experimental setup](./experimental_setup.md)
- [Evaluation](./evaluation.md)
- [Results](./results.md)
- [Limitations](./limitations.md)
- [Reproducibility](./reproducibility.md)
- [Related work](./related_work.md)
- [Repository audit](./repository_audit.md)
- [Technical report](./technical_report.md)
- [Research validity report](./research_validity_report.md)

## 9. Recommended citation framing

Describe the project as:

> A local, controlled feasibility study comparing deterministic schema-aware REST API testing with single-agent and multi-agent LLM pipelines on one synthetic OpenAPI specification with twelve injected faults.

Avoid claiming:

- that the pipeline works on real APIs in general;
- that multi-agent or LLM systems are better or worse in general;
- that the faults are representative of real-world API faults;
- that the five seeds are independent statistical replicates;
- that any condition is fully funded, accepted, or published.
