# Metric Semantics and Documentation

Status: APPROVED POLICY IMPLEMENTED

## Metrics changes

`agenticapi/evaluation/metrics.py` now aggregates differential GT as tri-state:

- Per fault: `ground_truth_observed`, `ground_truth_status`, `ground_truth_comparable_cases`, `ground_truth_unresolved_cases`, `ground_truth_positive_cases`, `ground_truth_negative_cases`, `ground_truth_agreement`, `oracle_gap`, and `spurious_detection`.
- Global: `negative_faults`, `unresolved_faults`, `comparable_faults`, `unresolved_fault_count`, `comparable_case_pairs`, `unresolved_case_pairs`, `oracle_gap_rate`, `spurious_detection_rate`, and `agreement_rate`.
- Unresolved pairs are excluded from comparable denominators.
- Rates are `None` when `comparable_faults == 0`, distinguishing undefined from a genuine zero rate.
- The FP fix at `agenticapi/evaluation/metrics.py:180-191` remains intact.

## Oracle gap resolution

The authoritative definition remains `oracle_gap ⇔ differential GT True ∧ oracle not detected`, as implemented in `metrics.py` and documented in `docs/evaluation.md`. The literal “oracle’s own clean-pass + fail pair” reading was rejected because it would make `oracle_gap = detected ∧ ¬detected`, contradicting validation-filtering documentation.

## Documentation changes

- `docs/evaluation.md`
  - Describes tri-state GT, unresolved evidence, comparable denominators, and the new fields.
  - Rewords spurious detection and oracle gap without changing their meaning.
- `docs/research_design.md`
  - Adds Day11.3 generation-accounting and three-state-GT sections.
  - Preserves the existing historical confound notes.
