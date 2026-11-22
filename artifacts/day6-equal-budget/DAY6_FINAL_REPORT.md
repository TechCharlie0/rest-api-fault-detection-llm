# Day 6 Final Report — Equal-Budget Comparison (5 conditions × 10 seeds)

## AUDIT

**Start state.** HEAD `bd84d12c86149061cb88d1f1447b55cabcf2385d`, `main...origin/main` with no divergence, empty stash, 55 porcelain entries (21 modified, 34 untracked, 0 deletions). All pre-existing files were preserved; nothing was deleted, reset, stashed, checked out, reverted, committed or pushed.

**Condition/budget findings** (`agenticapi/evaluation/conditions.py`, `baselines.py`, `orchestrator.py`, `generator.py`, `planner.py`):

- The five requested conditions had *different* effective budgets: `C0_full_oracle` hardcoded 15/1; `C1_equal_budget`, `C2_equal_budget`, `C3_equal_budget` hardcoded 15/1; `C1_schema`, `C1R_randomized`, `C2_single_llm`, `C3_multi_llm` inherited config values. `C0_legacy` uses `legacy_cases()` (fixed 1 case/op, status<500 oracle) with no planner/validator.
- Per-op caps are enforced in `planner.py:78,107`; the total cap is applied in `generator.py:890` (`raw_cases[:max_cases_total]`); the deterministic path enforces only the per-op cap.
- `_infer_techniques` puts `Technique.FUNCTIONAL` first (`planner.py:35`); with budget 1/op, C1/C1R degrade to one functional case per operation.
- Repair never increases case count. Per-condition exceptions are contained by `run_condition` (BLOCKED/FAILED), so one bad condition cannot kill a run.
- Historical figures came from a paid `openai_compatible`/`gpt-4o-mini` run; no local-Ollama historical run existed. A local provider (`qwen2.5:1.5b` on `http://localhost:11434`) was available, so no paid API was used.
- Denominator caveats: `fault_detection_rate` divides by all 6 applicable faults (F04, F05, F08, F09, F11, F12); F09/F11 have no detectable opportunity on this fixture. `fault_detection_rate_with_opportunity` divides by faults with a real opportunity (1 here: F12). `pass_rate` = PASS/executed. C0 uses the legacy oracle; all other conditions use the full oracle. These are reported separately, never pooled.

## DESIGN

**Equal budget definition:** a common *ceiling* of `max_cases_total=7`, `max_cases_per_operation=1` on `datasets/shop_openapi3_v2.json` (7 operations: health, list_users, create_user, list_products, create_product, list_orders, create_order). This is the smallest budget covering every operation exactly once, so all conditions are capped identically and operation coverage is comparable. `configs/day6_equal_budget.json` pins all five requested conditions, seeds 1–10, `max_repairs=2`, `max_llm_calls=60`, `max_cost_usd=0`, no LLM fallback, and leaves `C1R_randomized` byte-for-byte the Day 5 condition. LLM conditions were allowed to yield fewer *valid/executed* cases than the ceiling; generated/valid/executed counts are reported separately. `C0_full_oracle` was not run (not in the five-condition request). New budget tests in `tests/test_runner.py` prove the overrides (7 passed).

**Why a fix was needed:** under the shared ceiling the local 1.5B model's generation looped on unbounded JSON fields, filling the token cap and producing truncated JSON → repair loops → BLOCKED conditions. Four full-run attempts and several smokes were preserved under `artifacts/day6-equal-budget/runs/` and `/tmp/` as evidence.

## FIX

Minimal schema/prompt-contract fixes only — no oracle, fault catalogue, assertion or scoring changes:

