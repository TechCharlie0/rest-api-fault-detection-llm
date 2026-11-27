# Evaluating Feedback-Driven Multi-Agent LLMs for REST API Fault Detection

## Current status (verified through Day 20)

- Implementation and historical-preservation audits: **PASS**.
- Evidence integrity and deterministic reproducibility: **PASS WITH LIMITATIONS**
  (12/12 deterministic reruns matched after excluding timing fields).
- Corrected full Shop LLM matrix: **BLOCKED** after Ollama read timeouts; partial
  evidence was preserved. Corrected DeskOps LLM coverage is also incomplete.
- Independent human validation: **BLOCKED**; no genuine reviewer labels or
  adjudications exist.
- Statistical inference: **NOT PERFORMED**.
- Research release: **NOT_READY_FOR_RELEASE**; internal audit continuation:
  **READY_FOR_INTERNAL_AUDIT_CONTINUATION**.

The repository is therefore an auditable research implementation and evidence
package, not a publication-ready study.

## Overview

This repository contains a research implementation evaluating feedback-driven
multi-agent Large Language Model (LLM) systems for REST API fault detection. The
work compares conventional testing, schema-based testing, single-agent LLM
testing, and multi-agent LLM variants under local synthetic mock APIs.

The original Phase 1–4 experiments used one Shop OpenAPI 3.0 fixture with 12
injected faults. Later stages added equal-budget seed runs, local-LLM
comparisons, a single-variable ablation matrix, a synthetic DeskOps API, and a
Day12–Day20 corrected-evaluation and audit trail. These stages are reported
separately; they are not pooled as one experiment.

Shop v2 and DeskOps are synthetic fixtures authored for this repository. They
are not independent real-world replications, and repeated seeds are not
independent datasets or independent statistical samples.

LLM conditions use a local Qwen2.5 1.5B model through Ollama when enabled, and
all experiments execute against local loopback mock APIs.

---

## Research Motivation

REST APIs are ubiquitous in modern software systems, and API faults can cause
significant operational failures. Conventional REST API testing relies on
hand-written test cases and simple status-code oracles, which may miss complex
fault types such as schema violations, state inconsistencies, and business-rule
breaches.

Schema-based testing and LLM-assisted testing have been proposed as ways to
increase fault detection coverage. However, the relative effectiveness of
single-agent versus multi-agent LLM pipelines, and the value of feedback-driven
repair loops, remain empirical questions. This research provides a controlled
comparison under identical specification, mock API, and fault catalogue
conditions, using a single local LLM deployment.

The study is motivated by the need for reproducible, quantified evidence on
whether multi-agent collaboration genuinely improves API fault detection, or
whether the added complexity introduces new failure modes (e.g., increased false
positives without corresponding recall gains).

---

## Research Questions

| RQ | Question |
|---|---|
| **RQ1** | Does schema-aware deterministic pipeline (`C1`) detect more injected faults than a legacy template baseline (`C0_legacy`)? |
| **RQ2** | Does adding seeded randomized request values (`C1R_randomized`) affect clean-pass reliability or expose additional boundary/value faults without degrading detection rates? |
| **RQ3** | Does decomposing the testing pipeline into independent planning, generation, validation, and repair roles (`C2_single_llm`, `C3_multi_llm`) improve fault detection or case validity compared with a single monolithic LLM call? |
| **RQ4** | What is the impact of removing individual pipeline components (planner, validator, repair, schema oracle) on fault detection rates, precision, recall, and F1-score? |
| **RQ5** | Under what conditions does increasing the number of agents and adding feedback loops improve or degrade REST API fault detection performance? |

---

## Research Contributions

The following contributions are implemented capabilities or preserved descriptive
results. They do not establish statistical significance, causal effects, general
superiority, or publication readiness.

| Category | Contribution |
|---|---|
| **Implementation** | Python prototype for conventional, schema-based, single-agent LLM, and multi-agent LLM testing with deterministic orchestration, OpenAPI processing, synthetic fault injection, and metrics computation. |
| **Experimental infrastructure** | Controlled condition/seed runner, provenance artifacts, clean-pass and fault-detection metrics, and preservation checks across later audit stages. |
| **Historical finding: C1** | In the preserved Phase 1–4 Shop run, deterministic schema-based testing detected 10/12 faults (0.8333; opportunity-adjusted 1.0) with 51 generated cases per run. |
| **Historical finding: C0** | In the same preserved run, conventional legacy testing detected 1/12 faults (0.0833) with 15 generated cases and a `status < 500` oracle. |
| **Historical confound** | The original C1-vs-C0 comparison is confounded by case count (51 vs 15) and oracle strength; it does not isolate schema-aware generation. |
| **Historical confound controls** | In the preserved oracle/budget controls, `C0_full_oracle` and `C1_equal_budget` each detected 5/12 faults, while `C1_full_budget` detected 10/12. |
| **Historical Phase 4 LLM run** | C2 and C3 were executed with local Ollama on five seeds each; C4–C8 were not part of that historical run. Later Day7 and Day8 stages executed additional conditions. |
| **Later equal-budget evidence** | Day5–Day8 added deterministic and local-LLM runs with explicit case ceilings, single-variable ablation conditions, and a second synthetic API. Results remain descriptive. |
| **Audit evidence** | Day12–Day20 documented corrected evaluation design, deterministic reproducibility, blocked LLM coverage, unresolved tri-state ground truth, absent human validation, and focused ground-truth completeness fixes. |
| **Methodology** | Repeated seeds are repeated runs of the same synthetic specification, not independent datasets. No inferential statistical tests are reported. |

---

## Research Approach

### Testing approaches compared

