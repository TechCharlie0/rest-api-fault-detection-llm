# Corrected Evaluation Results

## Status

**NO CORRECTED EXPERIMENTS RUN.**

Day11.2 stopped in Phase 1 before implementation, so no corrected experiment matrix was executed and no versioned corrected-output directory was created.

## Provenance

- Baseline HEAD: `bd84d12c86149061cb88d1f1447b55cabcf2385d`.
- Branch: `main`.
- Day11.1 FP fix and `tests/test_false_positive_regression.py` remain present and unchanged.
- No source/configuration version was created for a corrected run.

## Local Feasibility Assessed

- Deterministic conditions can run locally without network or credentials via `DeterministicProvider`.
- LLM conditions require a configured provider. No API key is configured; local Ollama has no installed models. A full corrected matrix would require a model pull or credentials, which were not used.
- `scripts/day10_statistical_analysis.py` hardcodes historical canonical paths; any future corrected analysis must use a separate `--output-dir`.

## Labeling

Historical outputs remain historical. No results in this report should be interpreted as corrected experimental evidence. Future corrected outputs must be placed under a clearly named versioned directory such as `artifacts/day11-2-corrected-evaluation-v1/` and must label completeness and methodology differences.
