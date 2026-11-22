# Supported Claims

1. The approved two-budget generation policy and tri-state GT policy were implemented and regression-tested in Day11.3.
2. Day18 fixed incomplete-record GT resolution so missing status or body evidence resolves to `None` in Shop and DeskOps signature functions.
3. Corrected deterministic execution completed for Shop v2 and DeskOps under the Day12/Day13 configs: 12 primary condition-seeds plus 6 supplementary completed rows.
4. Day14 found no integrity failures in observed completed rows and confirmed 12/12 semantic reproducibility after excluding timing fields.
5. Descriptively, Shop v2 deterministic conditions had fault detection with opportunity `1.0`, precision/recall/F1 `1.0`, one comparable fault and five unresolved faults per seed.
6. Descriptively, DeskOps deterministic conditions had fault detection with opportunity `0.666667`, precision `1.0`, recall `0.666667`, F1 `0.8`, two comparable faults and four unresolved faults per seed.
7. Existing R1/R2 annotation files cannot be reported as independent human validation.
8. The corrected LLM ablation matrix is incomplete because local Ollama read timeouts blocked and aborted runs.
9. Full tests, Ruff, Mypy, and secret scanning passed after Day18 fixes.

All claims above are implementation, execution, integrity, or descriptive claims. None establish statistical significance, causality, human-validated oracle quality, or publication readiness.
