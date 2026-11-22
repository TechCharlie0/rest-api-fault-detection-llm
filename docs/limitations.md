# Limitations

This document discusses the actual limitations and threats to validity of the
research findings from the AgenticAPI project. Each limitation is numbered for
clear reference.

## 1. Single synthetic specification

The primary results use one 15-operation OpenAPI specification (petstore/shop)
with operations across product, order, user, health, and inventory domains. Day 4
added a seven-operation v2 fixture, but both are small synthetic shop APIs from
the same authored family. Results may not generalize to APIs with different
structures, scales, or domains (e.g., banking, healthcare, microservices
architectures). Larger or more complex APIs may produce different fault detection
rates.

## 2. Spec-derived oracle

The oracle uses the same specification as the generator. This means observed
detections may reflect spec conformance rather than independent human judgment.
The C1-vs-C0 comparison is further confounded by oracle strength differences (C1
uses a full status/schema/state/rules oracle, while C0 uses `status < 500`). It
is unclear whether detected faults are "real" or merely reflect spec compliance.

## 3. Author-made fault catalogue

The primary 12 injected faults are authored alongside the mock API. The v2 run
supports only six applicable faults (F04, F05, F08, F09, F11, F12) because the
smaller seven-operation spec does not contain all original routes. The catalogue
may favor schema-aware cases, creating a bias toward C1_schema detection. Faults
that are schema-rich may be more readily detected by a schema-aware pipeline,
while faults that are more "logic-rich" may not be as well represented. The
catalogue does not claim statistical representativeness of real-world API faults.

## 4. One mock API implementation

The local loopback mock API is a simplified representation of a real REST API.
Fault models, timing, concurrency, latency, and production-scale load are not
represented. Real APIs may have different error-handling patterns, authentication
mechanisms, and stateful behaviors that are not captured by the mock.

## 5. One LLM deployment

The deterministic conditions (C0_legacy, C1_schema, C1R_randomized) do not use
LLMs. Phase 4 executed C2 and C3 with local `qwen2.5:1.5b`, and Day 4 executed C6
and C7 with the deterministic provider, not a real LLM. The remaining LLM
conditions have not been executed with real credentials, so broad claims about
multi-agent LLM behavior are not supported. Any claims about single-agent or
multi-agent LLM performance beyond those bounded runs would be speculative. The
multi-agent pipeline may produce more false positives without proportional recall
gains, but this requires further investigation with stronger models and multiple
specifications.

## 6. Deterministic stability across seeds

All five seeds (1–5) produce identical per-condition results. This is because the
generation prompt does not incorporate the outer seed; the generation is fully
deterministic given the same spec and seed. This means the experiment effectively
has one outcome per condition, not five independent replicates. No inferential
statistical test is appropriate with one outcome per condition. A future study
needs multiple specs, repeated stochastic runs, and confidence intervals.

## 7. Confounded C1-vs-C0 comparison

The difference between C1 and C0 is attributed to three factors operating
simultaneously:

- **Schema-aware generation**: C1 uses deterministic schema-aware planning, while
  C0 uses legacy template-based generation.
- **Case count**: C1 uses 51 generated cases per run, while C0 uses 15.
- **Oracle strength**: C1 uses a full status/schema/state/rules oracle, while C0
  uses `status < 500`.

The experiment does not isolate the effect of any single factor. It is unknown
whether the observed improvement is primarily due to schema-aware generation,
the larger case count, the stronger oracle, or some combination thereof.

## 8. No inferential statistics

With three to five deterministic seeds and one API, no inferential statistical
test is appropriate. A future study needs multiple specifications, repeated
stochastic runs, and confidence intervals to support statistical claims.

## 9. LLM conditions blocked

Without an API key, the default configuration blocks LLM conditions. Phase 4
executed C2 and C3 with a local Ollama model, and Day 4 used the deterministic
provider for C6/C7, so those bounded results exist. The remaining conditions
have not been executed with a real hosted LLM. The code infrastructure supports
them when credentials are provided; the blocking is a configuration state, not a
design limitation.

## 10. Randomized values only affect functional bodies

C1R_randomized confirms that technique-specific cases (not randomized functional
values or query values) drive the detection behavior. This limits the
generalizability of findings to scenarios where functional value diversity matters
(e.g., boundary value analysis, randomized query parameter testing). The finding
does not extend to scenarios where value diversity is the primary detection driver.

## 11. Day 4 feedback and v2 limitations

Day 4 shows that execution feedback is now a real adaptation loop: C7 changed
planning and generation after a clean failure, while C6 did not. However, with
the deterministic provider it added one clean false alarm and did not improve
fault detection (10/12 in both C6 and C7). The v2 fixture executed all seven
operations, but its clean pass rate was 13/19 because the mock and spec disagree
on global security, multipart bodies, ID types, and one negative-status
expectation. These results should be reported as bounded implementation evidence,
not as general evidence that feedback improves fault detection.

## Summary

These limitations should be considered when interpreting the experimental results.
The strongest supported finding is that schema-aware deterministic pipeline (C1)
outperforms the conventional legacy baseline (C0) under the specific specification
and fault catalogue used. The generalizability of this finding to other APIs,
fault models, and LLM configurations is limited by the above threats to validity.