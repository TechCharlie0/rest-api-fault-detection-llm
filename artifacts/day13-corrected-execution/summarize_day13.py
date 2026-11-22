import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "artifacts/day13-corrected-execution"
RUNS = OUT / "runs"

inventory = []
run_summaries = []

for run_root in sorted(p for p in RUNS.glob("*/runs/*") if p.is_dir()):
    run_json = run_root / "run.json"
    if not run_json.is_file():
        continue
    run_meta = json.loads(run_json.read_text())
    conditions = run_meta.get("conditions", [])
    seeds = run_meta.get("seeds", [])
    observed = {}
    for result_path in sorted(run_root.glob("*/seed-*/condition_result.json")):
        condition = result_path.parent.parent.name
        seed = int(result_path.parent.name.split("-")[1])
        data = json.loads(result_path.read_text())
        budget = data.get("metrics", {}).get("case_budget", {}) or {}
        gt = data.get("metrics", {}).get("ground_truth", {}) or {}
        observed[(condition, seed)] = {
            "run_root": str(run_root.relative_to(ROOT)),
            "config_label": run_root.name,
            "condition": condition,
            "seed": seed,
            "status": data.get("status", ""),
            "cases_generated": data.get("cases_generated", 0),
            "cases_executed": data.get("cases_executed", 0),
            "llm_calls": data.get("llm_calls", 0),
            "duration_seconds": round(data.get("duration_seconds", 0.0), 3),
            "error_count": len(data.get("errors") or []),
            "first_error": (data.get("errors") or [""])[0],
            "base_cases_after_cap": budget.get("base_cases_after_cap", ""),
            "feedback_added_cases": budget.get("feedback_added_cases", ""),
            "feedback_executed_cases": budget.get("feedback_executed_cases", ""),
            "final_executable_cases": budget.get("final_executable_cases", ""),
            "ground_truth_unresolved_cases": gt.get("unresolved_case_pairs", ""),
            "ground_truth_unresolved_faults": gt.get("unresolved_fault_count", ""),
        }
    missing = []
    for condition in conditions:
        for seed in seeds:
            key = (condition, seed)
            if key not in observed:
                missing.append({"condition": condition, "seed": seed})
                row = {name: "" for name in observed[next(iter(observed))]} if observed else {}
                row.update(
                    {
                        "run_root": str(run_root.relative_to(ROOT)),
                        "config_label": run_root.name,
                        "condition": condition,
                        "seed": seed,
                        "status": "MISSING",
                        "error_count": 0,
                        "first_error": "",
                    }
                )
                inventory.append(row)
    inventory.extend(observed.values())
    statuses = {}
    for row in observed.values():
        statuses[row["status"]] = statuses.get(row["status"], 0) + 1
    complete = len(observed) == len(conditions) * len(seeds) and set(statuses) <= {"COMPLETED"}
    run_summaries.append(
        {
            "run_root": str(run_root.relative_to(ROOT)),
            "expected_condition_seeds": len(conditions) * len(seeds),
            "observed_condition_seeds": len(observed),
            "missing_condition_seeds": missing,
            "status_counts": statuses,
            "state": "complete" if complete else "partial",
        }
    )

fieldnames = [
    "run_root",
    "config_label",
    "condition",
    "seed",
    "status",
    "cases_generated",
    "cases_executed",
    "llm_calls",
    "duration_seconds",
    "error_count",
    "first_error",
    "base_cases_after_cap",
    "feedback_added_cases",
    "feedback_executed_cases",
    "final_executable_cases",
    "ground_truth_unresolved_cases",
    "ground_truth_unresolved_faults",
]
with (OUT / "day13_experiment_inventory.csv").open("w", newline="") as handle:
    writer = csv.DictWriter(handle, fieldnames=fieldnames)
    writer.writeheader()
    for row in inventory:
        writer.writerow({name: row.get(name, "") for name in fieldnames})

payload = {
    "run_count": len(run_summaries),
    "observed_condition_seed_rows": sum(item["observed_condition_seeds"] for item in run_summaries),
    "missing_condition_seed_rows": sum(len(item["missing_condition_seeds"]) for item in run_summaries),
    "runs": run_summaries,
}
(OUT / "day13_run_summary.json").write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n")
print(json.dumps({key: payload[key] for key in ("run_count", "observed_condition_seed_rows", "missing_condition_seed_rows")}, sort_keys=True))
