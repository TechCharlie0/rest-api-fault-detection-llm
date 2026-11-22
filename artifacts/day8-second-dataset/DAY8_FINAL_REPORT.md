# Day 8 Final Report — Independent Second-Dataset Replication

Date: 2026-11-21

## 1. Objective and run identity

- Repeat the Day 7 equal-budget conditions on an independent OpenAPI 3 specification and compare descriptively against Day 6/Day 7.
- Canonical run dir: `artifacts/day8-second-dataset/runs/20261121T125027Z-day8-second-dataset`.
- Config: `configs/day8_second_dataset.json`.
- Dataset: `datasets/deskops_openapi3.json`.
- Dataset SHA-256: `7a8b3147f77a55962a84d6a2143a32d20909d15c06d65a40c3843705fface5b6`.
- Mock/domain: `deskops`.

## 2. Initial and final Git state

- Initial: HEAD `bd84d12c86149061cb88d1f1447b55cabcf2385d`, 62 porcelain entries (24 modified, 38 untracked), no deletions, branch `main...origin/main`.
- Final: HEAD `bd84d12c86149061cb88d1f1447b55cabcf2385d`, 73 porcelain entries (27 modified, 46 untracked), deletions=0, branch `## main...origin/main`.
- No commit, push, reset, stash, checkout, revert, deletion or overwrite of historical artifacts was performed.

## 3. Why the second dataset is independent

- `datasets/deskops_openapi3.json` is a DeskOps Facilities Repair API (sites, repair tickets, technicians, ticket history), not a renamed Shop fixture.
- Seven operations: `list_sites`, `list_tickets`, `get_ticket`, `create_ticket`, `cancel_ticket`, `list_technician_tickets`, `get_ticket_history`; bearer scheme `deskAuth` with dispatcher authorization.
- Shop v1/v2 were rejected because they share domain, semantics, path families, fields and mock implementation.
- The six `L01`-`L06` faults are a separate catalogue; Shop's 12 F-faults and tests remain unchanged.

## 4. Dataset and mock validation

- Focused `tests/test_deskops_alignment.py`: 13 tests covering spec identity, catalogue isolation, auth matrix, clean idempotency/cancel/read and all six injected fault signatures.
- Clean-run alignment: all seven operations execute; bearer-token matrix, cancel/read consistency and idempotency replay behave as declared.
- Path examples, `x-agenticapi-required-role`, and generic `idempotent_create` generation were added without changing Shop `/orders` behavior.
- See `artifacts/day8-second-dataset/VALIDATION.md` for the full fixture validation record.

## 5. Exact changed files

Modified existing files:

- `agenticapi/agents/generator.py`
- `agenticapi/agents/orchestrator.py`
- `agenticapi/evaluation/faults.py`
- `agenticapi/evaluation/fault_runner.py`
- `agenticapi/evaluation/metrics.py`
- `agenticapi/evaluation/runner.py`
- `agenticapi/models.py`
- `docs/research_design.md`
- `docs/research_validity_report.md`

New files:

- `agenticapi/evaluation/deskops_domain.py`
- `agenticapi/evaluation/domains.py`
- `agenticapi/mock_api/factory.py`
- `agenticapi/mock_api/deskops/__init__.py`
- `agenticapi/mock_api/deskops/ids.py`
- `agenticapi/mock_api/deskops/server.py`
- `agenticapi/mock_api/deskops/store.py`
- `configs/day8_second_dataset.json`
- `datasets/deskops_openapi3.json`
- `tests/test_deskops_alignment.py`
- `artifacts/day8-second-dataset/ (runs, analysis, CSVs, validation report, final report)`

External helper scripts (not repo changes): `/tmp/run_day8.py`, `/tmp/analyze_day8.py`, `/tmp/make_day8_report.py`, `/tmp/finalize_day8.py`.

## 6. Verification

- `python3 -m pytest -q`: 113 passed.
- `python3 -m ruff check agenticapi tests`: all checks passed.
- `python3 -m mypy agenticapi`: success, no issues in 55 source files.
- `python3 scripts/check_secrets.py`: no credential-like strings found.
- Local Ollama `qwen2.5:1.5b`; temperature 0; 1600s client timeout.
- 25 run dirs are preserved, including all aborted, BLOCKED and timed-out C8 attempts; only COMPLETED C8 results were merged into the canonical run.

