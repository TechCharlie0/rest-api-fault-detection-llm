import csv
import json
import statistics
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DAY13 = ROOT / "artifacts/day13-corrected-execution"
OUT = ROOT / "artifacts/day15-comparative-analysis"
RUN_ROOTS = [
    (
        "shop_v2",
        DAY13 / "runs/day12_corrected_deterministic_shop_v2/runs/20261122T065202Z-day12_corrected_deterministic_shop_v2",
    ),
    (
        "deskops",
        DAY13 / "runs/day13-corrected-deterministic-deskops/runs/20261122T072438Z-day13-corrected-deterministic-deskops",
    ),
]
SUPPLEMENTARY_RUN_ROOTS = [
    (
        "shop_v2",
        DAY13 / "runs/day12_corrected_shop_v2/runs/20261122T065203Z-day12_corrected_shop_v2",
    ),
]
FIELDS = [
    "domain",
    "condition",
    "seed",
    "status",
    "final_executable_cases",
    "operation_coverage",
    "technique_coverage",
    "valid_test_rate",
    "error_rate",
    "comparable_faults",
    "unresolved_fault_count",
    "unresolved_case_pairs",
    "fault_detection_rate_with_opportunity",
    "precision",
    "recall",
    "f1",
    "oracle_gap_rate",
    "spurious_detection_rate",
    "clean_false_alarm_rate",
]

rows = []
excluded = []
for domain, run_root in RUN_ROOTS:
    for result_path in sorted(run_root.glob("*/seed-*/condition_result.json")):
        data = json.loads(result_path.read_text())
        metrics = data.get("metrics", {}) or {}
        if data.get("status") != "COMPLETED":
            excluded.append(
                {
                    "run_root": str(run_root.relative_to(ROOT)),
                    "condition": data.get("condition"),
                    "seed": data.get("seed"),
                    "status": data.get("status"),
                }
            )
            continue
        gt = metrics.get("ground_truth", {}) or {}
        matrix = metrics.get("fault_level_matrix", {}) or {}
        budget = metrics.get("case_budget", {}) or {}
        coverage = metrics.get("coverage", {}) or {}
        rows.append(
            {
                "domain": domain,
                "condition": data.get("condition"),
                "seed": data.get("seed"),
                "status": data.get("status"),
                "final_executable_cases": budget.get("final_executable_cases"),
                "operation_coverage": coverage.get("operation_coverage"),
                "technique_coverage": coverage.get("technique_coverage"),
                "valid_test_rate": metrics.get("valid_test_rate"),
                "error_rate": metrics.get("error_rate"),
                "comparable_faults": gt.get("comparable_faults"),
                "unresolved_fault_count": gt.get("unresolved_fault_count"),
                "unresolved_case_pairs": gt.get("unresolved_case_pairs"),
                "fault_detection_rate_with_opportunity": metrics.get("fault_detection_rate_with_opportunity"),
                "precision": matrix.get("precision"),
                "recall": matrix.get("recall"),
                "f1": matrix.get("f1"),
                "oracle_gap_rate": gt.get("oracle_gap_rate"),
                "spurious_detection_rate": gt.get("spurious_detection_rate"),
                "clean_false_alarm_rate": metrics.get("clean_false_alarm_rate"),
            }
        )

with (OUT / "day15_analysis_rows.csv").open("w", newline="") as handle:
    writer = csv.DictWriter(handle, fieldnames=FIELDS)
    writer.writeheader()
    writer.writerows(rows)

supplementary = []
for domain, run_root in SUPPLEMENTARY_RUN_ROOTS:
    for result_path in sorted(run_root.glob("*/seed-*/condition_result.json")):
        data = json.loads(result_path.read_text())
        if data.get("status") != "COMPLETED":
            continue
        metrics = data.get("metrics", {}) or {}
        gt = metrics.get("ground_truth", {}) or {}
        matrix = metrics.get("fault_level_matrix", {}) or {}
        budget = metrics.get("case_budget", {}) or {}
        coverage = metrics.get("coverage", {}) or {}
        supplementary.append(
            {
                "domain": domain,
                "condition": data.get("condition"),
                "seed": data.get("seed"),
                "status": data.get("status"),
                "final_executable_cases": budget.get("final_executable_cases"),
                "operation_coverage": coverage.get("operation_coverage"),
                "technique_coverage": coverage.get("technique_coverage"),
                "valid_test_rate": metrics.get("valid_test_rate"),
                "error_rate": metrics.get("error_rate"),
                "comparable_faults": gt.get("comparable_faults"),
                "unresolved_fault_count": gt.get("unresolved_fault_count"),
                "unresolved_case_pairs": gt.get("unresolved_case_pairs"),
                "fault_detection_rate_with_opportunity": metrics.get("fault_detection_rate_with_opportunity"),
                "precision": matrix.get("precision"),
                "recall": matrix.get("recall"),
                "f1": matrix.get("f1"),
                "oracle_gap_rate": gt.get("oracle_gap_rate"),
                "spurious_detection_rate": gt.get("spurious_detection_rate"),
                "clean_false_alarm_rate": metrics.get("clean_false_alarm_rate"),
            }
        )
