# Fixes Applied

## Day11 Code or Methodology Fixes

None applied.

No tracked source, test, config, dataset, annotation, historical report, or experiment artifact was modified. No historical experiment was rerun. No methodology was changed silently. No commit or push was made.

Day11 created only the seven audit documents in `artifacts/day11-technical-audit/`.

## Pre-existing Ruff Cache Change

The cache entry `.ruff_cache/0.14.6/14780313363954777744` had already changed during Day10, before the Day11 baseline:

- Day10 baseline: `f5ca72da6f4d1b37b9cfc12a412667cd6b3dca6b3172d9cb804ed325540f10d4`
- Day11 baseline and current: `e395fe3d614674de9053cf0f165d393c6ed01940d63ea4bb1008088f663a6c97`

It was not cleaned or deleted. Day11 Ruff checks used `--no-cache` and left it unchanged.

## Proposed Fixes Requiring Approval

These are confirmed defects that could change historical interpretation, so they are documented only:

1. Add a final clamp to generated case lists in `GeneratorAgent.run()` and `_deterministic()` using `context.config.max_cases_total`.
2. Cap feedback-adapted cases in `agenticapi/agents/orchestrator.py:255-259` to the remaining budget.
3. Align the FP computation in `agenticapi/evaluation/metrics.py:180-185` with `docs/evaluation.md`, then regenerate derived precision/F1 only if explicitly approved.
4. Return `None` for missing or inconclusive clean evidence in differential ground truth instead of `False`.
5. Either implement true single-variable C6/C7 ablations or keep them excluded and label them explicitly as invalid in reports.
6. Add canonical dataset hashes to `datasets/SHA256SUMS` and CI verification.
7. Use `assert_safe_base_url` in `ExecutionEngine.__init__`.
8. Raise on unknown config keys in `load_experiment_config`.
9. Pass configured temperature and seed through the OpenAI-compatible provider.
10. Correct stale CLI/setup documentation and add a Dockerfile or supported-runtime document.

Do not apply any of these before user approval.