## 7. Completion counts and run locations

- `C1_schema`: 10/10 COMPLETED; artifacts under `artifacts/day8-second-dataset/runs/20261121T125027Z-day8-second-dataset/C1_schema/seed-*`; statuses=['COMPLETED'].
- `C1R_randomized`: 10/10 COMPLETED; artifacts under `artifacts/day8-second-dataset/runs/20261121T125027Z-day8-second-dataset/C1R_randomized/seed-*`; statuses=['COMPLETED'].
- `C3_multi_llm`: 10/10 COMPLETED; artifacts under `artifacts/day8-second-dataset/runs/20261121T125027Z-day8-second-dataset/C3_multi_llm/seed-*`; statuses=['COMPLETED'].
- `C4_no_planner`: 10/10 COMPLETED; artifacts under `artifacts/day8-second-dataset/runs/20261121T125027Z-day8-second-dataset/C4_no_planner/seed-*`; statuses=['COMPLETED'].
- `C5_no_validator`: 10/10 COMPLETED; artifacts under `artifacts/day8-second-dataset/runs/20261121T125027Z-day8-second-dataset/C5_no_validator/seed-*`; statuses=['COMPLETED'].
- `D7_no_repair`: 10/10 COMPLETED; artifacts under `artifacts/day8-second-dataset/runs/20261121T125027Z-day8-second-dataset/D7_no_repair/seed-*`; statuses=['COMPLETED'].
- `D7_execution_feedback`: 10/10 COMPLETED; artifacts under `artifacts/day8-second-dataset/runs/20261121T125027Z-day8-second-dataset/D7_execution_feedback/seed-*`; statuses=['COMPLETED'].
- `C8_status_oracle`: 10/10 COMPLETED; artifacts under `artifacts/day8-second-dataset/runs/20261121T125027Z-day8-second-dataset/C8_status_oracle/seed-*`; statuses=['COMPLETED'].

## 8. Per-condition and per-seed results

| Condition | Gen | Valid | Exec | Ops | Clean pass | Detect | Detect w/opp | F1 | Runtime s | LLM calls |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `C1_schema` | 7.0 | 7.0 | 7.0 | 7.0 | 1.0 | 0.3333 | 0.6667 | 0.8 | 0.2911 | 0.0 |
| `C1R_randomized` | 7.0 | 7.0 | 7.0 | 7.0 | 1.0 | 0.3333 | 0.6667 | 0.8 | 0.1916 | 0.0 |
| `C3_multi_llm` | 7.0 | 7.0 | 7.0 | 7.0 | 0.8571 | 0.3333 | 0.6667 | 0.8 | 265.6347 | 3.0 |
| `C4_no_planner` | 7.0 | 7.0 | 7.0 | 7.0 | 1.0 | 0.3333 | 0.6667 | 0.8 | 153.6835 | 2.0 |
| `C5_no_validator` | 7.0 | 7.0 | 7.0 | 7.0 | 0.8571 | 0.3333 | 0.6667 | 0.8 | 346.4397 | 3.0 |
| `D7_no_repair` | 7.0 | 7.0 | 7.0 | 7.0 | 0.8571 | 0.3333 | 0.6667 | 0.8 | 402.1707 | 3.0 |
| `D7_execution_feedback` | 8.0 | 8.0 | 8.0 | 7.0 | 0.875 | 0.3333 | 0.6667 | 0.8 | 651.5819 | 5.0 |
| `C8_status_oracle` | 7.0 | 7.0 | 7.0 | 7.0 | 0.8571 | 0.1667 | 0.3333 | 0.5 | 1276.9321 | 3.0 |

Per-seed detail (pass / detect / detect-with-opportunity / ops / LLM calls):