with (OUT / "day15_supplementary_rows.csv").open("w", newline="") as handle:
    writer = csv.DictWriter(handle, fieldnames=FIELDS)
    writer.writeheader()
    writer.writerows(supplementary)

primary_by_key = {(item["domain"], item["condition"], item["seed"]): item for item in rows}
consistency_fields = [
    "final_executable_cases",
    "operation_coverage",
    "valid_test_rate",
    "comparable_faults",
    "unresolved_fault_count",
    "fault_detection_rate_with_opportunity",
    "precision",
    "recall",
    "f1",
    "oracle_gap_rate",
]
consistency = []
for item in supplementary:
    primary = primary_by_key[(item["domain"], item["condition"], item["seed"])]
    consistency.append(
        {
            "domain": item["domain"],
            "condition": item["condition"],
            "seed": item["seed"],
            "matching_fields": {field: primary[field] == item[field] for field in consistency_fields},
            "all_fields_match": all(primary[field] == item[field] for field in consistency_fields),
        }
    )
(OUT / "day15_supplementary_consistency.json").write_text(
    json.dumps(
        {
            "status": "PASS" if all(item["all_fields_match"] for item in consistency) else "FAIL",
            "rule": "Supplementary completed rows from partial LLM config compared with primary deterministic rows by domain, condition, and seed; not pooled.",
            "comparisons": consistency,
        },
        indent=2,
        sort_keys=True,
    )
    + "\n"
)

groups = {}
for row in rows:
    groups.setdefault((row["domain"], row["condition"]), []).append(row)

summary = []
for (domain, condition), items in sorted(groups.items()):
    entry = {"domain": domain, "condition": condition, "seeds": len(items)}
    for field in FIELDS[4:]:
        values = [item[field] for item in items if isinstance(item[field], (int, float))]
        if values:
            entry[f"{field}_mean"] = round(statistics.fmean(values), 6)
            entry[f"{field}_min"] = round(min(values), 6)
            entry[f"{field}_max"] = round(max(values), 6)
        else:
            entry[f"{field}_mean"] = None
            entry[f"{field}_min"] = None
            entry[f"{field}_max"] = None
    summary.append(entry)

summary_fields = ["domain", "condition", "seeds"] + [
    f"{field}_{stat}" for field in FIELDS[4:] for stat in ("mean", "min", "max")
]
with (OUT / "day15_group_summary.csv").open("w", newline="") as handle:
    writer = csv.DictWriter(handle, fieldnames=summary_fields)
    writer.writeheader()
    writer.writerows(summary)

by_group = {(item["domain"], item["condition"]): item for item in summary}
deltas = []
comparisons = [
    ("shop_v2", "C1_schema", "shop_v2", "C1R_randomized"),
    ("deskops", "C1_schema", "deskops", "C1R_randomized"),
    ("shop_v2", "C1_schema", "deskops", "C1_schema"),
    ("shop_v2", "C1R_randomized", "deskops", "C1R_randomized"),
]
for left_domain, left_condition, right_domain, right_condition in comparisons:
    left = by_group[(left_domain, left_condition)]
    right = by_group[(right_domain, right_condition)]
    for field in [
        "fault_detection_rate_with_opportunity_mean",
        "precision_mean",
        "recall_mean",
        "f1_mean",
        "oracle_gap_rate_mean",
        "spurious_detection_rate_mean",
        "valid_test_rate_mean",
        "comparable_faults_mean",
        "unresolved_fault_count_mean",
    ]:
        deltas.append(
            {
                "left": f"{left_domain}/{left_condition}",
                "right": f"{right_domain}/{right_condition}",
                "field": field,
                "left_value": left[field],
                "right_value": right[field],
                "descriptive_delta": round(left[field] - right[field], 6)
                if isinstance(left[field], (int, float)) and isinstance(right[field], (int, float))
                else None,
                "inference": "NOT_PERFORMED",
                "reason": "descriptive-only; small comparable-fault denominators; no hypothesis test or causal claim",
            }
        )

payload = {
    "status": "PASS",
    "included_rows": len(rows),
    "supplementary_rows": len(supplementary),
    "all_completed_deterministic_rows": len(rows) + len(supplementary),
    "excluded_rows": excluded,
    "inclusion_rule": "Primary analysis uses COMPLETED rows from dedicated deterministic Day13 runs only; 6 completed deterministic rows inside the partial LLM run are supplementary and not pooled; Day14 replications excluded to prevent duplicate evidence",
    "denominator_rule": "binary GT only; unresolved cases excluded from binary denominators and reported separately",
    "groups": summary,
    "descriptive_deltas": deltas,
    "inference_policy": "No p-values, confidence intervals, significance claims, ablation effects, or domain superiority claims are made.",
}
(OUT / "day15_comparative_results.json").write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n")
print(json.dumps({"included_rows": len(rows), "supplementary_rows": len(supplementary), "excluded_rows": len(excluded), "groups": len(summary), "deltas": len(deltas)}, sort_keys=True))