| Condition | Planner | Generator | Validator | Repair | Oracle | Status |
|---|---|---|---|---|---|---|
| **C0_legacy** | none | legacy template | no | no | `status < 500` | Implemented & executed |
| **C0_full_oracle** | none | legacy template | no | no | status/schema/state/rules | Implemented; oracle-matched control |
| **C1_schema** | deterministic | deterministic | yes | no | status/schema/state/rules | Implemented & executed |
| **C1_equal_budget** | deterministic | deterministic, 15-case cap | yes | no | status/schema/state/rules | Implemented; budget-matched control |
| **C1_full_budget** | deterministic | deterministic, explicit 80-case cap | yes | no | status/schema/state/rules | Implemented; budget control |
| **C1R_randomized** | deterministic | deterministic + seeded functional values | yes | no | same as C1 | Implemented & executed |
| **C2_single_llm** | default plan | LLM | yes (deterministic) | no | same as C1 | Historical Phase 4; later Day6 equal-budget run completed |
| **C2_equal_budget** | default plan | LLM, 15-case cap | yes (deterministic) | no | status/schema/state/rules | Implemented equal-budget control |
| **C3_multi_llm** | LLM | LLM | yes (deterministic) | LLM optional | same as C1 | Historical Phase 4; later Day6–Day8 runs completed |
| **C3_equal_budget** | LLM | LLM, 15-case cap | yes (deterministic) | LLM optional | status/schema/state/rules | Implemented equal-budget control |
| **C4_no_planner** | default plan | LLM | yes (deterministic) | LLM optional | same as C1 | Day7 and Day8 completed; corrected Day13 matrix partly blocked |
| **C5_no_validator** | LLM | LLM | no gate; repair may re-filter | LLM optional | same as C1 | Day7 and Day8 completed; not in Phase 4 |
| **C6_no_execution_feedback** | LLM | LLM | yes (deterministic) | no | same as C1 | Day4 deterministic evaluation; excluded from Day7 causal ablation as a no-op |
| **C7_no_repair** | LLM | LLM | yes (deterministic) | no | same as C1 | Day4 deterministic evaluation; Day7 uses `D7_no_repair` for the single-variable ablation |
| **C8_status_oracle** | LLM | LLM | yes (deterministic) | LLM optional | status only | Day7 and Day8 completed; separate retries are supplementary |

### Agent roles (when LLM conditions are enabled)

- **SpecAnalyst**: deterministic risk scoring and optional LLM notes from OpenAPI spec analysis.
- **Planner**: technique selection from schema, auth, graph, and declared rules.
- **Generator**: deterministic test builders plus optional LLM-generated test cases.
- **Validator**: rejects undocumented paths, malformed steps, unknown rules, and
  unresolved capture variables.
- **Repairer**: deterministic basic repair or optional LLM repair of failed tests.
- **Oracle**: status, response-schema, stateful, and business-rule checks against
  injected fault conditions.
- **Orchestrator**: condition/seed execution, artifact generation, and metrics computation.

### When LLM conditions are enabled

LLM conditions can use a local Ollama-compatible provider or an OpenAI-compatible
endpoint. The LLM layer validates structured JSON, repairs malformed output,
records token usage, and records cost only when prices are configured. A null
cost field means no cost measurement was available; it does not mean a measured
cost of zero.

### Determinism and seed behavior

Deterministic conditions are stable across repeated runs. Local-LLM conditions
may vary across seeds, but those seeds are repeated runs of the same synthetic
specification, not independent datasets or independent statistical samples. No
inferential statistical tests are reported.

---

## System Architecture

![AgenticAPI system architecture](docs/diagrams/system_architecture.png)

<details>
<summary>Mermaid source for the system architecture</summary>

```mermaid
flowchart TD
    %% Data sources
    OpenAPI_Spec["Synthetic OpenAPI Specs (Shop v1/v2, DeskOps)"]
    Fault_Catalogue["Synthetic Fault Catalogues (Shop 12 / DeskOps 6)"]
    Mock_API["Local Synthetic Mock APIs (loopback)"]

    %% Processing pipeline
    Spec_Parser["Specification Parser & Graph Builder"]
    Risk_Scorer["Deterministic Risk Scoring (SpecAnalyst)"]
    Technique_Selector["Technique Selection (Planner)"]
    Test_Generator["Test Case Generator (deterministic / LLM)"]
    Test_Validator["Test Validator (deterministic / LLM)"]
    Repair_Agent["Repair Agent (deterministic / LLM)"]
    Execution_Engine["Execution Engine (local mock API)"]
    Oracle["Oracle (status / schema / state / business-rule)"]
    Metrics_Computer["Metrics Computer (precision, recall, F1, accuracy)"]

    %% Information flow
    OpenAPI_Spec --> Spec_Parser
    Fault_Catalogue --> Mock_API
    Mock_API --> Execution_Engine
    Spec_Parser --> Risk_Scorer
    Risk_Scorer --> Technique_Selector
    Technique_Selector --> Test_Generator
    Test_Generator --> Test_Validator
    Test_Validator --> Repair_Agent
    Repair_Agent --> Execution_Engine
    Execution_Engine --> Oracle
    Oracle --> Metrics_Computer

    style OpenAPI_Spec fill:#f9f9f9,stroke:#333,stroke-width:2px
    style Mock_API fill:#f9f9f9,stroke:#333,stroke-width:2px
    style Spec_Parser fill:#e8f4fc,stroke:#2c5aa0,stroke-width:2px
    style Risk_Scorer fill:#e8f4fc,stroke:#2c5aa0,stroke-width:2px
    style Technique_Selector fill:#e8f4fc,stroke:#2c5aa0,stroke-width:2px
    style Test_Generator fill:#f5f0fc,stroke:#7b2cbf,stroke-width:2px
    style Test_Validator fill:#f5f0fc,stroke:#7b2cbf,stroke-width:2px
    style Repair_Agent fill:#f5f0fc,stroke:#7b2cbf,stroke-width:2px
    style Execution_Engine fill:#e8f4fc,stroke:#2c5aa0,stroke-width:2px
    style Oracle fill:#ffe0b2,stroke:#ffa000,stroke-width:2px
    style Metrics_Computer fill:#e8f4fc,stroke:#2c5aa0,stroke-width:2px
```

</details>

### Architecture overview

1. **OpenAPI Specifications**: The original study used `petstore.json` (Swagger
   2.0) and `shop_openapi3.json` (OpenAPI 3.0). Later stages added
   `shop_openapi3_v2.json` and the synthetic `deskops_openapi3.json` fixture. These
   are repository-authored test fixtures, not real-world replications.

2. **Specification Parser & Graph Builder**: Parses the OpenAPI spec, builds an
   operation graph, and enables risk scoring and technique selection.

3. **Deterministic Risk Scoring (SpecAnalyst)**: Assigns risk scores to operations
   based on OpenAPI features (schema presence, auth requirements, stateful paths,
   business rules). This is fully deterministic and does not depend on LLM output.

4. **Technique Selection (Planner)**: Selects the testing technique per operation.
   In deterministic conditions, the planner uses hard-coded rules. In LLM
   conditions, the planner may delegate to the LLM.

5. **Test Case Generator**: Produces functional test cases per operation. In
   deterministic modes, test bodies are generated by template-based construction.
   In LLM modes, the generator calls the LLM with prompts derived from the spec.

6. **Test Validator**: Rejects test cases that are malformed, undocumented, or
   contain unresolved capture variables. In deterministic modes, validation is
   rule-based. In LLM modes, the validator may call the LLM for structured output
   validation.

7. **Repair Agent**: Attempts to fix failed test cases through deterministic
   transformations (e.g., adjusting request values) or, optionally, through LLM
   repair calls.

