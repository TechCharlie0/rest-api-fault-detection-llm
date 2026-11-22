# Research design

## Research question

Can schema-aware planning, diverse test techniques, execution feedback, and agent
decomposition improve detection of injected REST API faults compared with a
legacy-style one-template-per-operation baseline?

This is a feasibility study. It does **not** claim a new research contribution,
generalization across APIs, or publication readiness.

## Hypotheses

- **H1**: A schema-aware deterministic pipeline (`C1`) detects more injected faults
  than a legacy template baseline (`C0`). The present comparison confounds generation
  with case count and oracle strength, so it is an operational check, not a clean
  test of H1.
- **H2**: Adding seeded randomized request values (`C1R`) does not reduce clean-pass
  reliability and may expose additional boundary/value faults.
- **H3**: Independent planning, validation, and repair roles improve case validity
  and recovery when an LLM is the generator (`C2`, `C3`).
- **H4**: Removing planning, validation, execution feedback, repair, or schema
  oracle checks degrades detection or reliability (`C4`–`C8`).

H3 and H4 are **not yet testable** because no LLM credentials were available. C6 and
C7 currently have the same configuration, so C6 is not a distinct execution-feedback
ablation.

## Experimental conditions

| ID | Planner | Generator | Validator | Repair | Oracle | Purpose |
|---|---|---|---|---|---|---|
| `C0_legacy` | none | legacy template | no | no | `status < 500` | baseline |
| `C1_schema` | deterministic | deterministic | yes | no | status/schema/state/rules | main deterministic condition |
| `C1R_randomized` | deterministic | deterministic + seeded functional values | yes | no | same as C1 | value randomization control |
| `C2_single_llm` | default plan | LLM | yes (deterministic) | no | same as C1 | single LLM generation call |
| `C3_multi_llm` | LLM | LLM | yes (deterministic) | LLM optional | same as C1 | mixed LLM/deterministic multi-agent |
| `C4_no_planner` | default plan | LLM | yes (deterministic) | LLM optional | same as C1 | planner ablation |
| `C5_no_validator` | LLM | LLM | no gate; repair may re-filter | LLM optional | same as C1 | validation-gate ablation |
| `C6_no_execution_feedback` | LLM | LLM | yes (deterministic) | no | same as C1 | currently identical to C7 |
| `C7_no_repair` | LLM | LLM | yes (deterministic) | no | same as C1 | repair ablation |
| `C8_status_oracle` | LLM | LLM | yes (deterministic) | LLM optional | status only | oracle ablation |

## Fault catalogue

The local mock API supports twelve independently selectable faults:

| ID | Fault | Primary expected signal |
|---|---|---|
| F01 | `GET /products/p1` returns HTTP 500 | status |
| F02 | `GET /products/p1` returns `price` as a string | schema |
| F03 | `GET /products/p1` omits required `name` | schema |
| F04 | `POST /products` accepts a negative price | boundary |
| F05 | `GET /orders` allows a missing token | auth |
| F06 | `GET /orders/o1` allows a non-owner | authz |
| F07 | Deleted product remains readable | state |
| F08 | `POST /orders` accepts quantity above stock | business rule |
| F09 | Duplicate `Idempotency-Key` creates another order | idempotency |
| F10 | `GET /products/p1` returns `stock=-1` | schema/boundary |
| F11 | `POST /products` accepts a missing name | schema/validation |
| F12 | `POST /products` returns 200 instead of 201 | status |

Faults are injected through the mock API's admin endpoint and are never enabled
against a public service.

## Metrics

- **Clean pass rate**: fraction of generated cases that pass on the unmodified mock
  API. Higher is better.
- **Fault detection rate**: fraction of the twelve injected faults for which at
  least one case fails. Higher is better.
- **Missed faults**: fault IDs with no failing case.
- **Case validity**: fraction of generated cases accepted by the validator.
- **LLM calls / tokens / estimated cost**: recorded per condition when a real
  provider is used.
- **Duration**: wall-clock run time per condition/seed.

### Generation accounting (Day 11.3)

The generation budget is split into base and feedback cases:

- `base_generated_cases` is the number of deduplicated initial cases retained after
  the configured `max_cases_total` cap. Invalid generated cases are counted in the
  raw accounting and LLM raw entries consume budget slots before parsing.
- `feedback_generated_cases` counts execution-feedback adaptations separately.
  Feedback is appended after the base cap and is not clipped by the base budget.
- `total_generated_cases` is the sum of base and feedback cases. This is not an
  equal-total-execution-budget comparison across conditions.
- `final_executable_cases` records the cases actually executed after validation,
  code-policy filtering, and repair. Repair replacements do not consume another
  base slot.

### Three-state ground truth (Day 11.3)

Differential ground truth is `True`, `False`, or `None`. `None` covers missing,
incomplete, inconclusive, or mixed evidence and is never coerced to `False`.
Unresolved pairs are excluded from comparable denominators and are reported
separately; a zero comparable denominator is reported as `None`, not as a zero
rate.

