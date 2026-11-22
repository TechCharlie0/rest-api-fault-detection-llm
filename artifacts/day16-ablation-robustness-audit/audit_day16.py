import csv
import json
import statistics
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DAY12 = ROOT / "artifacts/day12-corrected-evaluation-design"
DAY13 = ROOT / "artifacts/day13-corrected-execution"
DAY15 = ROOT / "artifacts/day15-comparative-analysis"
OUT = ROOT / "artifacts/day16-ablation-robustness-audit"

SHOP_DET = DAY13 / "runs/day12_corrected_deterministic_shop_v2/runs/20261122T065202Z-day12_corrected_deterministic_shop_v2"
SHOP_PARTIAL = DAY13 / "runs/day12_corrected_shop_v2/runs/20261122T065203Z-day12_corrected_shop_v2"
DESK_DET = DAY13 / "runs/day13-corrected-deterministic-deskops/runs/20261122T072438Z-day13-corrected-deterministic-deskops"
DETERMINISTIC = {"C1_schema", "C1R_randomized"}
SEEDS = [1, 2, 3]

manifest = json.loads((DAY12 / "day12_run_manifest.json").read_text())
group_conditions = {item["group"]: item["conditions"] for item in manifest["comparable_groups"]}
group_question = {item["group"]: item["question"] for item in manifest["comparable_groups"]}
ALL_SHOP = group_conditions["cross_domain_robustness"]


def result_path(domain, condition, seed):
    if domain == "shop_v2":
        base = SHOP_DET if condition in DETERMINISTIC else SHOP_PARTIAL
    else:
        base = DESK_DET if condition in DETERMINISTIC else None
    if base is None:
        return None
    return base / condition / f"seed-{seed}" / "condition_result.json"


def status_for(domain, condition, seed):
    path = result_path(domain, condition, seed)
    if path is None or not path.is_file():
        return "MISSING"
    return json.loads(path.read_text()).get("status", "UNKNOWN")


scope = {
    "deterministic_generation": [("shop_v2", sorted(DETERMINISTIC)), ("deskops", sorted(DETERMINISTIC))],
    "llm_baseline_vs_single_variable_ablations": [
        ("shop_v2", group_conditions["llm_baseline_vs_single_variable_ablations"])
    ],
    "measurement_ablation": [("shop_v2", group_conditions["measurement_ablation"])],
    "cross_domain_robustness": [("shop_v2", ALL_SHOP), ("deskops", ALL_SHOP)],
}

inventory = []
for group, domains in scope.items():
    for domain, conditions in domains:
        for condition in conditions:
            for seed in SEEDS:
                status = status_for(domain, condition, seed)
                inventory.append(
                    {
                        "group": group,
                        "domain": domain,
                        "condition": condition,
                        "seed": seed,
                        "status": status,
                        "usable_as_observation": status == "COMPLETED",
                    }
                )

with (OUT / "day16_ablation_inventory.csv").open("w", newline="") as handle:
    writer = csv.DictWriter(handle, fieldnames=["group", "domain", "condition", "seed", "status", "usable_as_observation"])
    writer.writeheader()
    writer.writerows(inventory)

group_status = {}
for group in scope:
    items = [item for item in inventory if item["group"] == group]
    counts = {}
    for item in items:
        counts[item["status"]] = counts.get(item["status"], 0) + 1
    completed = counts.get("COMPLETED", 0)
    state = "COMPLETE" if completed == len(items) else "BLOCKED" if completed == 0 else "PARTIAL"
    group_status[group] = {
        "question": group_question[group],
        "expected_condition_seeds": len(items),
        "status_counts": counts,
        "state": state,
        "causal_or_effect_claim_allowed": False,
        "reason": "Ablation effect claims require the LLM baseline and each single-variable ablation to complete; the executed matrix does not support them."
        if group != "deterministic_generation"
        else "Deterministic comparison is descriptive only; no causal ablation claim is made.",
    }

rows = list(csv.DictReader((DAY15 / "day15_analysis_rows.csv").read_text().splitlines()))
robustness_fields = [
    "fault_detection_rate_with_opportunity",
    "precision",
    "recall",
    "f1",
    "oracle_gap_rate",
    "spurious_detection_rate",
    "valid_test_rate",
    "operation_coverage",
]
robustness = []
for domain, condition in sorted({(row["domain"], row["condition"]) for row in rows}):
    group_items = [row for row in rows if row["domain"] == domain and row["condition"] == condition]
    entry = {"domain": domain, "condition": condition, "seeds": len(group_items)}
    for field in robustness_fields:
        values = [float(row[field]) for row in group_items]
        entry[f"{field}_min"] = round(min(values), 6)
        entry[f"{field}_max"] = round(max(values), 6)
        entry[f"{field}_range"] = round(max(values) - min(values), 6)
        entry[f"{field}_mean"] = round(statistics.fmean(values), 6)
    robustness.append(entry)

with (OUT / "day16_robustness_summary.csv").open("w", newline="") as handle:
    writer = csv.DictWriter(handle, fieldnames=["domain", "condition", "seeds"] + [f"{field}_{stat}" for field in robustness_fields for stat in ("min", "max", "range", "mean")])
    writer.writeheader()
    writer.writerows(robustness)

payload = {
    "status": "PASS",
    "rule": "Every expected condition-seed is inventoried with its observed status; only COMPLETED rows are usable as observations.",
    "excluded_condition_ids": [item["id"] for item in manifest["excluded_conditions"]],
    "groups": group_status,
    "inventory_counts": {
        status: sum(1 for item in inventory if item["status"] == status)
        for status in sorted({item["status"] for item in inventory})
    },
    "robustness": robustness,
    "claims": [
        "Deterministic generation was stable across seeds for detection, precision, recall, F1, oracle-gap rate, spurious-detection rate, and operation coverage.",
        "Shop v2 C1R_randomized valid-test rate varied across seeds; cause is not inferred.",
        "No LLM ablation effect, planner effect, validator effect, repair effect, execution-feedback effect, or status-oracle measurement effect can be estimated.",
        "No cross-domain superiority claim is supported.",
    ],
}
(OUT / "day16_ablation_robustness_results.json").write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n")
print(json.dumps(payload["inventory_counts"], sort_keys=True))