8. **Execution Engine**: Runs generated test cases against a local loopback mock
   API. The executor rejects non-loopback hosts for safety. Mock API state is
   reset between conditions.

9. **Oracle**: Evaluates test outcomes against injected faults. Supports multiple
   check types: status code, response schema validation, statefulness (e.g.,
   deleted product remains readable), and business-rule checks.

10. **Metrics Computer**: Computes precision, recall, F1-score, accuracy, fault
    detection rate, clean pass rate, and related metrics from oracle results.
    Also computes the fault-level matrix (TP/FP/FN/TN) and opportunity-adjusted
    metrics.

---

## Agent Workflow

### Deterministic condition workflow (C0_legacy, C1_schema, C1R_randomized)

![Deterministic condition workflow](docs/diagrams/deterministic_workflow.png)

<details>
<summary>Mermaid source for the deterministic workflow</summary>

```mermaid
flowchart TD
    A["Load OpenAPI spec"] --> B["Build operation graph"]
    B --> C["Run SpecAnalyst risk scoring"]
    C --> D["Run Planner technique selection"]
    D --> E["Generate test cases: deterministic template"]
    E --> F[Validate test cases]
    F --> G[Execute against mock API]
    G --> H[Oracle evaluation]
    H --> I[Compute metrics]

    style A fill:#f0f0f0
    style B fill:#f0f0f0
    style C fill:#f0f0f0
    style D fill:#f0f0f0
    style E fill:#d4e6f1
    style F fill:#d4e6f1
    style G fill:#d4e6f1
    style H fill:#d4e6f1
    style I fill:#d4e6f1
```

</details>

### Multi-agent LLM condition workflow (C2–C8, when an LLM provider is enabled)

![Multi-agent LLM condition workflow](docs/diagrams/llm_workflow.png)

<details>
<summary>Mermaid source for the multi-agent LLM workflow</summary>

```mermaid
flowchart TD
    A["Load OpenAPI spec"] --> B["Build operation graph"]
    B --> C["LLM: Planner selects technique"]
    C --> D["LLM: Generator produces test cases"]
    D --> E["LLM: Validator evaluates test cases"]
    E --> F{"Valid?"}
    F -- no --> G["LLM: Repair agent repairs test cases"]
    G --> D
    F -- yes --> H["Execute against mock API"]
    H --> I["Oracle evaluation"]
    I --> J["Metrics computation"]

    style A fill:#f0f0f0
    style B fill:#f0f0f0
    style C fill:#e8f4fc
    style D fill:#e8f4fc
    style E fill:#e8f4fc
    style F fill:#d4e6f1
    style G fill:#d4e6f1
    style H fill:#d4e6f1
    style I fill:#d4e6f1
    style J fill:#d4e6f1
```

</details>

### Feedback loop

In the multi-agent workflow, when the validator rejects test cases, the repair
agent modifies them and the generator re-produces them. This cycle can repeat
until either the tests are validated or a maximum iteration count is reached.
Each iteration is tracked by the orchestrator for artifact and metric reporting.

---

## Experimental Setup

### Dataset

| Property | Value |
|---|---|
| **Original primary dataset** | `shop_openapi3.json` (OpenAPI 3.0, synthetic) |
| **Original SHA-256** | `4a1d500a6203521748be0972bd78505bcd4483fb252c475f0c583e386941f74b` |
| **Original secondary dataset** | `petstore.json` (Swagger 2.0, synthetic) |
| **Original Shop operations** | 15 (product, order, user, health, inventory domains) |
| **Original fault catalogue** | 12 independently injectable Shop faults |
| **Later Shop v2 dataset** | `shop_openapi3_v2.json` (synthetic, 7 operations) |
| **Later second dataset** | `deskops_openapi3.json` (synthetic DeskOps Facilities Repair API, 7 operations) |
| **Second-dataset fault catalogue** | 6 independently injectable DeskOps faults |

All datasets, mock APIs, fault catalogues, and oracle expectations are authored
within this repository. They are not independent real-world benchmarks.

### Model and provider

| Property | Value |
|---|---|
| **LLM model** | `qwen2.5:1.5b` via Ollama |
| **Ollama endpoint** | `http://localhost:11434` |
| **LLM provider seed** | Outer run seed, passed to the Ollama-compatible provider |
| **Mock API** | Local loopback server, port 8765 |

### Experimental conditions

| Condition | Seeds | Status across stages |
|---|---|---|
| **C0_legacy** | 1–3 original; 1–5 Phase 4 | Executed in preserved historical runs |
| **C1_schema** | 1–3 original; 1–5 Phase 4; 1–10 later | Executed across historical, equal-budget, ablation, and second-dataset stages |
| **C1R_randomized** | 1–3 original; 1–10 later | Executed in preserved historical and later runs |
| **C2_single_llm** | 1–5 Phase 4; 1–10 Day6 | Executed with local Ollama; default no-provider configuration still marks it blocked |
| **C3_multi_llm** | 1–5 Phase 4; 1–10 Day6–Day8 | Executed with local Ollama; corrected Day13 matrix was only partly completed |
| **C4_no_planner** | 1–10 Day7–Day8 | Executed in later ablation and second-dataset stages |
| **C5_no_validator** | 1–10 Day7–Day8 | Executed in later ablation and second-dataset stages |
| **C6_no_execution_feedback** | seed 1 Day4 | Historical deterministic ablation; excluded from Day7 causal matrix as a no-op |
| **C7_no_repair** | seed 1 Day4 | Historical deterministic ablation; Day7 uses `D7_no_repair` |
| **C8_status_oracle** | 1–10 Day7–Day8 | Executed later; completed C8 retries are separate from the primary Day8 matrix |
| **D7_execution_feedback / D7_no_repair** | 1–10 Day7–Day8 | Single-variable ablation conditions added after Phase 4 |

### Seeds and determinism

- The default configuration uses three seeds (1, 2, 3) per condition; the smoke
  configuration uses seed 1.
- Historical Phase 4 used five seeds (1–5). Deterministic conditions were stable
  across those seeds.
- Day5–Day8 used seeds 1–10. For LLM conditions these are repeated stochastic runs
  of one synthetic specification, not independent datasets.
- No inferential statistical tests are reported. Small denominators, repeated
  seeds, unresolved ground truth, and synthetic fixtures do not support
  significance claims.

### Configuration

Experiment configuration is defined in `configs/default.json` and `configs/smoke.json`.
The default configuration runs all three executable conditions (C0_legacy, C1_schema,
C1R_randomized) with seeds 1–3. LLM conditions are marked `BLOCKED` when no
API key is configured.