The primary comparison is `C1` vs `C0`. It is confounded: C0 uses 15 cases and a
`status < 500` oracle, while C1 uses 51 cases and a full status/schema/rule oracle.
`C1R` changes functional bodies/query values only. LLM conditions are reported only
when real credentials exist.

## Procedure

1. Load and normalize the local OpenAPI 3 document.
2. Build the operation graph.
3. Run each condition for seeds 1, 2, and 3.
4. Execute all valid cases against a clean seeded mock API.
5. Reset state and inject each fault independently.
6. Record failures per fault and compute detection.
7. Write per-run JSON and aggregate CSV/SVG summaries.

## Analysis plan

Descriptive statistics are reported: mean clean pass rate and mean fault detection
rate across seeds. With three deterministic seeds and one API, no inferential
statistical test is appropriate. A future study needs multiple specs, repeated
stochastic runs, and confidence intervals.

## Threats to validity

- Single synthetic 15-operation spec and one mock implementation.
- Fault catalogue is authored alongside the mock and may favor schema-aware cases.
- The oracle uses the same specification as the generator, so it is spec-derived,
  not a fully independent human oracle.
- C0 vs C1 confounds case count, technique coverage, and oracle strength.
- `C1R` randomizes only functional bodies/query values; most technique cases are
  unchanged.
- C2 uses the default plan, not the deterministic Planner.
- C5 removes the validator gate, but LLM repair can still reject invalid cases.
- C6 and C7 currently compile to the same condition.
- Deterministic conditions are stable across seeds by construction.
- LLM conditions are blocked, so no claim about agentic LLM benefit is supported.
- Generated cases are judged by machine, not by external developers.

## Addendum — Day 7 causal-ablation matrix (Nov 21, 2026)

Supersedes the earlier "C6 == C7" notes for Day 7 claims only (`configs/day7_ablation.json`,
`artifacts/day7-ablation/ablation-validity-matrix.json`):
- `C3_multi_llm` is the unchanged baseline: 7-case equal budget, canonical oracle, seeds 1-10.
- The five valid single-variable ablations: `C4_no_planner` (planner off), `C5_no_validator`
  (validator gate off), `C8_status_oracle` (status-only scoring), `D7_execution_feedback`
  (feedback enabled), `D7_no_repair` (repair off).
- `C6_no_execution_feedback` is a runtime no-op: baseline already has `execution_feedback_enabled=False`;
  exclude from causal claims. `C7_no_repair` changes repair AND enables feedback (confounded);
  exclude; use `D7_no_repair` for the repair ablation.
- `C9_oracle_status_only`–`C13_oracle_false_positive_bias` are historical full-budget
  oracle-defect conditions (different spec/budget, no LLM agents), not part of the Day 7 matrix.
- C5 orchestrator fix: with `use_validator=False`, repair-rejected invalid cases are retained
  (previously re-filtered, making C5 identical to baseline).

## Addendum — Day 8 independent second dataset (Nov 21, 2026)

`configs/day8_second_dataset.json` repeats the Day 7 equal-budget matrix on a genuinely
independent OpenAPI 3 fixture: `datasets/deskops_openapi3.json` (DeskOps Facilities Repair
API, seven operations, bearer auth, loopback mock). The Shop v1/v2 pair was not treated as
an independent replication because it shares domain, operation names and mock state.

- Conditions: `C1_schema`, `C1R_randomized`, `C3_multi_llm`, `C4_no_planner`,
  `C5_no_validator`, `D7_no_repair`, `D7_execution_feedback`, `C8_status_oracle`.
- Budget and seeds are identical to Day 7: seven total cases, one per operation, seeds 1-10.
- `C3_multi_llm` remains the unchanged baseline; C6_no_execution_feedback and C7_no_repair
  remain excluded for the same validity reasons as Day 7.
- The six DeskOps faults `L01`-`L06` cover status, schema, authentication, authorization,
  state and idempotency. They live in a separate domain catalogue so the Shop 12-fault
  catalogue and its tests remain unchanged.
- Cross-dataset comparison is descriptive: different schemas, fault catalogues and mock
  semantics mean absolute rates are not directly causal estimates of dataset independence.

## Addendum — Day 9 human-validation protocol (Nov 22, 2026)

Day 9 adds a blinded review protocol, not human results. The sampling frame is the canonical
Day 7 and Day 8 runs; the fixed 28-case slot table is in
`artifacts/day9-human-validation/sampling_log.json` and `sampling_method.md`.

- Reviewers see `api_fixture` labels (`API-A`/`API-B`) and neutral `Run A`/`Run B` evidence only; condition names, fault IDs, automated predictions and source paths stay in `sample_mapping_private.csv`.
- Two independent, blank templates use stable `HV-####` IDs; `reviewer_id` is a separate field and is not pre-filled.
- Agreement analysis is implemented for raw agreement and Cohen's kappa with missing/unclear pairs excluded from denominators; no confidence intervals are reported for the small purposive sample.
- Human data collection is PENDING. Until genuine independent annotations are returned, Day 9 must be described as implementation of infrastructure, not completed human validation.