| Condition | Seed | Status | Pass | Detect | Detect w/opp | Ops | F1 | Runtime s | LLM calls |
|---|---:|---|---:|---:|---:|---:|---:|---:|---:|
| `C1_schema` | 1 | COMPLETED | 1.0 | 0.3333333333333333 | 0.6666666666666666 | 7 | 0.8 | 0.3721611090004444 | 0 |
| `C1_schema` | 2 | COMPLETED | 1.0 | 0.3333333333333333 | 0.6666666666666666 | 7 | 0.8 | 0.5763575299934018 | 0 |
| `C1_schema` | 3 | COMPLETED | 1.0 | 0.3333333333333333 | 0.6666666666666666 | 7 | 0.8 | 0.4497145549976267 | 0 |
| `C1_schema` | 4 | COMPLETED | 1.0 | 0.3333333333333333 | 0.6666666666666666 | 7 | 0.8 | 0.2317585689961561 | 0 |
| `C1_schema` | 5 | COMPLETED | 1.0 | 0.3333333333333333 | 0.6666666666666666 | 7 | 0.8 | 0.2993538119990262 | 0 |
| `C1_schema` | 6 | COMPLETED | 1.0 | 0.3333333333333333 | 0.6666666666666666 | 7 | 0.8 | 0.23303442900214577 | 0 |
| `C1_schema` | 7 | COMPLETED | 1.0 | 0.3333333333333333 | 0.6666666666666666 | 7 | 0.8 | 0.18729184800031362 | 0 |
| `C1_schema` | 8 | COMPLETED | 1.0 | 0.3333333333333333 | 0.6666666666666666 | 7 | 0.8 | 0.18822730300598778 | 0 |
| `C1_schema` | 9 | COMPLETED | 1.0 | 0.3333333333333333 | 0.6666666666666666 | 7 | 0.8 | 0.1844458389969077 | 0 |
| `C1_schema` | 10 | COMPLETED | 1.0 | 0.3333333333333333 | 0.6666666666666666 | 7 | 0.8 | 0.18857969899545424 | 0 |
| `C1R_randomized` | 1 | COMPLETED | 1.0 | 0.3333333333333333 | 0.6666666666666666 | 7 | 0.8 | 0.18331410700193373 | 0 |
| `C1R_randomized` | 2 | COMPLETED | 1.0 | 0.3333333333333333 | 0.6666666666666666 | 7 | 0.8 | 0.19225052899855655 | 0 |
| `C1R_randomized` | 3 | COMPLETED | 1.0 | 0.3333333333333333 | 0.6666666666666666 | 7 | 0.8 | 0.18328510300489143 | 0 |
| `C1R_randomized` | 4 | COMPLETED | 1.0 | 0.3333333333333333 | 0.6666666666666666 | 7 | 0.8 | 0.1847487720006029 | 0 |
| `C1R_randomized` | 5 | COMPLETED | 1.0 | 0.3333333333333333 | 0.6666666666666666 | 7 | 0.8 | 0.21116540000366513 | 0 |
| `C1R_randomized` | 6 | COMPLETED | 1.0 | 0.3333333333333333 | 0.6666666666666666 | 7 | 0.8 | 0.18749592400126858 | 0 |
| `C1R_randomized` | 7 | COMPLETED | 1.0 | 0.3333333333333333 | 0.6666666666666666 | 7 | 0.8 | 0.18504951600334607 | 0 |
| `C1R_randomized` | 8 | COMPLETED | 1.0 | 0.3333333333333333 | 0.6666666666666666 | 7 | 0.8 | 0.18823610800609458 | 0 |
| `C1R_randomized` | 9 | COMPLETED | 1.0 | 0.3333333333333333 | 0.6666666666666666 | 7 | 0.8 | 0.20749788000102853 | 0 |
| `C1R_randomized` | 10 | COMPLETED | 1.0 | 0.3333333333333333 | 0.6666666666666666 | 7 | 0.8 | 0.1926159889990231 | 0 |
| `C3_multi_llm` | 1 | COMPLETED | 0.8571428571428571 | 0.3333333333333333 | 0.6666666666666666 | 7 | 0.8 | 326.80250325100496 | 3 |
| `C3_multi_llm` | 2 | COMPLETED | 0.8571428571428571 | 0.3333333333333333 | 0.6666666666666666 | 7 | 0.8 | 254.3959671670018 | 3 |
| `C3_multi_llm` | 3 | COMPLETED | 0.8571428571428571 | 0.3333333333333333 | 0.6666666666666666 | 7 | 0.8 | 256.26544539099996 | 3 |
| `C3_multi_llm` | 4 | COMPLETED | 0.8571428571428571 | 0.3333333333333333 | 0.6666666666666666 | 7 | 0.8 | 263.4622427419963 | 3 |
| `C3_multi_llm` | 5 | COMPLETED | 0.8571428571428571 | 0.3333333333333333 | 0.6666666666666666 | 7 | 0.8 | 258.45583532199817 | 3 |
| `C3_multi_llm` | 6 | COMPLETED | 0.8571428571428571 | 0.3333333333333333 | 0.6666666666666666 | 7 | 0.8 | 259.04099997799494 | 3 |
| `C3_multi_llm` | 7 | COMPLETED | 0.8571428571428571 | 0.3333333333333333 | 0.6666666666666666 | 7 | 0.8 | 262.9343463709956 | 3 |
| `C3_multi_llm` | 8 | COMPLETED | 0.8571428571428571 | 0.3333333333333333 | 0.6666666666666666 | 7 | 0.8 | 258.73314719700284 | 3 |
| `C3_multi_llm` | 9 | COMPLETED | 0.8571428571428571 | 0.3333333333333333 | 0.6666666666666666 | 7 | 0.8 | 258.3995699950028 | 3 |
| `C3_multi_llm` | 10 | COMPLETED | 0.8571428571428571 | 0.3333333333333333 | 0.6666666666666666 | 7 | 0.8 | 257.85702895899885 | 3 |
| `C4_no_planner` | 1 | COMPLETED | 1.0 | 0.3333333333333333 | 0.6666666666666666 | 7 | 0.8 | 247.88777961500455 | 2 |
| `C4_no_planner` | 2 | COMPLETED | 1.0 | 0.3333333333333333 | 0.6666666666666666 | 7 | 0.8 | 148.50765349200083 | 2 |
| `C4_no_planner` | 3 | COMPLETED | 1.0 | 0.3333333333333333 | 0.6666666666666666 | 7 | 0.8 | 144.77017159800016 | 2 |
| `C4_no_planner` | 4 | COMPLETED | 1.0 | 0.3333333333333333 | 0.6666666666666666 | 7 | 0.8 | 142.43485123100254 | 2 |
| `C4_no_planner` | 5 | COMPLETED | 1.0 | 0.3333333333333333 | 0.6666666666666666 | 7 | 0.8 | 141.57273207099934 | 2 |
| `C4_no_planner` | 6 | COMPLETED | 1.0 | 0.3333333333333333 | 0.6666666666666666 | 7 | 0.8 | 141.34387872499792 | 2 |
| `C4_no_planner` | 7 | COMPLETED | 1.0 | 0.3333333333333333 | 0.6666666666666666 | 7 | 0.8 | 143.4282574300014 | 2 |
| `C4_no_planner` | 8 | COMPLETED | 1.0 | 0.3333333333333333 | 0.6666666666666666 | 7 | 0.8 | 142.7896766260019 | 2 |
| `C4_no_planner` | 9 | COMPLETED | 1.0 | 0.3333333333333333 | 0.6666666666666666 | 7 | 0.8 | 141.68118150000373 | 2 |
| `C4_no_planner` | 10 | COMPLETED | 1.0 | 0.3333333333333333 | 0.6666666666666666 | 7 | 0.8 | 142.41872851199878 | 2 |
| `C5_no_validator` | 1 | COMPLETED | 0.8571428571428571 | 0.3333333333333333 | 0.6666666666666666 | 7 | 0.8 | 246.33108426899707 | 3 |
| `C5_no_validator` | 2 | COMPLETED | 0.8571428571428571 | 0.3333333333333333 | 0.6666666666666666 | 7 | 0.8 | 294.8930652499985 | 3 |
| `C5_no_validator` | 3 | COMPLETED | 0.8571428571428571 | 0.3333333333333333 | 0.6666666666666666 | 7 | 0.8 | 312.57824105599866 | 3 |
| `C5_no_validator` | 4 | COMPLETED | 0.8571428571428571 | 0.3333333333333333 | 0.6666666666666666 | 7 | 0.8 | 319.9075164869937 | 3 |
| `C5_no_validator` | 5 | COMPLETED | 0.8571428571428571 | 0.3333333333333333 | 0.6666666666666666 | 7 | 0.8 | 328.19726208099746 | 3 |
| `C5_no_validator` | 6 | COMPLETED | 0.8571428571428571 | 0.3333333333333333 | 0.6666666666666666 | 7 | 0.8 | 327.3481609099981 | 3 |
| `C5_no_validator` | 7 | COMPLETED | 0.8571428571428571 | 0.3333333333333333 | 0.6666666666666666 | 7 | 0.8 | 329.40906045000156 | 3 |
| `C5_no_validator` | 8 | COMPLETED | 0.8571428571428571 | 0.3333333333333333 | 0.6666666666666666 | 7 | 0.8 | 442.38948732100107 | 3 |
| `C5_no_validator` | 9 | COMPLETED | 0.8571428571428571 | 0.3333333333333333 | 0.6666666666666666 | 7 | 0.8 | 468.1095403279978 | 3 |
| `C5_no_validator` | 10 | COMPLETED | 0.8571428571428571 | 0.3333333333333333 | 0.6666666666666666 | 7 | 0.8 | 395.23339671400026 | 3 |
| `D7_no_repair` | 1 | COMPLETED | 0.8571428571428571 | 0.3333333333333333 | 0.6666666666666666 | 7 | 0.8 | 343.2110433619964 | 3 |
| `D7_no_repair` | 2 | COMPLETED | 0.8571428571428571 | 0.3333333333333333 | 0.6666666666666666 | 7 | 0.8 | 349.99450724399503 | 3 |
| `D7_no_repair` | 3 | COMPLETED | 0.8571428571428571 | 0.3333333333333333 | 0.6666666666666666 | 7 | 0.8 | 362.80736886199884 | 3 |
| `D7_no_repair` | 4 | COMPLETED | 0.8571428571428571 | 0.3333333333333333 | 0.6666666666666666 | 7 | 0.8 | 363.1616675230034 | 3 |
| `D7_no_repair` | 5 | COMPLETED | 0.8571428571428571 | 0.3333333333333333 | 0.6666666666666666 | 7 | 0.8 | 446.22502967799664 | 3 |
| `D7_no_repair` | 6 | COMPLETED | 0.8571428571428571 | 0.3333333333333333 | 0.6666666666666666 | 7 | 0.8 | 493.00315281400253 | 3 |
| `D7_no_repair` | 7 | COMPLETED | 0.8571428571428571 | 0.3333333333333333 | 0.6666666666666666 | 7 | 0.8 | 444.39897015500173 | 3 |
| `D7_no_repair` | 8 | COMPLETED | 0.8571428571428571 | 0.3333333333333333 | 0.6666666666666666 | 7 | 0.8 | 365.06648119099555 | 3 |
| `D7_no_repair` | 9 | COMPLETED | 0.8571428571428571 | 0.3333333333333333 | 0.6666666666666666 | 7 | 0.8 | 385.032697593997 | 3 |
| `D7_no_repair` | 10 | COMPLETED | 0.8571428571428571 | 0.3333333333333333 | 0.6666666666666666 | 7 | 0.8 | 468.806327049002 | 3 |
| `D7_execution_feedback` | 1 | COMPLETED | 0.875 | 0.3333333333333333 | 0.6666666666666666 | 7 | 0.8 | 883.1225920869983 | 5 |
| `D7_execution_feedback` | 2 | COMPLETED | 0.875 | 0.3333333333333333 | 0.6666666666666666 | 7 | 0.8 | 785.1479898879988 | 5 |
| `D7_execution_feedback` | 3 | COMPLETED | 0.875 | 0.3333333333333333 | 0.6666666666666666 | 7 | 0.8 | 684.5646808269958 | 5 |
| `D7_execution_feedback` | 4 | COMPLETED | 0.875 | 0.3333333333333333 | 0.6666666666666666 | 7 | 0.8 | 616.0079349459993 | 5 |
| `D7_execution_feedback` | 5 | COMPLETED | 0.875 | 0.3333333333333333 | 0.6666666666666666 | 7 | 0.8 | 589.6659862439992 | 5 |
| `D7_execution_feedback` | 6 | COMPLETED | 0.875 | 0.3333333333333333 | 0.6666666666666666 | 7 | 0.8 | 551.7464384569976 | 5 |
| `D7_execution_feedback` | 7 | COMPLETED | 0.875 | 0.3333333333333333 | 0.6666666666666666 | 7 | 0.8 | 507.8730978320018 | 5 |
| `D7_execution_feedback` | 8 | COMPLETED | 0.875 | 0.3333333333333333 | 0.6666666666666666 | 7 | 0.8 | 512.4230327909972 | 5 |
| `D7_execution_feedback` | 9 | COMPLETED | 0.875 | 0.3333333333333333 | 0.6666666666666666 | 7 | 0.8 | 611.4145749429954 | 5 |
| `D7_execution_feedback` | 10 | COMPLETED | 0.875 | 0.3333333333333333 | 0.6666666666666666 | 7 | 0.8 | 773.8527855940047 | 5 |
| `C8_status_oracle` | 1 | COMPLETED | 0.8571428571428571 | 0.16666666666666666 | 0.3333333333333333 | 7 | 0.5 | 647.7383531489904 | 3 |
| `C8_status_oracle` | 2 | COMPLETED | 0.8571428571428571 | 0.16666666666666666 | 0.3333333333333333 | 7 | 0.5 | 2129.261990287996 | 3 |
| `C8_status_oracle` | 3 | COMPLETED | 0.8571428571428571 | 0.16666666666666666 | 0.3333333333333333 | 7 | 0.5 | 1194.584234933005 | 3 |
| `C8_status_oracle` | 4 | COMPLETED | 0.8571428571428571 | 0.16666666666666666 | 0.3333333333333333 | 7 | 0.5 | 2327.1484417280008 | 3 |
| `C8_status_oracle` | 5 | COMPLETED | 0.8571428571428571 | 0.16666666666666666 | 0.3333333333333333 | 7 | 0.5 | 433.121514835002 | 3 |
| `C8_status_oracle` | 6 | COMPLETED | 0.8571428571428571 | 0.16666666666666666 | 0.3333333333333333 | 7 | 0.5 | 1924.1506411419978 | 3 |
| `C8_status_oracle` | 7 | COMPLETED | 0.8571428571428571 | 0.16666666666666666 | 0.3333333333333333 | 7 | 0.5 | 620.195967733991 | 3 |
| `C8_status_oracle` | 8 | COMPLETED | 0.8571428571428571 | 0.16666666666666666 | 0.3333333333333333 | 7 | 0.5 | 1442.2782579970008 | 3 |
| `C8_status_oracle` | 9 | COMPLETED | 0.8571428571428571 | 0.16666666666666666 | 0.3333333333333333 | 7 | 0.5 | 1690.492149316 | 3 |
| `C8_status_oracle` | 10 | COMPLETED | 0.8571428571428571 | 0.16666666666666666 | 0.3333333333333333 | 7 | 0.5 | 360.349848037 | 3 |