---

## Historical Phase 1–4 results (preserved)

This section preserves the original experiment results. It does not replace or
supersede the later Day5–Day20 evidence summarized below. All figures here are
descriptive.

### Executive summary

- **C1_schema** (schema-based deterministic) detected 10 of 12 injected faults
  (detection rate 0.8333), with 51 generated cases and a 1.00 clean pass rate.
  Among the 10 faults for which the suite had an opportunity, detection was
  10/10 (opportunity-adjusted rate 1.00); F04 and F11 had no opportunity.
- **C0_legacy** (conventional) detected 1/12 faults (0.0833 rate), with 15 generated
  cases and a 1.00 clean pass rate.
- The C1-vs-C0 comparison is confounded: C1 uses 51 cases and a full
  status/schema/state/rules oracle, while C0 uses 15 cases and a `status < 500`
  oracle. The experiment does not isolate schema-aware generation from case count
  or oracle strength.
- In the default no-provider configuration, C2–C8 are marked `BLOCKED`. C2 and C3
  were executed separately in the historical five-seed Phase 4 run; dashes below
  mean “not included in that Phase 4 run,” not “never executed in the project.”
- The historical Phase 4 observation of more false positives without
  proportional recall gains was preliminary and does not support a causal or
  general claim.

### Historical Phase 4 detailed results table

| Condition | Seeds | Cases per run | Clean pass rate | Faults detected | Detection rate | Precision | Recall | F1-score | Opportunity-adjusted detection |
|---|---|---|---|---|---|---|---|---|---|
| **C0_legacy** | 1–5 | 15 | 1.00 | 1 / 12 | 0.0833 | 1.000 | 0.200 | 0.333 | 0.2000 |
| **C1_schema** | 1–5 | 51 | 1.00 | 10 / 12 | 0.8333 | 1.000 | 1.000 | 1.000 | 1.0000 |
| **C1R_randomized** | 1–3 | 51 | 1.00 | 10 / 12 | 0.8333 | 1.000 | 1.000 | 1.000 | 1.0000 |
| **C2_single_llm** | 1–5 | 12 | 0.7500 | 5 / 12 | 0.4167 | 0.8333 | 0.8333 | 0.8333 | 0.8333 |
| **C3_multi_llm** | 1–5 | 11 | 0.4545 | 4 / 12 | 0.3333 | 0.4000 | 0.5714 | 0.4706 | 0.5714 |
| **C4_no_planner** | — | — | — | — | — | — | — | — | — |
| **C5_no_validator** | — | — | — | — | — | — | — | — | — |
| **C6_no_execution_feedback** | — | — | — | — | — | — | — | — | — |
| **C7_no_repair** | — | — | — | — | — | — | — | — | — |
| **C8_status_oracle** | — | — | — | — | — | — | — | — | — |

The five-seed rows are from the preserved Phase 4 execution (`C0_legacy`,
`C1_schema`, `C2_single_llm`, `C3_multi_llm`). The C1R row is from the default
three-seed configuration; Phase 4 did not include C1R. An earlier preserved run
under a prior implementation revision reported 12/12 for C1_schema; the
implementation at that time reproduced 10/12, and that value is reported here.
Later stages use different budgets, fixtures, oracle revisions, or provider
settings and must be compared only with their stated conditions.

### Per-condition details

#### C0_legacy

- One functional template per operation; `status < 500` oracle.
- Detected fault F01 (HTTP 500 on `GET /products/p1`).
- Missed fault F12 (HTTP 200 instead of 201 on `POST /products`) because the
  faithful legacy oracle accepts any status below 500, so a 200 instead of 201 is
  not classified as a failure.
- 15 generated cases across 15 operations; all cases pass on the clean mock API.

#### C1_schema

- Deterministic schema-aware planning, generation, validation, with spec oracle.
- Detected 10 of the 12 injected faults, spanning schema, auth, authz, state,
  business-rule, boundary, and idempotency categories.
- F04 and F11 had no opportunity: F04 is a boundary fault that requires specific
  test case construction, and F11 is a schema/validation fault requiring a missing
  name input. Their non-detection does not indicate a generation weakness.
- 51 generated cases across 15 operations; all cases pass on the clean mock API.

#### C1R_randomized

- `C1` with seeded randomized functional bodies/query values; technique-specific
  cases unchanged.
- Fault detection is identical to C1_schema (10/12, F1 = 1.0) in the verified
  default-configuration runs. Phase 4 did not include C1R_randomized.
- 51 generated cases per run; 1.00 clean pass rate.

#### C2–C8 (Phase 4 only)

- Conditions C2_single_llm and C3_multi_llm were executed in the historical Phase 4
  run using local Ollama `qwen2.5:1.5b` with deterministic validation and oracle.
  C4–C8 were not included in that run.
- Later Day7 and Day8 stages executed additional C4/C5/C8 and D7 conditions under
  a separate seven-case ceiling. Those results are reported in the later-stages
  section and are not merged into this historical table.
- Without an enabled provider, these conditions remain blocked and no results are
  claimed.

### Historical observations

1. **Schema-aware generation detected more faults in this fixture**: C1_schema
   detected 10/12 faults (F04 and F11 had no opportunity), while C0_legacy
   detected 1. This is a descriptive finding under the original configuration.

2. **Case count and oracle strength confounded**: C1 uses 51 cases and a much
   stronger oracle than C0 (15 cases, `status < 500`). The experiment cannot
   isolate the effect of schema-aware generation from the effect of a stronger oracle
   or larger case count.

3. **Randomized functional values do not degrade reliability**: C1R_randomized
   achieves the same detection as C1, suggesting that technique-specific cases
   dominate the detection behavior.

4. **C2_single_llm and C3_multi_llm in Phase 4**: Executed with local Ollama
    qwen2.5:1.5b, C2 detected 5/12 faults on average (F1=0.8333) and C3 detected
    4/12 faults on average (F1=0.4706). C4–C8 were not evaluated in that historical
    run; later stages must be consulted for their evidence. These values are
    descriptive and do not establish an agent-count effect.

---

## Historical key observations (Phase 1–4)

- **C1_schema reached F1=1.0** with a full status/schema/state/rules oracle and 51
  test cases in the original Shop fixture.
- **C0_legacy reached F1=0.333** with a weaker `status < 500` oracle and 15 cases.
  The comparison is confounded by both oracle strength and case count.
- **C1R_randomized matched C1_schema** in the preserved default-configuration runs
  (10/12, F1=1.0), but this does not isolate the effect of randomized values.
- **Phase 4 C2/C3 results were mixed** (C2 F1=0.8333, C3 F1=0.4706) and are not
  evidence of an agent-count or feedback-loop causal effect.