1. `agenticapi/agents/generator.py`: `_generation_schema(max_cases_total)` deep-copies the generation schema and sets `cases.maxItems` to the configured budget; `gateway.complete(..., response_schema=...)` now passes it. Previously `maxItems` was hardcoded 12 and ignored the budget.
2. `agenticapi/llm/schemas.py`: bounded the loop-prone arrays (`steps` ≤2, `assertions` ≤3, `oracle_rules` ≤2) and the recursive/unbounded fields: all string fields got `maxLength` (48–72 chars), `body` became a flat explicit-key object, `path_params`/`headers`/`query`/`form`/`files` got flat primitive values, and all assertion/top-level schemas got `additionalProperties: false`.
3. `agenticapi/llm/schemas.py`: `ASSERTION_SCHEMA.kind` is now an enum matching the validator's accepted vocabulary (`status`, `schema`, `json_path`, `header`, `same_as_step`). Without it the model emitted `kind: "object"`, which the validator rejected for all 7 cases.

**Before → after:** generation consumed the full token cap (4608 tokens in ~13 min, truncated JSON, repair loops, BLOCKED/FAILED) → generation closed at ~960 tokens in ~2.5 min, and C3 completed in ~4–5 min/seed. The assertion enum turned C3 from `FAILED` (0 executable) into `COMPLETED` (4 executable). Tests were added/updated in `tests/test_agents.py` and `tests/test_llm.py` (dynamic case-budget binding, bounded arrays/strings, flat body, enum-kind, and no-opportunity fault checks).

**Important consistency note:** the first C2 batch (run `20261121T041413Z`) used the intermediate schema. Because prompts embed the schema JSON (`build_messages`), C2 was re-run in full under the final schema and the same env as C3 (`20261121T060506Z`); its metrics shifted (pass 0.8571→0.5857, detection 0.1667→0.0167). Only the re-run C2 is used in the final analysis.

## TEST

- `python3 -m pytest -q`: **98 passed** (includes new Day 6 budget and schema tests).
- `python3 -m ruff check agenticapi tests`: **All checks passed**.
- `python3 -m mypy agenticapi`: **Success: no issues found in 48 source files**.
- `python3 scripts/check_secrets.py`: **no credential-like strings found**.
- Four aborted full-run attempts preserved (`20261121T013142Z`, `014313Z`, `020005Z`, `022028Z`), plus the successful deterministic+C2 batch (`041413Z`) and the final C3 (`051743Z`) / C2 re-run (`060506Z`) batches. The final combined run dir is `20261121T060506Z-day6-equal-budget` (assembled by copying condition directories; sources unchanged).
- Provider: local Ollama 0.40.16, `qwen2.5:1.5b`, `temperature=0`, per-seed provider, final runs with `NUM_PREDICT=5120`, `NUM_CTX=8192`, `TIMEOUT=1600s`. No paid API, no installs, no production calls.

## EXPERIMENT

All **50 runs (5 conditions × 10 seeds) are COMPLETED** — zero BLOCKED/FAILED in the final analysis. C0/C1/C1R ran deterministically (~0.21–0.27 s/seed); C2 re-run averaged 92.8 s/seed (1 LLM call, 1554/696 tokens); C3 averaged 249.0 s/seed (4 LLM calls, 4633/2317 tokens). Run dir stamps are UTC; host timezone is +05:45.

## ANALYZE

| Condition | Gen/Valid/Exec (mean) | Ops covered | Clean pass rate | False alarm | Faults detected (of 6) | Detection rate | Detection w/ opportunity | P / R / F1 | Mean runtime |
|---|---|---|---|---|---|---|---|---|---|
| C0_legacy | 7 / 7 / 7 | 7/7 | 1.0000 | 0.0000 | 0 | 0.0000 | 0.0000 (legacy oracle; 1 opportunity existed but was missed) | 0/0/0 | 0.22 s |
| C1_schema | 7 / 7 / 7 | 7/7 | 1.0000 | 0.0000 | 1 (F12) | 0.1667 | 1.0000 | 1/1/1 | 0.27 s |
| C1R_randomized | 7 / 7 / 7 | 7/7 | 0.9143 | 0.0857 | 1 (F12) | 0.1667 | 1.0000 | 1/1/1 | 0.21 s |
| C2_single_llm | 7 / 7 / 7 | 7/7 | 0.5857 | 0.4286 | 0.1 (F12 in seed 1 only) | 0.0167 | 0.1000 | 0.1/0.1/0.1 | 92.84 s |
| C3_multi_llm | 7 / 4 / 4 | 4/7 | 1.0000 | 0.0000 | 0 | 0.0000 | 0.0000 (no opportunity: 6 no-opportunity faults) | 0/0/0 | 248.98 s |