Deltas versus the C3 baseline mean:

| Condition | Δ pass | Δ detect | Δ detect w/opp | Δ F1 | Δ ops | Δ runtime | Δ LLM calls |
|---|---:|---:|---:|---:|---:|---:|---:|
| `C1_schema` | 0.1429 | 0.0 | 0.0 | 0.0 | 0.0 | -265.3436 | -3.0 |
| `C1R_randomized` | 0.1429 | 0.0 | 0.0 | 0.0 | 0.0 | -265.4431 | -3.0 |
| `C4_no_planner` | 0.1429 | 0.0 | 0.0 | 0.0 | 0.0 | -111.9512 | -1.0 |
| `C5_no_validator` | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 80.805 | 0.0 |
| `D7_no_repair` | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 136.536 | 0.0 |
| `D7_execution_feedback` | 0.0179 | 0.0 | 0.0 | 0.0 | 0.0 | 385.9472 | 2.0 |
| `C8_status_oracle` | 0.0 | -0.1666 | -0.3334 | -0.3 | 0.0 | 1011.2974 | 0.0 |

## 9. Fault opportunity denominators

| Condition | Applicable | No-opportunity (mean) | Detected (mean) | Denominator | Denominator w/opp | Observed no-opportunity sets |
|---|---:|---:|---:|---:|---:|---|
| `C1_schema` | 6.0 | 3.0 | 2.0 | 6.0 | 3.0 | L03,L05,L06; L03,L05,L06; L03,L05,L06; L03,L05,L06; L03,L05,L06; L03,L05,L06; L03,L05,L06; L03,L05,L06; L03,L05,L06; L03,L05,L06 |
| `C1R_randomized` | 6.0 | 3.0 | 2.0 | 6.0 | 3.0 | L03,L05,L06; L03,L05,L06; L03,L05,L06; L03,L05,L06; L03,L05,L06; L03,L05,L06; L03,L05,L06; L03,L05,L06; L03,L05,L06; L03,L05,L06 |
| `C3_multi_llm` | 6.0 | 3.0 | 2.0 | 6.0 | 3.0 | L03,L05,L06; L03,L05,L06; L03,L05,L06; L03,L05,L06; L03,L05,L06; L03,L05,L06; L03,L05,L06; L03,L05,L06; L03,L05,L06; L03,L05,L06 |
| `C4_no_planner` | 6.0 | 3.0 | 2.0 | 6.0 | 3.0 | L03,L05,L06; L03,L05,L06; L03,L05,L06; L03,L05,L06; L03,L05,L06; L03,L05,L06; L03,L05,L06; L03,L05,L06; L03,L05,L06; L03,L05,L06 |
| `C5_no_validator` | 6.0 | 3.0 | 2.0 | 6.0 | 3.0 | L03,L05,L06; L03,L05,L06; L03,L05,L06; L03,L05,L06; L03,L05,L06; L03,L05,L06; L03,L05,L06; L03,L05,L06; L03,L05,L06; L03,L05,L06 |
| `D7_no_repair` | 6.0 | 3.0 | 2.0 | 6.0 | 3.0 | L03,L05,L06; L03,L05,L06; L03,L05,L06; L03,L05,L06; L03,L05,L06; L03,L05,L06; L03,L05,L06; L03,L05,L06; L03,L05,L06; L03,L05,L06 |
| `D7_execution_feedback` | 6.0 | 3.0 | 2.0 | 6.0 | 3.0 | L03,L05,L06; L03,L05,L06; L03,L05,L06; L03,L05,L06; L03,L05,L06; L03,L05,L06; L03,L05,L06; L03,L05,L06; L03,L05,L06; L03,L05,L06 |
| `C8_status_oracle` | 6.0 | 3.0 | 1.0 | 6.0 | 3.0 | L03,L05,L06; L03,L05,L06; L03,L05,L06; L03,L05,L06; L03,L05,L06; L03,L05,L06; L03,L05,L06; L03,L05,L06; L03,L05,L06; L03,L05,L06 |

