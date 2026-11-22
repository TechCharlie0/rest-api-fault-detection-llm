# Research Limitations

## Execution
- The corrected full LLM matrix did not complete. `C3_multi_llm` was blocked by local Ollama read timeouts; five ablation/measurement conditions were not attempted in that run.
- The full DeskOps LLM matrix was not attempted after timeout evidence; only deterministic DeskOps conditions were run.
- Missing rows are not negative results and must not enter statistical denominators.

## Statistical
- Comparable GT denominators are one fault per Shop v2 seed and two per DeskOps seed.
- No hypothesis tests, confidence intervals, bootstraps, effect-size estimates, or significance claims were performed.
- Cross-domain results are descriptive robustness observations, not independent replication.

## Ground Truth
- Many cases remain unresolved under tri-state GT: five unresolved faults per Shop v2 seed and four per DeskOps seed.
- Day18 fixed incomplete-record handling after the Day13 runs; historical outputs were not recomputed.
- The authoritative oracle-gap definition is unchanged, but mechanism attribution is unsupported.

## Human Validation
- No genuine independent human labels, reviewer completion dates, or adjudicated consensus exist.
- Existing R1/R2 files are exploratory only and must not be treated as independent agreement.

## Release
- The evidence supports implementation and reproducibility statements, not publication-ready research conclusions.