- **Seeds are not independent datasets**. Deterministic conditions were stable,
  while later LLM seeds are repeated stochastic runs of the same synthetic spec.
- **The oracle is repository-authored and spec-coupled**, not an independent
  human-authored ground truth.

---

## Oracle Reliability Audit (Day 3)

`configs/oracle_audit.json` runs the same deterministic full-budget pipeline under
a canonical oracle and five injected oracle defects. The oracle layer exposes
`oracle_variant` on every evaluation; `canonical` is the default, so all older
conditions and callers keep their previous behavior. The injected variants are
deterministic, do not change the fault catalogue, and are documented in
`agenticapi/evaluation/oracle_ground.py`.

| Variant | Exact behavior |
|---|---|
| `canonical` | Unmodified status, schema, state and business-rule checks. |
| `status_only` | Status checks only; schema and business rules are skipped; canonical status equivalences remain. |
| `too_strong` | Requires exact expected status, removes canonical 400/422 and 401/403 equivalences, and forces schema/rule checks. |
| `auth_blind` | Skips status, schema and rule checks for `AUTH`/`AUTHZ`, while execution errors are still reported. |
| `state_blind` | Skips status checks for `STATEFUL`/`IDEMPOTENCY` and skips business-rule checks globally; execution errors are still reported. |
| `false_positive_bias` | Runs canonical checks, then forces `FAIL` with `failure_kind=oracle_bias` for negative/boundary/auth cases and expected 400/401/403/404/422 statuses. |

Audit run (seed 1):

```bash
python -m agenticapi run --config configs/oracle_audit.json --seeds 1 --label oracle-day3
python scripts/oracle_audit_report.py /tmp/oracle_audit_summary.json --output-dir artifacts/oracle-audit
```

| Condition | Oracle | Cases | Detected | Detection rate | Clean pass rate |
|---|---|---:|---:|---:|---:|
| `C1_full_budget` | canonical | 51 | 10/12 | 0.8333 | 1.00 |
| `C1_equal_budget` | canonical | 15 | 5/12 | 0.4167 | 1.00 |
| `C9_oracle_status_only` | status_only | 51 | 6/12 | 0.5000 | 1.00 |
| `C10_oracle_too_strong` | too_strong | 51 | 10/12 | 0.8333 | 1.00 |
| `C11_oracle_auth_blind` | auth_blind | 51 | 8/12 | 0.6667 | 1.00 |
| `C12_oracle_state_blind` | state_blind | 51 | 8/12 | 0.6667 | 1.00 |
| `C13_oracle_false_positive_bias` | false_positive_bias | 51 | 6/12 | 0.5000 | 0.3725 |

The canonical full-budget result reproduces 10/12. The equal-budget control was
measured at 5/12 and is not hardcoded. The oracle reliability audit changed the
rank order in one case: `too_strong` tied the canonical full-budget score and
ranked above it by condition id; all other injected variants ranked below it.
The reported canonical gain over the equal-budget control is 0.4166 in raw
detection rate, so budget and oracle strength must be reported together.

Generated artifacts: `artifacts/oracle-audit/ranking_comparison.csv`,
`artifacts/oracle-audit/score_inflation.csv` and
`artifacts/oracle-audit/ranking_reversals.json`.

## Execution Feedback and Second Dataset (Day 4)

`configs/day4_ablation.json` runs a controlled seed-1 ablation with the
deterministic local provider. `execution_feedback_enabled` is `False` by default
and only `C7_no_repair` enables it; `C6_no_execution_feedback` retains the
existing `use_execution_feedback=False` flag. When clean execution fails, C7
reprioritizes the failed operation, regenerates one feedback case, validates it,
and executes it. No repair loop is used in C7.

| Condition | Cases | Detected | Detection rate | Precision | Recall | F1 | Clean pass rate | Feedback requested/applied |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `C0_legacy` | 15 | 1/12 | 0.0833 | 1.0000 | 0.2000 | 0.3333 | 1.0000 | 1 / 0 |
| `C1_schema` | 51 | 10/12 | 0.8333 | 1.0000 | 1.0000 | 1.0000 | 0.9804 | 1 / 0 |
| `C1R_randomized` | 51 | 10/12 | 0.8333 | 1.0000 | 1.0000 | 1.0000 | 0.9804 | 1 / 0 |
| `C1_full_budget` | 51 | 10/12 | 0.8333 | 1.0000 | 1.0000 | 1.0000 | 0.9804 | 1 / 0 |
| `C1_equal_budget` | 15 | 5/12 | 0.4167 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 1 / 0 |
| `C6_no_execution_feedback` | 51 | 10/12 | 0.8333 | 1.0000 | 1.0000 | 1.0000 | 0.9804 | 0 / 0 |
| `C7_no_repair` | 52 | 10/12 | 0.8333 | 1.0000 | 1.0000 | 1.0000 | 0.9615 | 1 / 1 |

The C6/C7 difference is behavioral: C6 requested no feedback and produced 51
cases; C7 requested feedback for one clean failure on `create_order`, raised
that operation's priority from 90 to 1090, added
`create_order__feedback_negative`, and produced 52 cases. Fault detection stayed
at 10/12 for both conditions. The extra feedback case failed the clean run, so
C7's clean pass rate decreased by one case. This result does not support a
detection gain from execution feedback on this catalogue.

`configs/day4_v2.json` runs `C1_schema` on `datasets/shop_openapi3_v2.json`
without changing the original dataset. All seven operations executed and
produced 19 clean cases; no run failed with the previous
`unknown operation_id: get_order` error.

| Operation | Cases | Observed status codes | Oracle PASS/FAIL |
|---|---:|---|---:|
| `health` | 2 | 200, 200 | 1 / 1 |
| `list_users` | 2 | 200, 401 | 2 / 0 |
| `create_user` | 3 | 400, 400, 401 | 2 / 1 |
| `list_products` | 2 | 200, 200 | 0 / 2 |
| `create_product` | 4 | 201, 400, 400, 401 | 4 / 0 |
| `list_orders` | 2 | 200, 401 | 1 / 1 |
| `create_order` | 4 | 201, 404, 400, 401 | 3 / 1 |

The v2 run detected 4/6 applicable faults with precision 1.0000, recall 1.0000
and F1 1.0000. Clean pass rate was 13/19 (0.6842). The remaining clean failures
are spec/mock semantic mismatches: global security expects 401 on `health` and
`list_products` while the mock allows them, generated JSON bodies do not satisfy
the multipart-only `/users` request body, v2 responses use string IDs where the
schema declares integers, and one negative `create_order` case receives 404
instead of 400. These are documented limitations, not execution failures.