## 10. Cross-dataset comparison (Day 6 / Day 7 / Day 8)

| Condition | Dataset | Pass | Detect | Detect w/opp | F1 | Runtime s | LLM calls |
|---|---|---:|---:|---:|---:|---:|---:|
| `C1_schema` | Day 6 Shop v1 | 1.0000 | 0.1667 | 1.0000 | 1.0000 | 0.2725 | 0.0000 |
| `C1_schema` | Day 8 DeskOps | 1.0000 | 0.3333 | 0.6667 | 0.8000 | 0.2911 | 0.0000 |
| `C1R_randomized` | Day 6 Shop v1 | 0.9143 | 0.1667 | 1.0000 | 1.0000 | 0.2096 | 0.0000 |
| `C1R_randomized` | Day 8 DeskOps | 1.0000 | 0.3333 | 0.6667 | 0.8000 | 0.1916 | 0.0000 |
| `C3_multi_llm` | Day 6 Shop v1 | 1.0000 | 0.0000 | 0.0000 | 0.0000 | 248.9787 | 4.0000 |
| `C3_multi_llm` | Day 7 Shop v2 | 1.0000 | 0.0000 | 0.0000 | 0.0000 | 334.7640 | 4.0000 |
| `C3_multi_llm` | Day 8 DeskOps | 0.8571 | 0.3333 | 0.6667 | 0.8000 | 265.6347 | 3.0000 |
| `C4_no_planner` | Day 7 Shop v2 | 0.7000 | 0.1500 | 0.9000 | 0.9000 | 137.0943 | 2.0000 |
| `C4_no_planner` | Day 8 DeskOps | 1.0000 | 0.3333 | 0.6667 | 0.8000 | 153.6835 | 2.0000 |
| `C5_no_validator` | Day 7 Shop v2 | 0.5714 | 0.0000 | 0.0000 | 0.0000 | 296.5839 | 4.0000 |
| `C5_no_validator` | Day 8 DeskOps | 0.8571 | 0.3333 | 0.6667 | 0.8000 | 346.4397 | 3.0000 |
| `D7_no_repair` | Day 7 Shop v2 | 1.0000 | 0.0000 | 0.0000 | 0.0000 | 207.7535 | 3.0000 |
| `D7_no_repair` | Day 8 DeskOps | 0.8571 | 0.3333 | 0.6667 | 0.8000 | 402.1707 | 3.0000 |
| `D7_execution_feedback` | Day 7 Shop v2 | 1.0000 | 0.0000 | 0.0000 | 0.0000 | 271.7728 | 4.0000 |
| `D7_execution_feedback` | Day 8 DeskOps | 0.8750 | 0.3333 | 0.6667 | 0.8000 | 651.5819 | 5.0000 |
| `C8_status_oracle` | Day 7 Shop v2 | 1.0000 | 0.0000 | 0.0000 | 0.0000 | 301.1487 | 4.0000 |
| `C8_status_oracle` | Day 8 DeskOps | 0.8571 | 0.1667 | 0.3333 | 0.5000 | 1276.9321 | 3.0000 |

