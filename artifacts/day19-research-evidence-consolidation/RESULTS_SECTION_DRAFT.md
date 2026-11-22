# Results Section Draft — Descriptive Only

## Completed Corrected Evidence

Corrected deterministic execution produced 12 primary condition-seed rows: six Shop v2 rows and six DeskOps rows. Six additional deterministic rows inside the partial LLM run were treated as supplementary only and were not pooled with primary rows.

## Integrity and Reproducibility

Integrity validation found no failures among completed rows; missing rows remained classified as `MISSING`. Re-executed deterministic runs matched original rows semantically in 12/12 cases after excluding artifact paths and timing fields.

## Descriptive Detection Outcomes

For Shop v2 deterministic conditions, fault detection with opportunity was `1.0`, precision `1.0`, recall `1.0`, and F1 `1.0`. Each seed had one comparable fault and five unresolved faults.

For DeskOps deterministic conditions, fault detection with opportunity was `0.666667`, precision `1.0`, recall `0.666667`, and F1 `0.8`. Each seed had two comparable faults and four unresolved faults.

These values describe completed, comparable cases only. They are not estimates of overall oracle quality, and unresolved GT cases were not coerced into negatives.

## Ablation and Robustness Coverage

The corrected ablation inventory covered deterministic generation completely, but the LLM baseline/single-variable ablation group was blocked, the measurement ablation group was blocked, and cross-domain robustness remained partial. No causal ablation effects can be reported.

## Human Validation

No genuine independent human validation was available. The existing R1/R2 files are exploratory and cannot support inter-rater agreement or adjudicated oracle-quality claims.

## Status of Inferences

No p-values, confidence intervals, bootstraps, effect sizes, or significance claims were produced. The evidence supports implementation, integrity, reproducibility, and descriptive outcome statements only.
