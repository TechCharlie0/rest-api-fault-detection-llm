# Historical Preservation Report

## Git State

- HEAD before and after Day11.2: `bd84d12c86149061cb88d1f1447b55cabcf2385d`
- Branch: `main`
- Remote: `origin https://github.com/TechCharlie0/rest-api-fault-detection-llm.git` (fetch and push)
- Baseline full status: 10159 entries; 27 modified, 10132 untracked, 0 deleted.
- Final full status after all Day11.2 reports: 10169 entries; 27 modified, 10142 untracked, 0 deleted.
- Every baseline status entry remains present. The 10 new Git-visible entries are the Day11.2 deliverables in `artifacts/day11-2-corrected-evaluation/`.
- No commit, push, reset, stash, checkout, revert, clean, destructive deletion, package installation, paid API, external production API, or historical overwrite occurred.

## Baseline Manifest

- Baseline manifest: 19522 files, SHA-256 `0535b811eb36dc411c302082fdeef04ac67ac43314686900338debcf21f9e985`.
- No source/config/test/dataset/report file was modified. Only the 10 new report files were added.
- The final manifest hash is intentionally not recorded inside a report it would invalidate.

## Day11.1 Preservation

Verified present and unchanged:

- `agenticapi/evaluation/metrics.py` FP condition at `:180-185`.
- `tests/test_false_positive_regression.py`.
- All nine Day11.1 report files under `artifacts/day11-1-correctness-fixes/`.

Dataset and historical file hashes verified unchanged:

- `datasets/shop_openapi3.json`: `4a1d500a6203521748be0972bd78505bcd4483fb252c475f0c583e386941f74b`
- `datasets/shop_openapi3_v2.json`: `cb105d2b393f062153910b6b97e003e9fa45f47ec205ecab31a9b79917fc3f9b`
- `datasets/deskops_openapi3.json`: `7a8b3147f77a55962a84d6a2143a32d20909d15c06d65a40c3843705fface5b6`
- `artifacts/day10-statistical-analysis/verification_results.json`: `48ca59fe0b257a3ca16263a622d291abed715ab277b98dcdb58efa66cd74c532`
- `.ruff_cache/0.14.6/14780313363954777744`: `e395fe3d614674de9053cf0f165d393c6ed01940d63ea4bb1008088f663a6c97`

Historical directory hashes verified unchanged using `find <dir> -type f -print0 | sort -z | xargs -0 sha256sum | sha256sum`:

- `artifacts/day4`: `9d3cc81da5440a7640f2270c901492e2abec76572eb8544e5b18c6adc6ae0cdb`
- `artifacts/day4-1-v2-aligned`: `6070ab58a9eeed599672e1a384e9148b85ba0cfd756131b5499e319c8beda090`
- `artifacts/day4-2-v2-aligned`: `8ae15a4e8c24dc47cb9d29c3ea8d4bd6c3c8fffa8c581f27267192fe30ade9de`
- `artifacts/day5-seed-study`: `d8d410b9871b29899146c3ea39b374e1ce8b3705d4501863f1d05d05ee06dc5c`
- `artifacts/day6-equal-budget`: `1b0067dbfabfc933aef897fa0ac48631b05ddb14dd2be82dbb05b4baf05e70c3`
- `artifacts/runs`: `c656bf5a40e6e4a817d014a8af23ae7df1e4f3b9f22df7413baba2890486e993`
- `artifacts/oracle-audit`: `be3579fb065f04ea5df163c6ef8c88ef3c9d3020f66aee78f0ef1ad6c40f915e`
- `artifacts/day7-ablation/runs/20261121T065022Z-day7-ablation`: `d8a116024762bab506552c8bea93dc3f60b6caac96bf390092b6e5c6657c6de5`
- `artifacts/day8-second-dataset/runs/20261121T125027Z-day8-second-dataset`: `ff6cc103b7c4faae45866af196b32c4cd972997866b79e86332c116682391e4f`
- `artifacts/day10-statistical-analysis`: `6c2faa73d2360a532a739e832eda3fc88726d2164da6d9626a1a14cfafc2fa06`
- `artifacts/day11-technical-audit`: `3dcde59541966e1ca43248161d1c93f236acc1982a25154f55810ddc9ebf9a07`
- `artifacts/day11-1-correctness-fixes`: `61ec08c3325070cdd740a713a4f947ad98bdab4a7b595c6a9c29e3e336881a42`

No old output directory was reused. No corrected-output directory was created because no corrected run occurred.
