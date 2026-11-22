import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DAY13 = ROOT / "artifacts/day13-corrected-execution"
OUT = ROOT / "artifacts/day14-integrity-reproducibility"

RUN_ROOTS = [
    DAY13 / "runs/day12_corrected_deterministic_shop_v2/runs/20261122T065202Z-day12_corrected_deterministic_shop_v2",
    DAY13 / "runs/day12_corrected_shop_v2/runs/20261122T065203Z-day12_corrected_shop_v2",
    DAY13 / "runs/day13-corrected-deterministic-deskops/runs/20261122T072438Z-day13-corrected-deterministic-deskops",
    OUT / "runs/day14-replicate-shop-v2/runs/20261122T073153Z-day14-replicate-shop-v2",
    OUT / "runs/day14-replicate-deskops/runs/20261122T073154Z-day14-replicate-deskops",
]
DETERMINISTIC_CONDITIONS = {"C1_schema", "C1R_randomized"}

checks = []
run_details = []
for run_root in RUN_ROOTS:
    meta = json.loads((run_root / "run.json").read_text())
    details = {
        "run_root": str(run_root.relative_to(ROOT)),
        "expected": len(meta.get("conditions", [])) * len(meta.get("seeds", [])),
        "observed": 0,
        "status_counts": {},
        "failed_checks": 0,
    }
    for condition in meta.get("conditions", []):
        for seed in meta.get("seeds", []):
            path = run_root / condition / f"seed-{seed}" / "condition_result.json"
            if not path.is_file():
                details["status_counts"]["MISSING"] = details["status_counts"].get("MISSING", 0) + 1
                checks.append(
                    {
                        "run_root": str(run_root.relative_to(ROOT)),
                        "condition": condition,
                        "seed": seed,
                        "check": "condition_result_exists",
                        "status": "MISSING",
                        "detail": "missing condition_result.json",
                    }
                )
                continue
            details["observed"] += 1
            data = json.loads(path.read_text())
            status = data.get("status", "")
            details["status_counts"][status] = details["status_counts"].get(status, 0) + 1
            base = {
                "run_root": str(run_root.relative_to(ROOT)),
                "condition": condition,
                "seed": seed,
            }
            if status == "COMPLETED":
                validations = [
                    (
                        "errors_empty",
                        not data.get("errors"),
                        str(data.get("errors") or []),
                    ),
                    (
                        "cases_generated_matches_budget",
                        data.get("cases_generated") == 7,
                        str(data.get("cases_generated")),
                    ),
                    (
                        "cases_valid_matches_generated",
                        data.get("cases_valid") == data.get("cases_generated"),
                        f"valid={data.get('cases_valid')} generated={data.get('cases_generated')}",
                    ),
                    (
                        "cases_executed_matches_valid",
                        data.get("cases_executed") == data.get("cases_valid"),
                        f"executed={data.get('cases_executed')} valid={data.get('cases_valid')}",
                    ),
                ]
                metrics = data.get("metrics", {}) or {}
                budget = metrics.get("case_budget", {}) or {}
                if condition in DETERMINISTIC_CONDITIONS:
                    validations.append(
                        (
                            "deterministic_llm_calls_zero",
                            data.get("llm_calls") == 0,
                            str(data.get("llm_calls")),
                        )
                    )
                validations.extend(
                    [
                        (
                            "base_cases_after_cap_seven",
                            budget.get("base_cases_after_cap") == 7,
                            str(budget.get("base_cases_after_cap")),
                        ),
                        (
                            "feedback_added_cases_zero",
                            budget.get("feedback_added_cases") == 0,
                            str(budget.get("feedback_added_cases")),
                        ),
                        (
                            "final_executable_cases_seven",
                            budget.get("final_executable_cases") == 7,
                            str(budget.get("final_executable_cases")),
                        ),
                        (
                            "ground_truth_recorded",
                            isinstance((metrics.get("ground_truth") or {}).get("unresolved_case_pairs"), int),
                            str((metrics.get("ground_truth") or {}).get("unresolved_case_pairs")),
                        ),
                    ]
                )
                for name, ok, detail in validations:
                    checks.append({**base, "check": name, "status": "PASS" if ok else "FAIL", "detail": detail})
                    if not ok:
                        details["failed_checks"] += 1
            elif status == "BLOCKED":
                checks.append(
                    {
                        **base,
                        "check": "blocked_has_error",
                        "status": "PASS" if data.get("errors") else "FAIL",
                        "detail": str(data.get("errors") or []),
                    }
                )
                checks.append(
                    {
                        **base,
                        "check": "blocked_executed_zero",
                        "status": "PASS" if data.get("cases_executed") == 0 else "FAIL",
                        "detail": str(data.get("cases_executed")),
                    }
                )
    run_details.append(details)

