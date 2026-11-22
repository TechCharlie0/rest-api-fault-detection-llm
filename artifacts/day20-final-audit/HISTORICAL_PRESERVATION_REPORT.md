# Historical Preservation Report

## Scope
- Verify that pre-existing important files and historical artifacts were preserved through Day12–Day20.

## Baseline
- Initial status: 10,182 entries; 29 modified, 10,153 untracked, 0 deleted.
- Important hashes: 45/45 present and unchanged at baseline.
- Historical hashes: 16/16 unchanged at baseline.
- Baseline manifest SHA-256: `c2a66ce8642a09ab95d2fe0b77d0499e52eba3b78e0dd0cd67a28458c92c036d`.

## Pre-Report Day20 Snapshot
- Important hashes: 45 present; 42 unchanged; 3 expected changed; 0 missing; 0 unexpected.
- Expected changed important files:
  - `agenticapi/evaluation/ground_truth.py`
  - `agenticapi/evaluation/deskops_domain.py`
  - `docs/evaluation.md`
- Historical hashes: 16 present; 16 unchanged; 0 changed; 0 missing.
- Manifest delta from baseline: 721 added, 0 removed, 12 changed.
- The 12 changed entries were 3 expected source/docs files and 9 generated cache files.
- Git status: 10,902 entries; 29 modified, 10,873 untracked, 0 deleted.
- Manifest SHA-256: `1a8698b6aa54f980adc65a1b5fd13a8c3dba8e63f16a64a54b3818d30d3f62e0`.

## Operations Avoided
- No commit, push, revert, reset, clean, stash, force checkout, or destructive deletion.
- No historical experiment output was overwritten.
- No package install, paid API, or production request was used.

## Self-Invalidation Note
- This report was written after the snapshot above; writing Day20 report files changes the final manifest hash.
- `artifacts/day20-final-audit/FINAL_VERIFICATION_RESULTS.json` records the post-report state.
