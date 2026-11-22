# D2 — Oracle-Gap Documentation Correction

## Defect
- `docs/evaluation.md` described an oracle gap as a GT-`True` case the oracle missed, “e.g., due to validation filtering.”
- The current metrics loop cannot attribute an oracle gap to validation filtering; it only records the GT/oracle disagreement.
- The example invited an unsupported mechanism claim.

## Fix
- Removed the mechanism example.
- Added an explicit statement that mechanism claims require separate execution evidence.
- The authoritative definition remains unchanged: comparable differential GT `True` plus oracle not detected.

## Scope
- Documentation only.
- No metric code, experiment output, historical report, or config was changed.
