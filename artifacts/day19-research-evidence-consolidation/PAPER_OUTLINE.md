# Paper Outline — Structured Draft

## Title
Local LLM-based REST API fault detection with tri-state differential ground truth: implemented methodology and incomplete corrected-evidence results

## 1. Introduction
- Problem: generated REST API test cases and oracle-based fault detection.
- Motivation: separate generation/validation failure from ground-truth uncertainty.
- Status note: this outline is structured material, not a publication-ready manuscript.

## 2. Methodology
- Two-budget generation accounting: base cap applies to deduplicated initial cases; feedback separately accounted.
- Tri-state GT: `True`, `False`, `None`; unresolved evidence excluded from binary denominators.
- Conditions: deterministic baseline, LLM baseline, single-variable ablations, measurement ablation; excluded invalid/confounded conditions.
- Datasets: Shop v2 and DeskOps.

## 3. Implementation
- Agent roles, validation, repair, execution feedback.
- Day18 completeness fix for Shop/DeskOps GT signatures.

## 4. Experimental Protocol
- Seeds 1–3; base budget seven cases; max one case per operation.
- Configs and run manifests in Day12 design.
- Local Ollama-only corrected execution policy.

## 5. Results
- Report only completed deterministic evidence descriptively.
- Report blocked/incomplete LLM matrix explicitly.

## 6. Threats to Validity
- Small comparable denominators; unresolved GT.
- No human validation.
- Local resource timeout.
- No causal or significance claims.

## 7. Reproducibility
- Day14 integrity and deterministic reproducibility evidence.
- Run-level artifacts and preservation checks.

## 8. Conclusion
- The project provides an implemented and auditable methodology and evidence package.
- Research conclusions requiring complete LLM ablations and human validation remain unavailable.