Generated Day 4 artifacts: `artifacts/day4/day4-summary.json`,
`artifacts/day4/day4-analysis.json`, and
`artifacts/day4/runs/20261120T123821Z-day4-ablation` and
`artifacts/day4/runs/20261120T123837Z-day4-v2`.

---

## Later research stages (Day5–Day20)

These stages are separate from the original Phase 1–4 experiments. They use
explicit budgets, later implementation revisions, additional synthetic fixtures,
or audit-specific protocols. Values below are descriptive; no significance,
causal effect, or general superiority is claimed. Repeated seeds are repeated
runs of the same synthetic specification, not independent datasets.

### Day5 — equal-budget seed study

Primary run: `artifacts/day5-seed-study/runs/20261120T181124Z-day5-seed-study`

- Shop OpenAPI v2; seeds 1–10; deterministic provider; zero LLM calls.
- 80-case configured base budget.
- C1_schema and C1R_randomized each completed 10/10 runs.
- Both conditions: detection `0.6667`; opportunity-adjusted detection `1.0`.

### Day6 — equal-budget LLM comparison

Primary runs:

- `artifacts/day6-equal-budget/runs/20261121T051743Z-day6-equal-budget`
- `artifacts/day6-equal-budget/runs/20261121T060506Z-day6-equal-budget`

Local Ollama `qwen2.5:1.5b`; seeds 1–10; shared seven-case ceiling.

| Condition | Completed | Detection | Opportunity-adjusted | Mean LLM calls |
|---|---:|---:|---:|---:|
| C3_multi_llm | 10/10 | 0.0 | 0.0 | 4 |
| C2_single_llm | 10/10 | 0.0167 | 0.1 | 1 |

The cost field was unavailable/null. It must not be interpreted as a measured
monetary cost of zero.

### Day7 — single-variable ablation study

Primary run: `artifacts/day7-ablation/runs/20261121T065022Z-day7-ablation`

- Shop OpenAPI v2; local Ollama `qwen2.5:1.5b`; shared seven-case ceiling.
- Six conditions × 10 seeds = 60/60 completed runs.

| Condition | Detection | Opportunity-adjusted |
|---|---:|---:|
| C3_multi_llm | 0.0 | 0.0 |
| C4_no_planner | 0.15 | 0.9 |
| C5_no_validator | 0.0 | 0.0 |
| C8_status_oracle | 0.0 | 0.0 |
| D7_execution_feedback | 0.0 | 0.0 |
| D7_no_repair | 0.0 | 0.0 |

C6_no_execution_feedback was a no-op and C7_no_repair was two-variable
confounded, so neither is used in the single-variable ablation matrix. The table
reports descriptive outcomes, not causal effects.

### Day8 — second synthetic dataset

Primary result: `artifacts/day8-second-dataset/runs/20261121T125027Z-day8-second-dataset/summary.json`

- DeskOps synthetic Facilities Repair API; eight conditions × 10 seeds = 80/80
  completed; shared seven-case ceiling.
- Shop and DeskOps are different synthetic domains, not independent real-world
  replications.

| Condition | Detection | Opportunity-adjusted | F1 | Mean LLM calls |
|---|---:|---:|---:|---:|
| C1_schema | 0.3333 | 0.6667 | 0.8 | 0 |
| C1R_randomized | 0.3333 | 0.6667 | 0.8 | 0 |
| C3_multi_llm | 0.3333 | 0.6667 | 0.8 | 3 |
| C4_no_planner | 0.3333 | 0.6667 | 0.8 | 2 |
| C5_no_validator | 0.3333 | 0.6667 | 0.8 | 3 |
| D7_no_repair | 0.3333 | 0.6667 | 0.8 | 3 |
| D7_execution_feedback | 0.3333 | 0.6667 | 0.8 | 5 |
| C8_status_oracle | 0.1667 | 0.3333 | 0.5 | 3 |

Separate C8 retries are preserved as supplementary evidence and are not merged
into the primary 80-run experiment.

### Day12–Day20 corrected evaluation and audits

| Stage | Verified conclusion |
|---|---|
| Day12 | Corrected evaluation design: 3 configs, 54 matrix rows; invalid and confounded historical comparisons explicitly excluded; no experiments were run. |
| Day13 | Deterministic Shop and DeskOps runs each completed 6/6. The full corrected Shop LLM run was aborted after Ollama read timeouts; partial evidence was preserved. |
| Day14 | Integrity validation passed for completed rows; 12/12 deterministic reruns were semantically reproducible after excluding timing fields. |
| Day15 | Analysis used 12 completed deterministic primary rows plus 6 partial-run deterministic supplementary rows; results were descriptive only. |
| Day16 | Ablation inventory: 24 completed, 6 blocked, 48 missing; deterministic generation coverage was complete only. No causal effects were reported. |
| Day17 | No genuine independent human labels or adjudications existed; a blinded review package was prepared but left blank. |
| Day18 | Shop and DeskOps ground-truth completeness fixes were implemented. Focused tests: 6 passed; full suite: 142 passed. Earlier experiment outputs were not rerun. |
| Day19 | Evidence matrix, claim ledger, limitations, paper outline, results draft, reproducibility statement, and data-availability statement were completed. |
| Day20 | Final audit recorded 142 tests passed, Ruff passed, Mypy passed across 56 files, secret scan passed, and historical preservation checks passed. |

Day20 final classifications:

- Implementation and preservation: `PASS`.
- Evidence integrity and deterministic reproducibility: `PASS WITH LIMITATIONS`.
- LLM ablation evidence: `BLOCKED`.
- Human validation: `BLOCKED`.
- Statistical inference: `NOT_PERFORMED`.
- Research release: `NOT_READY_FOR_RELEASE`.
- Internal audit continuation: `READY_FOR_INTERNAL_AUDIT_CONTINUATION`.

The complete audit is in `artifacts/day20-final-audit/FINAL_PROJECT_AUDIT.md`,
with release status in `artifacts/day20-final-audit/RELEASE_READINESS.md`.

---

## Repository Structure

