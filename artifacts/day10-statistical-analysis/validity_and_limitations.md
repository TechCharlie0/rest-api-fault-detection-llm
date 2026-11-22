# Day 10 Validity and Limitations Audit

Canonical per-seed records: 246. Inventory rows: 246. Superseded/noncanonical condition records left untouched: 411.

## Confirmed

| Threat | Evidence | Impact | Action |
| --- | --- | --- | --- |
| Budget non-equivalence | phase4 and day4/day5 use full budgets; day6/day7/day8 use a 7-case ceiling; oracle audit is full-budget/equal-budget mixed. | Pooling rates across these groups would confound budget with condition. | Comparisons are grouped by experiment and budget scope. |
| Oracle variant differences | oracle-audit CSVs show oracle variants and a 0.4166 inflation versus fair equal-budget score. | Detection rankings can change with oracle choice. | Oracle audit is kept separate; oracle_variant is recorded in the inventory. |
| No-opportunity faults | Several conditions have zero applicable fault opportunities; no-opportunity faults are recorded separately. | Treating them as misses would understate conditions with narrow case coverage. | Opportunity-aware rates are blank when no opportunity exists. |
| Oracle-audit derived summaries | artifacts/oracle-audit contains CSV/JSON summaries derived from the one-seed oracle-day3 run. | Ranking and inflation tables do not show seed variability or all run-level fields. | The per-seed oracle-day3 condition_result.json files are the source of truth; CSVs are cross-checks. |
| Provider/model metadata mismatch | phase4 run.json config names openai_compatible/gpt-4o-mini while its notes name local Ollama qwen2.5:1.5b. | The actual provider identity for that historical run is not independently established. | No provider attribution is made beyond the recorded fields. |
| Local weak model and synthetic fixtures | Day 6-8 final runs use local qwen2.5:1.5b on small synthetic APIs. | Results do not generalise to stronger models or real APIs. | Findings are scoped to these fixtures and this model. |
| Seeds are not independent datasets | All seed grids repeat one specification per experiment. | Dispersion does not justify confidence intervals or significance tests. | Only descriptive statistics are reported. |
| Day 6 prompt/schema intervention | Day 6 final report documents schema fixes and a complete C2 schema rerun. | Intermediate C2 figures are not comparable to final C2/C3. | Only the final combined run directory is included. |
| Invalid Day 7 ablations | Day 7 report excludes C6 as a runtime no-op and C7 as two-variable confounded. | Including them would invalidate single-variable causal interpretation. | They are excluded from the canonical ablation set. |
| Day 8 C8 retries | Day 8 report preserves blocked/time-out C8 attempts; only completed results were merged. | Counting retries as independent runs would duplicate or bias C8. | Retry directories remain excluded. |
| Day 9 assisted R2 | Day 9 final audit classifies R2 as assisted and not independent. | Agreement statistics are not human inter-reviewer validation. | Day 9 evidence is used only as a validity limitation. |
| R1/R2 label identity | Day 9 audit found identical labels in all eight judgment fields. | Kappa 1.0 values reflect shared provenance, not independent agreement. | No human-validated claim is made. |
| Undefined precision/recall/F1 | Several records have no opportunity faults or no positive predictions. | Zero placeholders would be misleading. | Undefined values are blank in the inventory and excluded from means. |
| Dataset version changes | day4-v2 has a different v2 hash from the canonical aligned v2 hash; day4-1 used an intermediate state. | Those runs are not comparable to final aligned v2 results. | Only day4-2 is included as the aligned full-budget v2 reference. |
| Nominal ceiling not always binding | phase4 C1_schema has mean generation coverage 4.25 against its 12-case setting; Day 8 D7_execution_feedback has 1.142857 against 7 cases. | Configured budget is not a guaranteed quota; clipping would misstate observed behavior. | Generation coverage is retained above 1 and comparisons stay within experiment/budget scope. |

## Suspected

| Threat | Evidence | Impact | Action |
| --- | --- | --- | --- |
| C8 runtime variability | Day 8 C8 runtimes vary widely and required retries/time-outs. | May reflect environment/backend variability rather than condition behavior. | Runtime is reported descriptively; no causal interpretation is attached. |
| Shared annotation provenance | R1 and R2 are label-identical across all 28 samples. | May indicate shared drafting or review by one agent/person. | Treated as exploratory only; independent review remains required. |

## Unresolved

| Threat | Evidence | Impact | Action |
| --- | --- | --- | --- |
| Independent human validation | Main R2 template is blank; adjudication template is empty; R1 provenance unverified. | The study cannot be described as human-validated. | Requires two genuinely independent reviewers and optional third-reviewer adjudication. |
| Actual phase4 provider | Config notes disagree about provider/model identity. | Cannot attribute phase4 LLM differences to a named provider. | Needs original run logs or an independent reproduction. |

## Corrections Applied

- Excluded superseded audit-final, unaligned/intermediate v2, blocked, smoke and retry run directories.
- Used the final combined Day 6 run and its re-run C2 instead of earlier intermediate batches.
- Used per-seed condition_result.json as the source of truth.
- Preserved missing values as blank and excluded them from descriptive denominators.
- Excluded no-opportunity faults from missed detections and left opportunity-aware rates undefined when no opportunity exists.
- Separated full-budget, equal-budget and oracle-defect evidence; cross-checked derived oracle summaries against their per-seed run.
- Separated Shop v1, Shop v2 and DeskOps comparisons.
- Reported no significance tests and no research-paper claims.

## Claim Boundary

All findings are descriptive within the cited synthetic fixtures, budgets, oracle variants and local model. No statistically significant, generally applicable or human-validated claim is made.
