import csv
import hashlib
import json
import sys
from pathlib import Path

ARTIFACT_DIR = Path(__file__).resolve().parent
ROOT = ARTIFACT_DIR.parents[1]
sys.path.insert(0, str(ROOT))

from agenticapi.evaluation.conditions import condition_by_id
from agenticapi.evaluation.runner import load_experiment_config


EXPECTED_SPEC = {
    "shop": "datasets/shop_openapi3_v2.json",
    "deskops": "datasets/deskops_openapi3.json",
}
EXCLUDED = {"C6_no_execution_feedback", "C7_no_repair"}
GROUP = {
    "C1_schema": "deterministic_generation",
    "C1R_randomized": "deterministic_generation",
    "C3_multi_llm": "llm_baseline_vs_single_variable_ablations",
    "C4_no_planner": "llm_baseline_vs_single_variable_ablations",
    "C5_no_validator": "llm_baseline_vs_single_variable_ablations",
    "D7_no_repair": "llm_baseline_vs_single_variable_ablations",
    "D7_execution_feedback": "llm_baseline_vs_single_variable_ablations",
    "C8_status_oracle": "measurement_ablation",
}


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


results = []
matrix = []
config_rows = []

for path in sorted(ARTIFACT_DIR.glob("day12_corrected_*.json")):
    config = load_experiment_config(path)
    errors = []
    if EXPECTED_SPEC.get(config.mock_server) != config.spec_path:
        errors.append("dataset and mock_server pairing is not the approved corrected pair")
    if config.max_cases_total != 7 or config.max_cases_per_operation != 1:
        errors.append("base budget must be 7 total and 1 per operation")
    if config.max_cost_usd != 0.0:
        errors.append("max_cost_usd must be 0.0")
    if config.allow_llm_fallback:
        errors.append("LLM fallback must be disabled")
    if len(config.seeds) != len(set(config.seeds)) or any(seed < 1 for seed in config.seeds):
        errors.append("seeds must be unique positive integers")
    excluded = sorted(set(config.conditions) & EXCLUDED)
    if excluded:
        errors.append("excluded invalid conditions present: " + ", ".join(excluded))
    resolved = []
    for condition_id in config.conditions:
        try:
            condition = condition_by_id(condition_id)
        except KeyError:
            errors.append("unknown condition: " + condition_id)
            continue
        resolved.append(condition_id)
        if condition.use_llm and config.llm_provider != "ollama":
            errors.append("LLM condition requires local ollama provider: " + condition_id)
        for seed in config.seeds:
            matrix.append(
                {
                    "config": path.name,
                    "dataset": config.spec_path,
                    "mock_server": config.mock_server,
                    "condition": condition_id,
                    "seed": seed,
                    "base_budget": config.max_cases_total,
                    "per_operation_budget": config.max_cases_per_operation,
                    "comparable_group": GROUP.get(condition_id, "unassigned"),
                    "llm_required": str(condition.use_llm).lower(),
                    "feedback_policy": "separately accounted",
                }
            )
    config_rows.append({"config": path.name, "sha256": sha256(path), "status": "pass" if not errors else "fail"})
    results.append(
        {
            "config": path.name,
            "sha256": sha256(path),
            "name": config.name,
            "conditions": resolved,
            "seeds": config.seeds,
            "dataset": config.spec_path,
            "mock_server": config.mock_server,
            "max_cases_total": config.max_cases_total,
            "max_cases_per_operation": config.max_cases_per_operation,
            "llm_provider": config.llm_provider,
            "llm_model": config.llm_model,
            "errors": errors,
            "status": "pass" if not errors else "fail",
        }
    )

overall = "pass" if all(item["status"] == "pass" for item in results) and results else "fail"
payload = {
    "design_id": "day12-corrected-evaluation-v1",
    "status": overall,
    "config_count": len(results),
    "matrix_rows": len(matrix),
    "results": results,
}
(ARTIFACT_DIR / "validation_results.json").write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n")

with (ARTIFACT_DIR / "experiment_matrix.csv").open("w", newline="") as handle:
    writer = csv.DictWriter(handle, fieldnames=list(matrix[0]))
    writer.writeheader()
    writer.writerows(matrix)

with (ARTIFACT_DIR / "config_hashes.csv").open("w", newline="") as handle:
    writer = csv.DictWriter(handle, fieldnames=["config", "sha256", "status"])
    writer.writeheader()
    writer.writerows(config_rows)

print(json.dumps({"status": overall, "config_count": len(results), "matrix_rows": len(matrix)}, sort_keys=True))
if overall != "pass":
    raise SystemExit(1)