```text
rest-api-fault-detection-llm/
│
├── README.md
├── .gitignore
├── .env.example
├── Makefile
├── pyproject.toml
├── requirements-txt.txt
│
├── agenticapi/              new implementation (primary)
│   ├── agents/              analyst, planner, generator, validator, repairer, oracle
│   ├── evaluation/          faults, fault runner, metrics, conditions, runner, charts
│   ├── llm/                 provider abstraction, prompts, JSON schemas, gateway
│   ├── mock_api/            loopback mock shop API
│   ├── spec/                resolver, loader, graph, schema sampling
│   └── execution/           local HTTP executor and JSON round-trip
│
├── agents/                  legacy agent implementation (preserved unchanged)
├── services/                legacy service implementations (preserved unchanged)
├── configs/                 smoke, default, equal-budget, ablation, and audit configs
├── datasets/                synthetic OpenAPI 3 and Swagger 2 fixtures
├── generated_tests/         generated test files per condition/seed
├── artifacts/
│   ├── runs/                original per-run evidence (git-ignored)
│   ├── README.md            artifact inventory and preservation notes
│   ├── day5-seed-study/     equal-budget seed study
│   ├── day6-equal-budget/   equal-budget LLM comparison
│   ├── day7-ablation/       single-variable ablation study
│   ├── day8-second-dataset/ synthetic second-dataset study
│   └── day12-corrected-evaluation-design/ … day20-final-audit/
│                            corrected evaluation and audit trail
│
├── docs/
│   ├── index.md             documentation landing page
│   ├── research_design.md   hypotheses, conditions, metrics
│   ├── architecture.md      components and data flow
│   ├── methodology.md       research methodology and experimental conditions
│   ├── experimental_setup.md software, model, datasets, configuration
│   ├── evaluation.md        metrics, ground truth, fault classification
│   ├── results.md           actual experimental results and interpretation
│   ├── limitations.md       threats to validity
│   ├── reproducibility.md   complete reproduction instructions
│   ├── related_work.md      verified related research
│   └── repository_audit.md  original architecture and audit findings
│
├── scripts/                 automation and utility scripts
├── tests/                   142-test suite (Day20 verification)
└── .github/
    └── workflows/           CI/CD workflows
```

---

## Installation

### Supported Python version

Python >= 3.12

### Virtual environment setup

```bash
python3 -m venv .venv
. .venv/bin/activate
```

### Install dependencies

```bash
pip install -r requirements-txt.txt
# Or, for development mode:
pip install -e ".[dev]"
```

### Ollama installation (required for LLM conditions)

1. Install Ollama from https://ollama.ai
2. Start the Ollama server: `ollama serve`
3. Pull the model: `ollama pull qwen2.5:1.5b`
4. Verify: `ollama run qwen2.5:1.5b "hello"`

### Project verification

```bash
ruff check agenticapi tests
mypy agenticapi
pytest -q
```

### Running the mock API (required for execution)

```bash
python -m agenticapi mock --port 8765
```

This starts a local loopback mock API on port 8765. The executor refuses
non-loopback hosts for safety.

### Running experiments

```bash
python -m agenticapi check
python -m agenticapi run --config configs/smoke.json
```

The `check` command validates the environment and configuration. The `run`
command executes the configured conditions and seeds. LLM conditions are
automatically marked `BLOCKED` when no API key is present.

---

## Quick Start

```bash
python3 -m venv .venv
. .venv/bin/activate
pip install -r requirements-txt.txt
ollama serve
ollama pull qwen2.5:1.5b
python -m agenticapi check
python -m agenticapi run --config configs/smoke.json
pytest -q
```

This will run the three executable conditions (C0_legacy, C1_schema, C1R_randomized)
with seed **1** (smoke configuration) and generate the corresponding artifacts.

For the full experiment with seeds 1–3, use the default configuration:
```bash
python -m agenticapi run --config configs/default.json
```

---

## Running Experiments

### Checking environment

```bash
python -m agenticapi check
```

Validates Python version, dependencies, Ollama + model, and configuration.
LLM conditions are reported as BLOCKED when no API key is configured.

```bash
# Output example
$ python -m agenticapi check
Python 3.12.x OK
Dependencies OK
Ollama: http://localhost:11434
Model: qwen2.5:1.5b Available
LLM API key: not configured (LLM conditions BLOCKED)
Configuration: smoke
```

### Running the smoke configuration

```bash
python -m agenticapi run --config configs/smoke.json
```

Runs all executable conditions with seed **1** (smoke configuration).
LLM conditions are automatically marked `BLOCKED` when no API key is present.

For the **full experiment with seeds 1–3**, use the default configuration:

```bash
python -m agenticapi run --config configs/default.json
```

Generates per-run JSON artifacts in `artifacts/runs/`. Conditions blocked by
missing LLM key are skipped with a `BLOCKED` label.

### Individual condition execution

Conditions can be run individually by modifying `configs/smoke.json` or by
using the orchestrator directly:

```bash
python -m agenticapi run-condition C1_schema --seed 1
```

### Artifact locations

Per-run artifacts are written to `artifacts/runs/<timestamp>/`
Each seed directory contains:
- `condition_result.json` – metrics, fault-level matrix, ground truth
- `generated_tests/` – pytest test files generated for each operation
- `orchestrator.log` – execution log

---

## Evaluation

### Metrics computed

The following metrics are computed from the fault-level matrix (TP/FP/FN/TN) and
differential ground truth, as implemented in `agenticapi/evaluation/metrics.py`:

| Metric | Formula | Description |
|---|---|---|
| **True Positives (tp)** | Count of faults detected | A fault is detected when at least one test case that exercises the fault passes on the clean run and fails under the injected fault. |
| **False Positives (fp)** | Count of faults flagged but not detected | A fault has `clean_fail_case_ids` but is not in the detected set. |
| **False Negatives (fn)** | Count of faults missed | `fn = opportunity_count - tp`. |
| **True Negatives (tn)** | Count of faults not flagged | `tn = opportunity_count - fp`. |
| **Precision** | `tp / (tp + fp)` | Fraction of detected faults that are true faults. |
| **Recall** | `tp / (tp + fn)` | Fraction of actual detected faults. |
| **F1-score** | `2 * prec * rec / (prec + rec)` | Harmonic mean of precision and recall. |
| **Accuracy** | `(tp + tn) / (tp + tn + fp + fn)` | Overall correctness ratio. |
| **Fault detection rate** | `tp / len(eligible)` | Fraction of eligible faults detected. |
| **Opportunity-adjusted detection** | `TP / opportunity_faults` | Per metric definitions: `TP / opportunity_faults = recall`. |

### Ground truth and fault classification

- Faults are injected through the synthetic mock API's admin endpoint.
- Differential ground truth uses three states: `True` when clean evidence confirms
  the fault, `False` when clean evidence confirms its absence, and `None` when
  evidence is missing, incomplete, inconclusive, mixed, or conflicting.
- `None` cases are excluded from binary denominators; they are not treated as
  false negatives, false positives, oracle gaps, or detections.
- `ERROR` and `INVALID_TEST` outcomes are reported separately and are never counted
  as detections.
