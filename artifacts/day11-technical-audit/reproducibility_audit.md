# Reproducibility and Security Audit

## Commands Run

All commands were run without package installation, paid APIs, external production requests, or experiment reruns:

- `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest` → `123 passed in 13.16s`
- Targeted: `tests/test_agents.py tests/test_runner.py tests/test_pipeline.py tests/test_security.py tests/test_oracle_variants.py` → 56 passed
- `python3 -m ruff check --no-cache agenticapi scripts tests` → `All checks passed!`
- `python3 -m mypy agenticapi` → `Success: no issues found in 56 source files`
- `python3 scripts/check_secrets.py` → `no credential-like strings found in scanned files`
- Day10 analysis rerun to `/tmp/day11/day10-repro` with `--verification-json artifacts/day10-statistical-analysis/verification_results.json` → all 7 outputs byte-identical, 0 mismatches.

## Dataset and Config Hashes

Canonical dataset SHA-256 values all matched Day10 baselines:

- `datasets/shop_openapi3.json`: `4a1d500a6203521748be0972bd78505bcd4483fb252c475f0c583e386941f74b`
- `datasets/shop_openapi3_v2.json`: `cb105d2b393f062153910b6b97e003e9fa45f47ec205ecab31a9b79917fc3f9b`
- `datasets/deskops_openapi3.json`: `7a8b3147f77a55962a84d6a2143a32d20909d15c06d65a40c3843705fface5b6`

`datasets/SHA256SUMS:1-2` covers only Shop v1 and Petstore; the two canonical datasets above are missing from CI hash verification.

Config hashes recorded during this audit:

- `configs/default.json`: `945b6d9a3e5dcf7d41f7df482c0b1a7d9e8939365eeac90eb3e69a6a6055e2a8`
- `configs/day6_equal_budget.json`: `5b20d6d7243792e07d964990cf13df03adfb8036561f580d099f20c939c428bf`
- `configs/day7_ablation.json`: `d74afd33bf40dc7e1a31924d6d7a99202a4b1a7d44cb3fcf80b89dfdc6097a97`
- `configs/day8_second_dataset.json`: `edfe730fdfa9393c9e74a689e560ab6f191de9c55e106c782a8114fefc56a601`
- `configs/oracle_audit.json`: `5318498f3c978cf41aa53a84c02356ceeeebe95e6f3a1e22fc06a77d3345bf7c`

All 12 historical dataset/experiment directory hashes recorded by Day10 matched current files.

## Source Provenance

Using `agenticapi/evaluation/manifest.py:31-41` (`relative path + NUL + bytes + NUL`):

- Current working tree, 56 `agenticapi/*.py` files: `912e27629420bb4e4209568b5c0cee6d7c05fdb86423b53c55b86144aeda6eca`
- HEAD, 48 `agenticapi/*.py` files: `21a80b7cbe1f3f8d87be3f32fa008e9eb822b153179cea90aa7a34492b22093b`
- phase4-final manifest: `553b5e7bcdbb2ad7a06417011c88de3f59ec4ab4241ee3f4a145800671fcfec1`
- Day7 canonical manifest: `4ded3cfeebfec2b3b07c34b628c268ed3eb9a6994e3a0464e1bd9c0c4792a7cc`
- Day8 canonical manifest: `738e334544ac19e03508d8e9c52542acfb4b952172ce8d415dcce0b485dfc5ff`

No canonical run matches the current tree or HEAD. Exact clean-checkout reproduction is therefore not possible; raw artifacts and hashes remain the traceable evidence.

Day7 and Day8 record identical prompt/schema hashes: `prompts_sha256=dd1bfca05ffd7eaa85deb174a7b607809b69a294f3aa0717b464ff17d81d10c8`, `schemas_sha256=7571c179693d523fdf6ba1565302a2e912b7bf4c74db5ebc5bd8054a7b4f4e6b`.

## Documentation and Traceability Gaps

- `agenticapi/cli.py:23-34` exposes only `run`, `conditions`, `check`, and `mock`; documented `python -m agenticapi run-condition C1_schema --seed 1` (`docs/reproducibility.md:162`, `README.md:798`) fails with argparse invalid choice.
- `check` prints graph metrics (`cli.py:42-47`), not the environment validation claimed in `docs/reproducibility.md:106-124` and `README.md:760-772`.
- `docs/reproducibility.md:178,184,189` claims per-seed `orchestrator.log`; repository-wide count is 0.
- `requirements-txt.txt` pins 24 packages; older reports claim 51. No Dockerfile exists.
- `.github/workflows/ci.yml` exists and uses Python 3.14; `docs/readiness.md:51` incorrectly says no CI workflow exists.
- Day8 canonical run has no `results.csv`, charts, or `SHA256SUMS`; all 10 canonical C8 `artifact_dir` paths point to non-existent nested paths. Day8 helper scripts listed in its report are missing from `/tmp`.
- Day9 reanalysis was reproducible in prior work; Day10 reanalysis is byte-identical in this audit.

## Ruff Cache Investigation

The pre-existing cache file `.ruff_cache/0.14.6/14780313363954777744` changed during Day10:

- Day10 baseline `f5ca72da6f4d1b37b9cfc12a412667cd6b3dca6b3172d9cb804ed325540f10d4`
- Day11 baseline/current `e395fe3d614674de9053cf0f165d393c6ed01940d63ea4bb1008088f663a6c97`

The file is 258 bytes and explicitly names `scripts/day10_statistical_analysis.py`, so it was updated when Ruff checked the newly created Day10 script. It was not cleaned or deleted. Day11 Ruff used `--no-cache` and did not change the file.

## Security Notes

- `agenticapi/execution/executor.py:75-79` uses prefix matching for loopback URLs; `http://127.0.0.1.evil.com` would pass. `assert_safe_base_url` in `agenticapi/security.py:79-84` is unused there.
- Full test suite, Ruff, Mypy, and secret scan passed; no credential-like strings were found.
- CI omits the `Makefile:17,19` `check` target that invokes the secret scan.
