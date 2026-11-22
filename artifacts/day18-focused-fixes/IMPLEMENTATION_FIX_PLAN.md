# Day18 Focused Fix Plan

## D1 — Incomplete GT evidence resolving to False
- Evidence: `agenticapi/evaluation/ground_truth.py` and `agenticapi/evaluation/deskops_domain.py` computed booleans from missing `status_code` or missing body fields; missing values compared unequal and resolved to `False` or `True`.
- Correct behavior: missing/incomplete response evidence must resolve to `None` under the approved tri-state GT policy.
- Scope: response-signature resolution in Shop `F01`–`F12` and DeskOps `L01`–`L06`.
- Change: require complete relevant status codes and relevant body fields before resolving booleans.
- Regression tests: `tests/test_day18_ground_truth_integrity.py`.

## D2 — Unrealizable oracle-gap mechanism example
- Evidence: `docs/evaluation.md` gave validation filtering as an example cause of an oracle gap.
- Correct behavior: the metrics loop records oracle gaps by GT/oracle disagreement but does not attribute a mechanism.
- Scope: documentation only; authoritative oracle-gap definition unchanged.
- Change: remove the mechanism example and state that mechanism claims require separate execution evidence.

## Exclusions
- No historical artifacts were overwritten or deleted.
- No experiment results were recomputed or edited.
- No config, metric definition, or approved methodology was changed.
- No package install, paid API, production request, or destructive git operation was used.