Interpretation: differences are descriptive. The datasets differ in domain, schema, authorization rules, fault catalogue and mock state; absolute rates cannot be attributed to one variable.

## 11. Dataset and artifact hash verification

- `datasets/shop_openapi3.json`: `4a1d500a6203521748be0972bd78505bcd4483fb252c475f0c583e386941f74b` (MATCH).
- `datasets/shop_openapi3_v2.json`: `cb105d2b393f062153910b6b97e003e9fa45f47ec205ecab31a9b79917fc3f9b` (MATCH).
- `datasets/deskops_openapi3.json`: `7a8b3147f77a55962a84d6a2143a32d20909d15c06d65a40c3843705fface5b6` (new dataset).
- `artifacts/day4`: `9d3cc81da5440a7640f2270c901492e2abec76572eb8544e5b18c6adc6ae0cdb` (MATCH).
- `artifacts/day4-1-v2-aligned`: `6070ab58a9eeed599672e1a384e9148b85ba0cfd756131b5499e319c8beda090` (MATCH).
- `artifacts/day4-2-v2-aligned`: `8ae15a4e8c24dc47cb9d29c3ea8d4bd6c3c8fffa8c581f27267192fe30ade9de` (MATCH).
- `artifacts/day5-seed-study`: `d8d410b9871b29899146c3ea39b374e1ce8b3705d4501863f1d05d05ee06dc5c` (MATCH).
- `artifacts/day6-equal-budget`: `1b0067dbfabfc933aef897fa0ac48631b05ddb14dd2be82dbb05b4baf05e70c3` (MATCH).
- `artifacts/runs`: `c656bf5a40e6e4a817d014a8af23ae7df1e4f3b9f22df7413baba2890486e993` (MATCH).
- `artifacts/oracle-audit`: `be3579fb065f04ea5df163c6ef8c88ef3c9d3020f66aee78f0ef1ad6c40f915e` (MATCH).
- `artifacts/day7-ablation/runs/20261121T065022Z-day7-ablation`: `d8a116024762bab506552c8bea93dc3f60b6caac96bf390092b6e5c6657c6de5` (MATCH).
- `artifacts/day8-second-dataset/runs/20261121T125027Z-day8-second-dataset`: `ff6cc103b7c4faae45866af196b32c4cd972997866b79e86332c116682391e4f` (new; Day 8 canonical run).

## 12. Limitations and unresolved issues

- Ten seeds are repeated stochastic runs of one synthetic specification, not independent datasets; no significance test is claimed.
- The local `qwen2.5:1.5b` model is nondeterministic and CPU-only timings are not a normalized benchmark comparison.
- DeskOps fault mix differs from Shop; auth/authz/state/idempotency faults may have no opportunity under the seven-case one-per-operation budget and are reported in denominators, not counted as misses.
- Deterministic C1/C1R mostly generate functional cases under the seven-case ceiling, so their fault-detection rates are not directly comparable with full-budget Day 4/5 results.
- Ground-truth helpers are domain-specific and spec-coupled; they verify observable fault signatures, not human-authored expectations.
- Multiple C8 attempts were BLOCKED or timed out under local Ollama contention; those dirs were preserved and only COMPLETED results were merged.

## 13. Recommended next step

Run a third independently authored API with faults designed for the equal-budget stimulus set, or raise the per-operation budget so every fault has an execution opportunity; then report confidence intervals over more seeds.