inventory = list(csv.DictReader((DAY13 / "day13_experiment_inventory.csv").read_text().splitlines()))
inventory_counts = {}
for row in inventory:
    inventory_counts[row["status"]] = inventory_counts.get(row["status"], 0) + 1

integrity_status = "PASS" if all(item["failed_checks"] == 0 for item in run_details) else "FAIL"
integrity = {
    "status": integrity_status,
    "run_details": run_details,
    "day13_inventory_status_counts": inventory_counts,
    "checks_total": len(checks),
    "checks_failed": sum(1 for item in checks if item["status"] == "FAIL"),
    "checks": checks,
}
(OUT / "day14_integrity_report.json").write_text(json.dumps(integrity, indent=2, sort_keys=True) + "\n")
with (OUT / "day14_integrity_checks.csv").open("w", newline="") as handle:
    writer = csv.DictWriter(handle, fieldnames=["run_root", "condition", "seed", "check", "status", "detail"])
    writer.writeheader()
    writer.writerows(checks)


def strip_timings(value):
    if isinstance(value, dict):
        return {key: strip_timings(item) for key, item in value.items() if key not in {"artifact_dir", "duration_seconds", "duration_ms", "latency_ms"}}
    if isinstance(value, list):
        return [strip_timings(item) for item in value]
    return value


def canonical(path):
    data = strip_timings(json.loads(path.read_text()))
    return json.dumps(data, sort_keys=True, separators=(",", ":"))


pairs = [
    (
        DAY13 / "runs/day12_corrected_deterministic_shop_v2/runs/20261122T065202Z-day12_corrected_deterministic_shop_v2",
        OUT / "runs/day14-replicate-shop-v2/runs/20261122T073153Z-day14-replicate-shop-v2",
    ),
    (
        DAY13 / "runs/day13-corrected-deterministic-deskops/runs/20261122T072438Z-day13-corrected-deterministic-deskops",
        OUT / "runs/day14-replicate-deskops/runs/20261122T073154Z-day14-replicate-deskops",
    ),
]
repro = []
for original, replicated in pairs:
    meta = json.loads((original / "run.json").read_text())
    for condition in meta.get("conditions", []):
        for seed in meta.get("seeds", []):
            rel = Path(condition) / f"seed-{seed}" / "condition_result.json"
            left = canonical(original / rel)
            right = canonical(replicated / rel)
            repro.append(
                {
                    "original_run": str(original.relative_to(ROOT)),
                    "replicated_run": str(replicated.relative_to(ROOT)),
                    "condition": condition,
                    "seed": seed,
                    "identical": left == right,
                    "original_sha256": __import__("hashlib").sha256(left.encode()).hexdigest(),
                    "replicated_sha256": __import__("hashlib").sha256(right.encode()).hexdigest(),
                }
            )
repro_payload = {
    "status": "PASS" if all(item["identical"] for item in repro) else "FAIL",
    "comparisons": len(repro),
    "identical": sum(1 for item in repro if item["identical"]),
    "different": sum(1 for item in repro if not item["identical"]),
    "excluded_fields": ["artifact_dir", "duration_seconds", "duration_ms", "latency_ms"],
    "details": repro,
}
(OUT / "day14_reproducibility_report.json").write_text(json.dumps(repro_payload, indent=2, sort_keys=True) + "\n")
print(
    json.dumps(
        {
            "integrity_status": integrity_status,
            "integrity_checks_failed": integrity["checks_failed"],
            "reproducibility_status": repro_payload["status"],
            "identical": repro_payload["identical"],
            "comparisons": repro_payload["comparisons"],
        },
        sort_keys=True,
    )
)
