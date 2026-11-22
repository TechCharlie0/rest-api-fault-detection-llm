# Research Validity Audit

## Confirmed Findings

- The study is explicitly a synthetic, feasibility-oriented benchmark. `docs/research_design.md:9-10` disclaims contribution/generalization, and `:14-17` states H1 is confounded by generation, case count, and oracle strength.
- C0 versus C1 is not a clean causal comparison: 15 cases with `status<500` versus 51 cases with a fuller oracle (`docs/limitations.md:63-76`). Internal docs conflict on the headline score: `artifacts/README.md:16` reports 12/12, while `README.md:382-418` and `docs/results.md:16-18,28-33` mark 12/12 as superseded by 10/12.
- Oracle co-design is material. The canonical full-budget score `0.8333` and equal-budget score `0.4167` differ by `0.4166`, but both are canonical oracle variants and differ in budget and opportunity count (10 versus 5). This is a budget/coverage gap, not an isolated oracle effect. The apparent ranking reversal is an alphabetical tie-break, not a real rank change.
- Fault opportunities differ sharply: 50 canonical records have zero applicable opportunity; Day6 C3 and several Day7 conditions have none. Day10 correctly blanks opportunity-aware rates, but comparing raw zero-valued rates across those conditions would be misleading.
- Budgets and execution are unequal: phase4 uses 12 for some conditions and 51 for C1_schema; Day6/Day7/Day8 nominally use 7, but deterministic and feedback paths exceed or change executed counts. Day7 C3/C8/D7 executed 4 cases while C4/C5 executed 7; Day8 D7 executed 8.
- Day7 ablations are valid only for C3 baseline, C4, C5, C8, D7, and D7-no-repair. C6 is a no-op and C7 is confounded (`DAY7_FINAL_REPORT.md:21-31`).
- Day8 uses a genuinely different synthetic domain (DeskOps, 7 operations, separate L01-L06 faults), but remains synthetic and model-scoped (`DAY8_FINAL_REPORT.md:20-32`).
- Seeds are repeated runs of one synthetic specification, not independent datasets. Statistical significance is not claimed and should not be inferred.
- Phase4 config says `openai_compatible/gpt-4o-mini` while its manifest says `ollama/qwen2.5:1.5b`; actual provider identity is unresolved from artifacts alone.
- Day9 is not independent human validation. `DAY9_FINAL_REPORT.md:6-16` says collection is pending; `DAY9_FINAL_AUDIT_REPORT.md:7` says independent validation was not completed. R1/R2 workspace labels are identical across all 8 judgment fields, so kappa `1.0` reflects shared provenance, not independent agreement. Adjudication remains `PENDING`.

## Interpretations

- The strongest reproducible evidence is raw per-seed artifacts plus deterministic Day9/Day10 reanalysis.
- The weakest links are source provenance, setup documentation, budget enforcement, and the hand-merged Day8 C8 canonical directory.
- Results support descriptive feasibility only within the cited synthetic fixtures, budgets, oracle variants, and local `qwen2.5:1.5b` runs. They do not support causal, generalizable, statistically significant, or human-validated claims.

## Unresolved Threats

- Exact clean-checkout rerun is impossible: current source hash `912e27629420bb4e4209568b5c0cee6d7c05fdb86423b53c55b86144aeda6eca` differs from HEAD `21a80b7cbe1f3f8d87be3f32fa008e9eb822b153179cea90aa7a34492b22093b` and all canonical run manifests.
- Phase4 provider identity cannot be established from artifacts.
- Day8 C8 completed results cannot be traced to the `artifact_dir` paths recorded in canonical condition results.
- Independent human annotation and R1 provenance remain unverified.
- No reruns, paid APIs, installs, or external calls were used, so stochastic LLM behavior was not re-observed.

## Claim Boundary

Use language such as "descriptively observed in these synthetic fixtures" rather than "demonstrated", "validated", "significant", or "generally applicable". Do not fix metric definitions retroactively without approval.
