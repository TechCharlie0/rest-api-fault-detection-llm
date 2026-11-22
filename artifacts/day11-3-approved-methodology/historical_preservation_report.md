# Historical Preservation Report

Status: APPROVED POLICY IMPLEMENTED

## Baseline

- Before source edits: HEAD `bd84d12c86149061cb88d1f1447b55cabcf2385d`, branch `main`.
- Baseline status: 10169 entries; 27 modified, 10142 untracked, 0 deleted.
- Baseline manifest: 19532 files, SHA-256 `4d08ff2fe6f820819ac4b5b592034f7f61ed208f3ac3c328d0f42665c5a3ded3`.
- Snapshots: `/tmp/day11-3/head_before.txt`, `branch_before.txt`, `remote_before.txt`, `status_before.txt`, `manifest_before.tsv`, `key_hashes_before.txt`.
- Final manifest hash is intentionally not recorded inside this report because writing the report would invalidate it.

## Key File Hash Comparison

All 12 baseline key hashes were compared against current files. Result: 8 expected changes, 4 unchanged, 0 missing.

| File | Baseline -> Current | Result |
|---|---|---|
| `agenticapi/agents/generator.py` | `779dcf1e…` -> `5813beaf…` | expected change |
| `agenticapi/agents/orchestrator.py` | `26ce521d…` -> `dce2ba8e…` | expected change |
| `agenticapi/agents/planner.py` | `bd808b6c…` -> `bd808b6c…` | unchanged |
| `agenticapi/models.py` | `9f36bdc0…` -> `9f36bdc0…` | unchanged |
| `agenticapi/evaluation/ground_truth.py` | `62d89d77…` -> `8e24fdbd…` | expected change |
| `agenticapi/evaluation/deskops_domain.py` | `eb57626e…` -> `e6865af8…` | expected change |
| `agenticapi/evaluation/metrics.py` | `b6938ff7…` -> `fe17c0a9…` | expected change |
| `agenticapi/evaluation/runner.py` | `1dc44adf…` -> `5e3b4954…` | expected change |
| `agenticapi/agents/repairer.py` | `6beb510d…` -> `6beb510d…` | unchanged |
| `tests/test_false_positive_regression.py` | `0a5534be…` -> `0a5534be…` | unchanged |
| `docs/evaluation.md` | `85b74915…` -> `f3a5e10a…` | expected change |
| `docs/research_design.md` | `e49cc0dc…` -> `46e53409…` | expected change |

Full current hashes:

- `agenticapi/agents/generator.py`: `5813beafd76716e464195c23e25b275105ccb29bb109551130adf681f07cd364`
- `agenticapi/agents/orchestrator.py`: `dce2ba8e5d309875318ba88199888f88d47f486f61b7e6d90642475dcc8045aa`
- `agenticapi/evaluation/ground_truth.py`: `8e24fdbdec92bfbd22d8d49fc5c6bb2fb593c9df1cf9c92c0c5d2cb61f6bf44c`
- `agenticapi/evaluation/deskops_domain.py`: `e6865af836893dc55cbcf31f3432abd3cc939d47b10855b0208613be6276d43e`
- `agenticapi/evaluation/metrics.py`: `fe17c0a90beb4e0f55f688029f47e45845a59d254e66ed0b3c8c3460b1a41d26`
- `agenticapi/evaluation/runner.py`: `5e3b49546ad79c4e0d1cc90cf62dcb0d0f1a865fe284a4afe08b7c573513624d`
- `docs/evaluation.md`: `f3a5e10ac89a10eca10f630e56f4a331b0e75e7085637fa1aa9c90c6e70bd973`
- `docs/research_design.md`: `46e534094bbe321de92e7e2626b7662e0803d6ad969dc36a0568425f22295413`
- `tests/test_day11_3_methodology.py`: `3a470e915631e175c2bf738d517f0f34d225caf4376b1eee38439288d8263697`

## Historical Dataset And Artifact Hash Recheck

All 16 baseline historical hashes were rechecked: 3 dataset files, 12 historical artifact directories, and 1 Ruff cache file. Result: 16 unchanged, 0 changed, 0 missing.

Dataset files were checked with `sha256sum <file>`. Directories were checked with `find <dir> -type f -print0 | sort -z | xargs -0 sha256sum | sha256sum`, matching the Day11.2 method.

