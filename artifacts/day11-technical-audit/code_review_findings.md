# Code Review Findings

No code was modified. Findings are classified as confirmed, suspected, or test gap. Line citations are from the current working tree; source provenance drift is documented in `reproducibility_audit.md`.

## High Impact

1. **Confirmed — budget ceiling not globally enforced.** `agenticapi/agents/generator.py:875-900` caps deterministic cases per operation only; `:857` and `:902` append feedback cases; `agenticapi/agents/orchestrator.py:254-259,306` appends adapted cases without a remaining-budget clamp. Only the LLM path clamps at `generator.py:948-953`. Historical impact: phase4 C1_schema and Day8 D7_execution_feedback exceed their configured ceilings.

2. **Confirmed — FP formula contradicts documentation.** `agenticapi/evaluation/metrics.py:180-185` counts every fault with `clean_fail_case_ids` as a false positive, without requiring that the fault be absent from `detected_faults`. `docs/evaluation.md:23,47-51` requires "not in the detected set". Precision and F1 in `metrics.py:186-188` inherit the definition. Historical impact: stored precision/F1 could change if corrected.

3. **Confirmed code path; impact suspected — inconclusive differential GT treated as negative.** `agenticapi/evaluation/ground_truth.py:317-322` and `agenticapi/evaluation/deskops_domain.py:308-313` map missing clean record/signal to `False`. This can turn unresolved evidence into a confirmed negative and affect detection rates.

4. **Confirmed — generators remain Shop-specific.** `agenticapi/agents/generator.py:26-50,151-162,269-273,466-517` hardcodes Shop authorization/state/idempotency assumptions. Day8 artifacts show deskops faults L03/L05/L06 with `no_opportunity=true` and L04 GT `null`. DeskOps generation quality is therefore not equivalent.

5. **Confirmed — configuration fields are declared but unused.** `agenticapi/models.py:469-476` declares `max_calls`, `max_cost_usd`, `pytest_timeout_seconds`, and related fields. `agenticapi/agents/orchestrator.py:91` passes only `max_calls`; `agenticapi/llm/gateway.py:28-33,115` has independent repair limits; `max_cost_usd` and `pytest_timeout_seconds` have no use site. `llm_provider` is overwritten from `Settings` in `agenticapi/agents/orchestrator.py:66-79`, and `agenticapi/llm/provider.py:561-582` uses provider settings despite stale documentation.

6. **Confirmed — aggregation mixes denominators.** `agenticapi/evaluation/runner.py:205-210` computes `execution_feedback_requested_mean` from completed runs but `execution_feedback_applied_mean` from all runs. Summaries can compare different populations.

7. **Confirmed — OpenAI-compatible provider ignores seed and temperature.** `agenticapi/llm/provider.py:144-156` hardcodes `temperature=0`; `provider.py:561-582` never passes a seed. Seeding is implemented/tested only for Ollama (`tests/test_research_eval.py:142-194`). Reported LLM reproducibility does not generalize to the OpenAI-compatible path.

## Medium Impact

8. **Confirmed — C6 is a no-op and C7 is confounded.** `agenticapi/evaluation/conditions.py:16-17,150-169`: C6 disables feedback already disabled by default; C7 changes both repair and feedback. `docs/research_design.md:124-126` excludes both. Tests only assert flag differences (`tests/test_pipeline.py:70-104`).

9. **Confirmed — `valid_test_rate` duplicates `pass_rate`.** `agenticapi/evaluation/metrics.py:214,218` both compute `PASS / total`; `docs/evaluation.md:33` defines `valid_test_rate` as accepted / generated. The metric name is misleading.

10. **Confirmed — execution schema omits fields the parser reads.** `agenticapi/llm/schemas.py:167-180` forbids `query`, `form`, and `files`, while `agenticapi/agents/generator.py:1033-1041` parses them. Valid LLM output could be rejected or fields lost.

11. **Confirmed — F08 ground truth hardcodes stock threshold.** `agenticapi/evaluation/ground_truth.py:146,257` uses `quantity > 5` against mock stock 5 in `agenticapi/mock_api/store.py:60`. This couples oracle logic to fixture state rather than fault activation.

12. **Confirmed — unknown config keys are silently dropped.** `agenticapi/evaluation/runner.py:25-31` filters keys to dataclass fields without raising. Typos in experiment configs are ignored.

13. **Confirmed — Day9 artifacts use a mechanical `HUMAN_ANALYSIS` label.** `artifacts/day9-human-validation/DAY9_FINAL_AUDIT_REPORT.md:7,81,116,144` and `reviewer-analysis/annotation_analysis.json:2,6` label assisted/non-independent annotations as human analysis. Claim should remain `PENDING` and exploratory-assisted.

## Security and Infrastructure

14. **Confirmed security gap — loopback check is prefix-based.** `agenticapi/execution/executor.py:75-79` accepts `http://127.0.0.1.evil.com` because it uses `startswith`. The stricter `assert_safe_base_url` helper exists at `agenticapi/security.py:79-84` but is unused here.

15. **Confirmed — no Dockerfile.** No Docker artifact exists in the repository. CI uses Python 3.14 (`.github/workflows/ci.yml:21-35`) while `requirements-txt.txt` pins 24 transitive packages. `docs/readiness.md:51` incorrectly says no CI workflow exists.

16. **Confirmed — dataset checksum file is incomplete.** `datasets/SHA256SUMS:1-2` covers only Shop v1 and Petstore; canonical `shop_openapi3_v2.json` and `deskops_openapi3.json` are omitted from CI hash verification.

17. **Confirmed — `.env.example` is stale.** `.env.example:4-5` says the provider setting does not select a client, but `agenticapi/llm/provider.py:568-569` uses it.

## Low Impact / Test Gaps

18. **Confirmed minor — duplicated validation errors.** `agenticapi/agents/validator.py:100-102` validates assertion kinds inside the step loop, duplicating errors.

19. **Suspected low — silent `zip` truncation.** `agenticapi/agents/oracle.py:80` uses `zip(..., strict=False)`, which can silently ignore unequal-length sequences.

20. **Confirmed dead code.** `agenticapi/agents/multi_agent.py:220` checks `error is None` though `agenticapi/execution/executor.py:52` defaults to `""`; `:367-368` hardcodes `<repo-root>/...`. No importers were found.

21. **Confirmed test-only gap.** `agenticapi/evaluation/oracle_ground.py:153-161` flat checkers for F05/F06/F07/F09 always return `None`; they are used by tests, not production differential GT.

## Strengths

- Explicit domain isolation and fault catalogues (`agenticapi/evaluation/domains.py`, `deskops_domain.py`).
- Blinded Day9 workflow refuses to fabricate independent labels (`agenticapi/human_validation.py`, `DAY9_FINAL_REPORT.md`).
- Mock API fault injection is tested for both datasets (`tests/test_mock_api.py`, `tests/test_deskops_alignment.py`).
- Run manifests and source hashes exist (`agenticapi/evaluation/manifest.py`).
- Security helpers and generated-code validation are centralized (`agenticapi/security.py`, `agenticapi/agents/code_renderer.py`).
- Research docs explicitly flag invalid ablations (`docs/research_design.md:118-130`).
- CI runs pytest, Ruff, Mypy, and dataset hash checks, though checksum coverage is incomplete.