- Day18 added completeness checks to Shop and DeskOps signature resolution so
  missing status codes or body fields resolve to `None`. These fixes apply to
  later evaluations and did not retroactively change earlier experiment outputs.
- Spurious detections, oracle gaps, and agreements are tracked separately from
  the primary TP/FP/FN/TN matrix. Oracle gaps are recorded as GT `True` with no
  oracle detection; the metrics loop does not attribute a mechanism.

### Per-condition evaluation

Each condition's results are evaluated independently. The fault-level matrix and
related metrics are stored in `condition_result.json` per condition and seed.
Provenance validation ensures that all 20 condition-seed result files are valid
before analysis.

### LLM conditions

When no LLM provider is enabled, conditions C2–C8 are marked `BLOCKED` and no
evaluation metrics are computed. When a local or compatible provider is available,
the same metric pipeline applies, with LLM call counts, token usage, and cost
reporting only when pricing information is configured. Not all corrected LLM
conditions completed; timeouts and blocked rows remain visible in the audit
artifacts.

---

## Limitations and research readiness

The following limitations apply across the preserved evidence:

1. **Synthetic APIs and fault catalogues**: Shop v1/v2 and DeskOps are synthetic
   fixtures authored for this repository. The 12 Shop faults and 6 DeskOps faults
   are repository-authored alongside the mock APIs. They are not real-world
   replications and may favor the generated test strategies.

2. **Oracle co-authorship**: The oracle, fault catalogue, specification, and mock
   implementation were authored together. Detections can show spec conformance
   under repository-authored expectations, not agreement with independent human
   judgment.

3. **Unresolved ground truth**: Tri-state ground truth leaves many cases `None`.
   Unresolved cases are excluded from binary denominators and are not coerced into
   negatives.

4. **No independent human validation**: No genuine independent reviewer labels,
   reviewer completion dates, or adjudications exist. The Day17 review package is
   blinded and blank. R1/R2 files are exploratory only and must not be reported as
   inter-rater agreement.

5. **Incomplete LLM evidence**: Historical paid-model results, Phase 4 and
   Day5–Day8 local-Ollama results, and the Day13 corrected audit are distinct
   stages. The corrected full Shop LLM matrix was aborted after Ollama read
   timeouts; partial evidence was preserved. Day16 recorded 24 completed, 6
   blocked, and 48 missing ablation rows.

6. **Seeds are not independent datasets**: Deterministic seeds were stable, and
   LLM seeds were repeated stochastic runs of the same synthetic specification.
   The project does not claim independent statistical samples.

7. **No statistical inference**: No p-values, confidence intervals, bootstraps,
   effect sizes, or significance claims were produced. Day15–Day20 results are
   descriptive.

8. **No causal or general claims**: Ablation differences are descriptive under
   specific fixtures, budgets, prompts, and local model behavior. The evidence
   does not establish causal component effects, domain superiority, or general
   superiority of multi-agent systems.

9. **Comparability constraints**: Original full-budget runs, equal-budget runs,
   ablation runs, and corrected-audit runs differ in budgets, fixtures, oracle
   revisions, or provider settings. They are reported separately rather than
   pooled.

10. **No retrospective correction**: Day18 ground-truth completeness fixes apply
    to later evaluations; earlier experiment outputs were deliberately preserved
    unchanged.

11. **Research readiness**: Implementation and preservation audits pass, but LLM
    ablation evidence and human validation are blocked. The repository is
    `NOT_READY_FOR_RELEASE` for research claims and
    `READY_FOR_INTERNAL_AUDIT_CONTINUATION`.

---

## Future Work

The following research directions are identified for future investigation:

- **Complete the corrected LLM matrix**: Re-run blocked and missing Day13–Day16 LLM
  conditions under a stable provider, preserving all timeout evidence.

- **Independent human validation**: Obtain genuine reviewer labels, reviewer
  provenance, completion dates, and adjudications before making oracle-quality
  claims.

- **Independent APIs**: Add independently authored APIs and fault catalogues;
  additional seeds of the same synthetic specification do not provide independent
  datasets.

- **Predefined statistical analysis**: Only after sufficient independent evidence
  exists, preregister and apply appropriate tests or confidence intervals.

- **Oracle independence**: Develop human-authored, spec-independent expectations
  to reduce oracle co-authorship bias.

- **Ground-truth completeness**: Reduce unresolved `None` cases with evidence that
  meets the tri-state policy; never coerce missing evidence into negatives.

- **Cost measurement**: Where monetary claims are needed, configure explicit
  pricing and report measured values; null cost fields are not zero-cost results.

- **Broader fault types**: Expand synthetic catalogues with additional stateful,
  authorization, and business-rule faults under budgets that give each fault a
  real execution opportunity.

---

## Documentation

| Document | Description |
|---|---|
| `docs/index.md` | Documentation landing page with links and brief explanations |
| `docs/research_design.md` | Research motivation, gap, objectives, questions, methodology, validity considerations |
| `docs/architecture.md` | Software architecture, component relationships, agent responsibilities, execution flow |
| `docs/methodology.md` | Research methodology and experimental conditions |
| `docs/experimental_setup.md` | Software, model, datasets, configuration, dependencies, experiment setup |
| `docs/evaluation.md` | Metrics, ground truth, fault classification, precision, recall, F1-score, FP, FN |
| `docs/results.md` | Actual experimental results and their interpretation |
| `docs/limitations.md` | Actual limitations and threats to validity |
| `docs/reproducibility.md` | Complete instructions for another researcher to reproduce the experiments |
| `docs/related_work.md` | Verified related research only |
| `docs/repository_audit.md` | Original architecture, audit findings, and changes made |
| `artifacts/README.md` | Artifact inventory and preservation guidance |
| `artifacts/day20-final-audit/FINAL_PROJECT_AUDIT.md` | Final Day20 audit and release classification |
| `artifacts/day20-final-audit/RELEASE_READINESS.md` | Final release-readiness checklist |

Each document in the `docs/` directory serves a distinct purpose and can be accessed
via relative links from the README and from each other.

---

## Citation

If you find this research implementation useful, you may cite it as an unpublished research project:

```
Kandel, I. (2026). Evaluating Feedback-Driven Multi-Agent LLMs for REST API Fault Detection [Unpublished research implementation].
https://github.com/TechCharlie0/rest-api-fault-detection-llm
```

This is an unpublished research implementation. No journal or conference publication, peer-review acceptance, institutional affiliation, or funding is claimed.
---

## License

This project has no declared public redistribution license.

---

## Contribution

This repository is a research implementation. If you contribute
feedback, bug reports, or improvements, please use the GitHub Issues interface.
No claims of collaboration or authorship are implied by accepting issues or pull
requests.

---