| Path | SHA-256 | Result |
|---|---|---|
| `datasets/shop_openapi3.json` | `4a1d500a6203521748be0972bd78505bcd4483fb252c475f0c583e386941f74b` | unchanged |
| `datasets/shop_openapi3_v2.json` | `cb105d2b393f062153910b6b97e003e9fa45f47ec205ecab31a9b79917fc3f9b` | unchanged |
| `datasets/deskops_openapi3.json` | `7a8b3147f77a55962a84d6a2143a32d20909d15c06d65a40c3843705fface5b6` | unchanged |
| `artifacts/day4` | `9d3cc81da5440a7640f2270c901492e2abec76572eb8544e5b18c6adc6ae0cdb` | unchanged |
| `artifacts/day4-1-v2-aligned` | `6070ab58a9eeed599672e1a384e9148b85ba0cfd756131b5499e319c8beda090` | unchanged |
| `artifacts/day4-2-v2-aligned` | `8ae15a4e8c24dc47cb9d29c3ea8d4bd6c3c8fffa8c581f27267192fe30ade9de` | unchanged |
| `artifacts/day5-seed-study` | `d8d410b9871b29899146c3ea39b374e1ce8b3705d4501863f1d05d05ee06dc5c` | unchanged |
| `artifacts/day6-equal-budget` | `1b0067dbfabfc933aef897fa0ac48631b05ddb14dd2be82dbb05b4baf05e70c3` | unchanged |
| `artifacts/runs` | `c656bf5a40e6e4a817d014a8af23ae7df1e4f3b9f22df7413baba2890486e993` | unchanged |
| `artifacts/oracle-audit` | `be3579fb065f04ea5df163c6ef8c88ef3c9d3020f66aee78f0ef1ad6c40f915e` | unchanged |
| `artifacts/day7-ablation/runs/20261121T065022Z-day7-ablation` | `d8a116024762bab506552c8bea93dc3f60b6caac96bf390092b6e5c6657c6de5` | unchanged |
| `artifacts/day8-second-dataset/runs/20261121T125027Z-day8-second-dataset` | `ff6cc103b7c4faae45866af196b32c4cd972997866b79e86332c116682391e4f` | unchanged |
| `artifacts/day10-statistical-analysis` | `6c2faa73d2360a532a739e832eda3fc88726d2164da6d9626a1a14cfafc2fa06` | unchanged |
| `artifacts/day11-technical-audit` | `3dcde59541966e1ca43248161d1c93f236acc1982a25154f55810ddc9ebf9a07` | unchanged |
| `artifacts/day11-1-correctness-fixes` | `61ec08c3325070cdd740a713a4f947ad98bdab4a7b595c6a9c29e3e336881a42` | unchanged |
| `.ruff_cache/0.14.6/14780313363954777744` | `e395fe3d614674de9053cf0f165d393c6ed01940d63ea4bb1008088f663a6c97` | unchanged |

## Manifest Investigation

- Baseline manifest: 19532 files.
- Current manifest: 19544 files.
- Delta: 12 added, 0 removed, 30 changed.
- Classification of the 30 changed entries: 8 expected source/documentation changes, 22 generated cache changes, 0 unexpected changes.
- Classification of the 12 added entries: 10 required Day11.3 reports, 1 required regression test, 1 generated pytest cache file. No unexpected additions.

Expected source/documentation changes among the 30 changed entries:

- `agenticapi/agents/generator.py`
- `agenticapi/agents/orchestrator.py`
- `agenticapi/evaluation/deskops_domain.py`
- `agenticapi/evaluation/ground_truth.py`
- `agenticapi/evaluation/metrics.py`
- `agenticapi/evaluation/runner.py`
- `docs/evaluation.md`
- `docs/research_design.md`

Generated cache changes among the 30 changed entries:

- `.mypy_cache/3.12/agenticapi/agents/__init__.meta.json`
- `.mypy_cache/3.12/agenticapi/agents/generator.data.json`
- `.mypy_cache/3.12/agenticapi/agents/generator.meta.json`
- `.mypy_cache/3.12/agenticapi/agents/orchestrator.data.json`
- `.mypy_cache/3.12/agenticapi/agents/orchestrator.meta.json`
- `.mypy_cache/3.12/agenticapi/agents/repairer.meta.json`
- `.mypy_cache/3.12/agenticapi/evaluation/baselines.meta.json`
- `.mypy_cache/3.12/agenticapi/evaluation/deskops_domain.data.json`
- `.mypy_cache/3.12/agenticapi/evaluation/deskops_domain.meta.json`
- `.mypy_cache/3.12/agenticapi/evaluation/domains.meta.json`
- `.mypy_cache/3.12/agenticapi/evaluation/ground_truth.data.json`
- `.mypy_cache/3.12/agenticapi/evaluation/ground_truth.meta.json`
- `.mypy_cache/3.12/agenticapi/evaluation/metrics.meta.json`
- `.mypy_cache/3.12/agenticapi/evaluation/runner.meta.json`
- `.pytest_cache/v/cache/nodeids`
- `agenticapi/agents/__pycache__/generator.cpython-314.pyc`
- `agenticapi/agents/__pycache__/orchestrator.cpython-314.pyc`
- `agenticapi/evaluation/__pycache__/deskops_domain.cpython-314.pyc`
- `agenticapi/evaluation/__pycache__/ground_truth.cpython-314.pyc`
- `agenticapi/evaluation/__pycache__/metrics.cpython-314.pyc`
- `agenticapi/evaluation/__pycache__/runner.cpython-314.pyc`
- `tests/__pycache__/test_false_positive_regression.cpython-314-pytest-9.2.0.pyc`

Generated cache addition:

- `tests/__pycache__/test_day11_3_methodology.cpython-314-pytest-9.2.0.pyc`

No cache file was deleted or cleaned.

## Status Comparison

| State | Entries | Modified | Untracked | Deleted |
|---|---:|---:|---:|---:|
| Baseline | 10169 | 27 | 10142 | 0 |
| Current | 10182 | 29 | 10153 | 0 |

- Baseline status entries missing: 0.
- New status entries: 13.
- New modified entries: `agenticapi/evaluation/ground_truth.py`, `docs/evaluation.md`.
- New untracked entries: the 10 Day11.3 reports and `tests/test_day11_3_methodology.py`.

## Historical File Conclusion

- Historical files modified: 0.
- Historical files deleted: 0.
- Baseline files missing: 0.
- Unexpected modifications: 0.
- STOP conditions: none triggered.
- No automatic restoration was attempted.