**Per-seed detail** (in `day6-equal-budget-analysis.json`): C0 and C1 are identical across all seeds; C1R pass rates are 1.0 in 4 seeds and 0.8571 in 6 (known fixture-constraint seed sensitivity, unchanged from Day 5); C2 seed 1 detects F12 with pass 0.7143, seeds 2–10 detect nothing with pass 0.5714 (3 false alarms per seed); C3 is identical in all seeds (4 valid cases, four operations, no assertions survived validation, zero false alarms, zero detections). Across all conditions only F12 was ever detected; F04, F05, F08, F09, F11 were no-opportunity faults for every suite, and F12 became no-opportunity for C3's four cases. Zero variance in most metrics — descriptive statistics only, no inferential test (scipy unavailable; 10 deterministic repeats of one specification are not independent datasets).

**Interpretation:** with an equal ceiling, the deterministic approaches (C1/C1R) give full operation coverage and detect the single available fault with no false alarms (C1) or few (C1R). The local single-LLM condition covers all operations but is unreliable: its assertions frequently misfire on clean runs (pass 0.5857) and it detects F12 in only 1/10 seeds. The multi-LLM condition is the weakest under this weak local model: only 4/7 generated cases survive validation (invented paths are dropped by repair), leaving 4/7 operations and no fault opportunity; its clean cases pass, but it detects nothing. These results do not reproduce the historical paid-model rankings; with the same budget the strong deterministic planner is the most fault-effective setup on this fixture. Historical paid-API figures are not comparable to this local-model run.

## VERIFY

- Datasets: `shop_openapi3.json` = `4a1d500a…41f74b`, `shop_openapi3_v2.json` = `cb105d2b…fc3f9b` (unchanged).
- Directory fingerprints via `find -type f -print0 | sort -z | xargs -0 sha256sum | sha256sum` all match the Day 6 start baselines exactly: `artifacts/day4` `9d3cc81d…e0cdb`, `day4-1-v2-aligned` `6070ab58…eda090`, `day4-2-v2-aligned` `8ae15a4e…ade9de`, `day5-seed-study` `d8d410b9…e06dc5c`, `artifacts/runs` `c656bf5a…606e993`, `artifacts/oracle-audit` `be3579fb…0f915e`.
- Git: HEAD unchanged at `bd84d12`; branch tracks `origin/main` with no divergence; no commit, push, stash, reset or deletion. Porcelain entries 59 = original 55 + 2 modified source files (`generator.py`, `schemas.py`) + 2 new Day 6 paths (`configs/day6_equal_budget.json`, `artifacts/day6-equal-budget/`).
- Full analysis artifact: `artifacts/day6-equal-budget/day6-equal-budget-analysis.json` (per-seed records, aggregates, config, dataset hashes, statistical note).

## LIMITATIONS

- One local 1.5B instructed model on one small OpenAPI fixture; results are not generalisable to stronger LLMs or larger APIs.
- Equal budget is a ceiling (7/1), not a guaranteed quota; C3 executed only 4 cases because validation dropped invented paths.
- The final schema fixes changed the generation prompt; C2 was fully re-run to keep C2/C3 on the same prompt contract, while deterministic conditions are unaffected by schema text.
- 10 seeds are deterministic repeats, not independent datasets; several metrics have zero variance and no significance claims are made.
- C0 uses a different oracle (legacy status<500) by design; its detection rate is not directly comparable to the full-oracle conditions.
