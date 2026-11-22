# Metric Semantics Audit

## Documented Definitions

- `docs/evaluation.md:22-31` defines TP, FP, FN, TN, precision, recall, F1, and accuracy with zero denominators returning `0.0`.
- `docs/evaluation.md:47-51` defines the binary matrix.
- `docs/evaluation.md:79-86` defines `observed_faults`, `oracle_gaps`, `spurious_detections`, and `agreements` only for binary GT.
- `docs/evaluation.md:154-163` defines spurious detections and oracle gaps in clean-pass/fail terms.
- `docs/research_design.md:66-81` lists only binary feasibility metrics.
- Day11.1 FP fix matches `docs/evaluation.md:23,47-48` and remains valid.

## Undefined Interpretations

| Question | Documented? | Current Day11.2 Action |
|---|---|---|
| Missing clean record → `None` | No | STOP; current `False` preserved |
| Step-less clean record → `None` | No | STOP |
| Inconclusive clean evidence → `None` | No | STOP |
| Mixed/conflicting evidence aggregation | No general rule | STOP |
| `oracle_gap` when GT is `None` | No | STOP |
| `spurious_detection` when GT is `None` | No | STOP |
| Agreement when GT is `None` | No | STOP |
| Separate unresolved count | No field exists | Approval required |
| GT exclusion from binary denominators | Implemented indirectly; not documented for unresolved GT | Approval required |
| Serialization of reinterpreted historical `null` GT values | No rule | Historical data untouched |

## Binary vs Undefined

- Binary zero denominators are documented as `0.0` (`docs/evaluation.md:26-29`; `metrics.py:187-191`).
- Undefined GT is currently represented as `None` in `fault_details` (`metrics.py:168-174`) and as JSON `null`, but this is code behavior, not documented metric policy.
- GT does not feed TP/FP/FN/precision/recall (`metrics.py:177-191`; `docs/evaluation.md:162-163`).

## Conclusion

The approved three-state policy does not supply enough documented metric semantics to implement unresolved-evidence handling. STOP is mandatory.
