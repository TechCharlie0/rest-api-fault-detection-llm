# Approval-Required Changes

Day11.2 stopped before source changes. Explicit approval is required for both blocked implementation tracks.

## 1. Budget Survivor Rule

Approve one rule:

1. Stable global `[:N]` clip after all appends.
2. Source-priority reservation: feedback → LLM → deterministic.
3. Coverage-first round-robin by operation, then technique.
4. Technique-fair rotation with per-operation cap retained.
5. Derived per-operation quota `N / operation_count` with deterministic tie-break.
6. Two-budget design: base cap N plus separately counted feedback adaptations.
7. Cap over final executable cases after repair with an explicit replacement rule.
8. Keep the budget nominal and rename the metric budget utilization.

Also approve:

- uniqueness key: `(operation_id, technique)` or `case_id`;
- invalid-case accounting point;
- whether the cap is before or after repair;
- whether feedback is guaranteed a slot;
- whether C0_legacy keeps the shared configured budget or gets an explicit exception;
- corrected-run scope and versioned output directory.

## 2. Ground-Truth and Metric Semantics

Approve documented definitions for:

- missing clean record;
- step-less clean record;
- inconclusive clean evidence;
- mixed/conflicting evidence;
- `oracle_gap` when GT is `None`;
- `spurious_detection` when GT is `None`;
- agreement reporting when GT is `None`;
- whether an unresolved-count field is added;
- how historical `null` GT values are labeled as historical/superseded;
- resolution of the `oracle_gap` doc/code mismatch at `docs/evaluation.md:84,159-160` versus `metrics.py:149-150`.

## 3. Corrected Runs

Approve whether to run:

- deterministic-only corrected conditions and label them incomplete; or
- defer all corrected runs until a provider/model is available.

No historical directory may be reused or overwritten.
