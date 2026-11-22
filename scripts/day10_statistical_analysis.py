"""Generate Day 10 statistical analysis outputs from canonical local artifacts."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import statistics
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_OUTPUT_DIR = ROOT / "artifacts" / "day10-statistical-analysis"

DATASETS: dict[str, dict[str, str]] = {
    "shop_v1": {
        "path": "datasets/shop_openapi3.json",
        "label": "Shop API v1",
        "sha256": "4a1d500a6203521748be0972bd78505bcd4483fb252c475f0c583e386941f74b",
    },
    "shop_v2": {
        "path": "datasets/shop_openapi3_v2.json",
        "label": "Shop API v2",
        "sha256": "cb105d2b393f062153910b6b97e003e9fa45f47ec205ecab31a9b79917fc3f9b",
    },
    "deskops": {
        "path": "datasets/deskops_openapi3.json",
        "label": "DeskOps Facilities Repair API",
        "sha256": "7a8b3147f77a55962a84d6a2143a32d20909d15c06d65a40c3843705fface5b6",
    },
    "unspecified": {
        "path": "",
        "label": "Unspecified in summary-only artifact",
        "sha256": "",
    },
}

CANONICAL_GROUPS: tuple[dict[str, Any], ...] = (
    {
        "experiment_id": "phase4_final",
        "experiment_family": "phase4_final",
        "dataset": "shop_v1",
        "run_dir": "artifacts/runs/20261118T090640Z-phase4-final",
        "source_refs": [
            "artifacts/runs/20261118T090640Z-phase4-final/run.json",
            "artifacts/runs/20261118T090640Z-phase4-final/summary.json",
        ],
        "conditions": (
            "C0_legacy",
            "C1_schema",
            "C2_single_llm",
            "C3_multi_llm",
        ),
        "budget": {"max_cases_total": 12, "max_cases_per_operation": 8},
        "seeds": tuple(range(1, 6)),
        "baseline_condition": "C1_schema",
        "comparability_scope": "within-dataset; full-budget v1 primary comparison",
        "note": "Latest phase4 final run; broad C4-C8 audit-final conditions are superseded.",
    },
    {
        "experiment_id": "day4_ablation",
        "experiment_family": "day4_ablation",
        "dataset": "shop_v1",
        "run_dir": "artifacts/day4/runs/20261120T123821Z-day4-ablation",
        "source_refs": ["artifacts/day4/day4-summary.json", "artifacts/day4/day4-analysis.json"],
        "conditions": (
            "C0_legacy",
            "C1_schema",
            "C1R_randomized",
            "C1_full_budget",
            "C1_equal_budget",
            "C6_no_execution_feedback",
            "C7_no_repair",
        ),
        "seeds": (1,),
        "baseline_condition": "C1_schema",
        "comparability_scope": "within-dataset; historical single-seed v1 ablation",
        "note": "C6 is a runtime no-op and C7 changes two variables; do not use for causal claims.",
    },
    {
        "experiment_id": "day4_2_v2_aligned",
        "experiment_family": "day4_aligned_rerun",
        "dataset": "shop_v2",
        "run_dir": "artifacts/day4-2-v2-aligned/runs/20261120T180258Z-day4-2-v2-aligned",
        "source_refs": ["artifacts/day4-2-v2-aligned/day4-2-analysis.json"],
        "conditions": ("C1_schema",),
        "seeds": (1,),
        "baseline_condition": "C1_schema",
        "comparability_scope": "within-dataset; aligned v2 full-budget reference",
        "note": "Supersedes the unaligned day4-v2 and day4-1-v2-aligned fixture states.",
    },
    {
        "experiment_id": "day5_seed_study",
        "experiment_family": "day5_seed_study",
        "dataset": "shop_v2",
        "run_dir": "artifacts/day5-seed-study/runs/20261120T181124Z-day5-seed-study",
        "source_refs": ["artifacts/day5-seed-study/day5-seed-analysis.json"],
        "conditions": ("C1_schema", "C1R_randomized"),
        "seeds": tuple(range(1, 11)),
        "baseline_condition": "C1_schema",
        "comparability_scope": "within-dataset; full-budget v2 seed study",
        "note": "Seeds are repeated runs of one fixture, not independent datasets.",
    },
    {
        "experiment_id": "day6_equal_budget",
        "experiment_family": "day6_equal_budget",
        "dataset": "shop_v2",
        "run_dir": "artifacts/day6-equal-budget/runs/20261121T060506Z-day6-equal-budget",
        "source_refs": [
            "artifacts/day6-equal-budget/DAY6_FINAL_REPORT.md",
            "artifacts/day6-equal-budget/day6-equal-budget-analysis.json",
        ],
        "conditions": (
            "C0_legacy",
            "C1_schema",
            "C1R_randomized",
            "C2_single_llm",
            "C3_multi_llm",
        ),
        "seeds": tuple(range(1, 11)),
        "baseline_condition": "C1_schema",
        "comparability_scope": "within-dataset; v2 equal-budget final combined run",
        "note": "Uses the final C2 schema rerun; earlier blocked and intermediate attempts excluded.",
    },
    {
        "experiment_id": "day7_ablation",
        "experiment_family": "day7_ablation",
        "dataset": "shop_v2",
        "run_dir": "artifacts/day7-ablation/runs/20261121T065022Z-day7-ablation",
        "source_refs": [
            "artifacts/day7-ablation/DAY7_FINAL_REPORT.md",
            "artifacts/day7-ablation/day7-ablation-analysis.json",
        ],
        "conditions": (
            "C3_multi_llm",
            "C4_no_planner",
            "C5_no_validator",
            "C8_status_oracle",
            "D7_execution_feedback",
            "D7_no_repair",
        ),
        "seeds": tuple(range(1, 11)),
        "baseline_condition": "C3_multi_llm",
        "comparability_scope": "within-dataset; v2 equal-budget single-variable ablations",
        "note": "C6 and C7 remain excluded as invalid or confounded.",
    },
    {
        "experiment_id": "day8_second_dataset",
        "experiment_family": "day8_second_dataset",
        "dataset": "deskops",
        "run_dir": "artifacts/day8-second-dataset/runs/20261121T125027Z-day8-second-dataset",
        "source_refs": [
            "artifacts/day8-second-dataset/DAY8_FINAL_REPORT.md",
            "artifacts/day8-second-dataset/day8-second-dataset-analysis.json",
        ],
        "conditions": (
            "C1_schema",
            "C1R_randomized",
            "C3_multi_llm",
            "C4_no_planner",
            "C5_no_validator",
            "C8_status_oracle",
            "D7_execution_feedback",
            "D7_no_repair",
        ),
        "seeds": tuple(range(1, 11)),
        "baseline_condition": "C3_multi_llm",
        "comparability_scope": "cross-dataset; independent DeskOps equal-budget replication",
        "note": "Only completed C8 results were merged into the canonical run; retries remain excluded.",
    },
)

ORACLE_GROUP: dict[str, Any] = {
    "experiment_id": "oracle_day3",
    "experiment_family": "oracle_defect_audit",
    "dataset": "shop_v1",
    "run_dir": "artifacts/runs/20261120T121237Z-oracle-day3",
    "source_refs": [
        "artifacts/runs/20261120T121237Z-oracle-day3/run.json",
        "artifacts/oracle-audit/ranking_comparison.csv",
        "artifacts/oracle-audit/score_inflation.csv",
        "artifacts/oracle-audit/ranking_reversals.json",
    ],
    "conditions": (
        "C0_full_oracle",
        "C1_equal_budget",
        "C1_full_budget",
        "C9_oracle_status_only",
        "C10_oracle_too_strong",
        "C11_oracle_auth_blind",
        "C12_oracle_state_blind",
        "C13_oracle_false_positive_bias",
    ),
    "seeds": (1,),
    "baseline_condition": "C1_full_budget",
    "comparability_scope": "within-dataset oracle defect audit; one seed and mixed budgets",
    "note": "Per-seed run is canonical; artifacts/oracle-audit CSVs are derived summaries.",
}

ORACLE_SUMMARY_REFS: tuple[str, ...] = (
    "artifacts/oracle-audit/ranking_comparison.csv",
    "artifacts/oracle-audit/score_inflation.csv",
    "artifacts/oracle-audit/ranking_reversals.json",
)

ALL_GROUPS: tuple[dict[str, Any], ...] = (*CANONICAL_GROUPS, ORACLE_GROUP)

DESCRIPTIVE_METRICS: tuple[str, ...] = (
    "cases_generated",
    "cases_valid",
    "cases_executed",
    "generation_coverage",
    "execution_coverage",
    "clean_api_pass_rate",
    "clean_false_alarm_rate",
    "applicable_fault_opportunities",
    "faults_detected",
    "fault_detection_rate",
    "fault_detection_rate_with_opportunity",
    "false_positives",
    "precision",
    "recall",
    "f1",
    "duration_seconds",
    "llm_calls",
    "prompt_tokens",
    "completion_tokens",
    "cost_usd",
)

DELTA_METRICS: tuple[str, ...] = (
    "clean_api_pass_rate",
    "generation_coverage",
    "execution_coverage",
    "fault_detection_rate",
    "fault_detection_rate_with_opportunity",
    "false_positives",
    "duration_seconds",
    "llm_calls",
)

INVENTORY_FIELDS: tuple[str, ...] = (
    "experiment_id",
    "experiment_family",
    "dataset",
    "dataset_path",
    "dataset_sha256",
    "run_dir",
    "source_path",
    "condition",
    "seed",
    "status",
    "provider",
    "is_llm",
    "case_budget_max_cases_total",
    "case_budget_max_cases_per_operation",
    "oracle_variant",
    "cases_generated",
    "cases_valid",
    "cases_executed",
    "generation_coverage",
    "execution_coverage",
    "clean_api_pass_rate",
    "clean_false_alarm_rate",
    "faults_total",
    "faults_no_opportunity",
    "applicable_fault_opportunities",
    "faults_detected",
    "fault_detection_rate",
    "fault_detection_rate_with_opportunity",
    "false_positives",
    "precision",
    "recall",
    "f1",
    "duration_seconds",
    "llm_calls",
    "prompt_tokens",
    "completion_tokens",
    "cost_usd",
    "error_count",
    "oracle_rank",
    "canonical_full_budget_score",
    "equal_budget_fair_score",
    "inflation_vs_fair",
    "comparability_scope",
    "included_in_statistics",
    "note",
)


def rel(path: Path) -> str:
    return path.relative_to(ROOT).as_posix()


def read_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def write_csv(path: Path, fields: tuple[str, ...], rows: list[dict[str, Any]]) -> None:
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(fields), extrasaction="ignore")
        writer.writeheader()
        for row in rows:
            writer.writerow({field: format_value(row.get(field)) for field in fields})


def format_value(value: Any) -> str:
    if value is None:
        return ""
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, float):
        if not value.is_integer():
            return f"{value:.6f}"
        return str(int(value))
    return str(value)


def numeric(value: Any) -> float | None:
    if value is None or value == "":
        return None
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def integer(value: Any) -> int | None:
    number = numeric(value)
    if number is None:
        return None
    return int(number)


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def safe_ratio(numerator: Any, denominator: Any) -> float | None:
    top = numeric(numerator)
    bottom = numeric(denominator)
    if top is None or bottom is None or bottom == 0:
        return None
    return top / bottom


def dataset_info(key: str) -> dict[str, str]:
    return DATASETS[key]


def base_row(group: dict[str, Any], source_path: str) -> dict[str, Any]:
    info = dataset_info(group["dataset"])
    return {
        "experiment_id": group["experiment_id"],
        "experiment_family": group["experiment_family"],
        "dataset": info["label"],
        "dataset_path": info["path"],
        "dataset_sha256": info["sha256"],
        "run_dir": group["run_dir"],
        "source_path": source_path,
        "comparability_scope": group["comparability_scope"],
        "included_in_statistics": True,
        "note": group["note"],
    }


def condition_result_row(group: dict[str, Any], path: Path) -> dict[str, Any]:
    payload = read_json(path)
    metrics = payload.get("metrics") or {}
    matrix = metrics.get("fault_level_matrix") or {}
    budget = metrics.get("case_budget") or group.get("budget") or {}
    faults_total = integer(metrics.get("faults_total"))
    no_opportunity = integer(metrics.get("faults_no_opportunity"))
    opportunities = integer(matrix.get("opportunity_faults"))
    if opportunities is None and faults_total is not None and no_opportunity is not None:
        opportunities = faults_total - no_opportunity
    tp = integer(matrix.get("tp"))
    fp = integer(matrix.get("fp"))
    precision = numeric(matrix.get("precision")) if tp is not None and fp is not None and tp + fp > 0 else None
    recall = numeric(matrix.get("recall")) if opportunities is not None and opportunities > 0 else None
    f1 = (
        numeric(matrix.get("f1"))
        if opportunities is not None
        and opportunities > 0
        and tp is not None
        and fp is not None
        and tp + fp > 0
        else None
    )
    detection_with_opportunity = (
        numeric(metrics.get("fault_detection_rate_with_opportunity"))
        if opportunities is not None and opportunities > 0
        else None
    )
    row = base_row(group, rel(path))
    row.update(
        {
            "condition": payload.get("condition"),
            "seed": payload.get("seed"),
            "status": payload.get("status"),
            "provider": payload.get("provider"),
            "is_llm": payload.get("is_llm"),
            "case_budget_max_cases_total": budget.get("max_cases_total"),
            "case_budget_max_cases_per_operation": budget.get("max_cases_per_operation"),
            "oracle_variant": budget.get("oracle_variant"),
            "cases_generated": payload.get("cases_generated"),
            "cases_valid": payload.get("cases_valid"),
            "cases_executed": payload.get("cases_executed"),
            "generation_coverage": safe_ratio(
                payload.get("cases_generated"), budget.get("max_cases_total")
            ),
            "execution_coverage": safe_ratio(
                payload.get("cases_executed"), payload.get("cases_generated")
            ),
            "clean_api_pass_rate": numeric(metrics.get("pass_rate")),
            "clean_false_alarm_rate": numeric(metrics.get("clean_false_alarm_rate")),
            "faults_total": faults_total,
            "faults_no_opportunity": no_opportunity,
            "applicable_fault_opportunities": opportunities,
            "faults_detected": integer(metrics.get("faults_detected")),
            "fault_detection_rate": numeric(metrics.get("fault_detection_rate")),
            "fault_detection_rate_with_opportunity": detection_with_opportunity,
            "false_positives": fp,
            "precision": precision,
            "recall": recall,
            "f1": f1,
            "duration_seconds": numeric(payload.get("duration_seconds")),
            "llm_calls": integer(payload.get("llm_calls")),
            "prompt_tokens": integer(payload.get("prompt_tokens")),
            "completion_tokens": integer(payload.get("completion_tokens")),
            "cost_usd": numeric(payload.get("cost_usd")),
            "error_count": len(payload.get("errors") or []),
        }
    )
    return row


def oracle_summary_tables() -> dict[str, Any]:
    ranking = read_csv(ROOT / ORACLE_SUMMARY_REFS[0])
    inflation = read_csv(ROOT / ORACLE_SUMMARY_REFS[1])
    reversals = read_json(ROOT / ORACLE_SUMMARY_REFS[2])
    return {
        "source_refs": list(ORACLE_SUMMARY_REFS),
        "ranking_comparison": ranking,
        "score_inflation": inflation,
        "ranking_reversals": reversals,
    }


def enrich_oracle_summary_fields(rows: list[dict[str, Any]]) -> None:
    tables = oracle_summary_tables()
    ranking_by_condition = {row["condition"]: row for row in tables["ranking_comparison"]}
    inflation_by_condition = {row["condition"]: row for row in tables["score_inflation"]}
    for row in rows:
        if row["experiment_id"] != ORACLE_GROUP["experiment_id"]:
            continue
        condition = str(row["condition"])
        ranking = ranking_by_condition.get(condition, {})
        score = inflation_by_condition.get(condition, {})
        row["oracle_rank"] = integer(ranking.get("rank"))
        row["canonical_full_budget_score"] = numeric(score.get("canonical_full_budget_score"))
        row["equal_budget_fair_score"] = numeric(score.get("equal_budget_fair_score"))
        row["inflation_vs_fair"] = numeric(score.get("inflation_vs_fair"))
        row["note"] = f"audit_group={ranking.get('audit_group', '')}; derived summary cross-check"


def build_inventory() -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for group in ALL_GROUPS:
        run_dir = ROOT / group["run_dir"]
        paths = sorted(run_dir.glob("*/seed-*/condition_result.json"))
        for path in paths:
            row = condition_result_row(group, path)
            if row["condition"] not in group["conditions"]:
                continue
            if integer(row["seed"]) not in group["seeds"]:
                continue
            rows.append(row)
    enrich_oracle_summary_fields(rows)
    order = {group["experiment_id"]: index for index, group in enumerate(ALL_GROUPS)}
    rows.sort(
        key=lambda row: (
            order.get(row["experiment_id"], 999),
            str(row["condition"]),
            integer(row["seed"]) or 0,
        )
    )
    return rows


def summarize_values(values: list[float], missing_count: int) -> dict[str, Any]:
    result: dict[str, Any] = {"n": len(values), "missing_count": missing_count}
    if not values:
        result.update(
            {"mean": None, "median": None, "stdev": None, "min": None, "max": None}
        )
        return result
    result.update(
        {
            "mean": round(statistics.fmean(values), 6),
            "median": round(statistics.median(values), 6),
            "stdev": round(statistics.stdev(values), 6) if len(values) >= 2 else None,
            "min": round(min(values), 6),
            "max": round(max(values), 6),
        }
    )
    return result


def build_descriptive(inventory: list[dict[str, Any]]) -> list[dict[str, Any]]:
    grouped: dict[tuple[str, str, str], list[dict[str, Any]]] = defaultdict(list)
    for row in inventory:
        if not row["included_in_statistics"]:
            continue
        key = (str(row["experiment_id"]), str(row["dataset"]), str(row["condition"]))
        grouped[key].append(row)
    order = {group["experiment_id"]: index for index, group in enumerate(ALL_GROUPS)}
    metric_order = {metric: index for index, metric in enumerate(DESCRIPTIVE_METRICS)}
    rows: list[dict[str, Any]] = []
    for (experiment_id, dataset, condition), records in grouped.items():
        for metric in DESCRIPTIVE_METRICS:
            values = [
                value
                for value in (numeric(record.get(metric)) for record in records)
                if value is not None
            ]
            stats = summarize_values(values, len(records) - len(values))
            rows.append(
                {
                    "experiment_id": experiment_id,
                    "dataset": dataset,
                    "comparability_scope": records[0]["comparability_scope"],
                    "condition": condition,
                    "metric": metric,
                    **stats,
                    "notes": (
                        "sample standard deviation; no inferential test"
                        if stats["n"] >= 2
                        else "single observation; dispersion undefined"
                    ),
                }
            )
    rows.sort(
        key=lambda row: (
            order.get(row["experiment_id"], 999),
            str(row["condition"]),
            metric_order.get(str(row["metric"]), 999),
        )
    )
    return rows


def stats_lookup(descriptive: list[dict[str, Any]]) -> dict[tuple[str, str, str], dict[str, Any]]:
    return {
        (str(row["experiment_id"]), str(row["condition"]), str(row["metric"])): row
        for row in descriptive
    }


def build_condition_comparison(
    inventory: list[dict[str, Any]], descriptive: list[dict[str, Any]]
) -> dict[str, Any]:
    lookup = stats_lookup(descriptive)
    experiments: dict[str, Any] = {}
    for group in ALL_GROUPS:
        experiment_id = group["experiment_id"]
        conditions = sorted(
            {str(row["condition"]) for row in inventory if row["experiment_id"] == experiment_id}
        )
        condition_stats: dict[str, Any] = {}
        for condition in conditions:
            condition_stats[condition] = {
                "n": next(
                    (
                        row["n"]
                        for row in descriptive
                        if row["experiment_id"] == experiment_id
                        and row["condition"] == condition
                        and row["metric"] == "cases_executed"
                    ),
                    0,
                ),
                "metrics": {
                    metric: {
                        key: lookup.get((experiment_id, condition, metric), {}).get(key)
                        for key in ("n", "mean", "median", "stdev", "min", "max", "missing_count")
                    }
                    for metric in DESCRIPTIVE_METRICS
                },
            }
        baseline = group["baseline_condition"]
        deltas: dict[str, Any] = {}
        if baseline in condition_stats:
            for condition in conditions:
                if condition == baseline:
                    continue
                deltas[condition] = {}
                for metric in DELTA_METRICS:
                    current = lookup.get((experiment_id, condition, metric), {}).get("mean")
                    reference = lookup.get((experiment_id, baseline, metric), {}).get("mean")
                    if current is None or reference is None:
                        deltas[condition][metric] = None
                    else:
                        deltas[condition][metric] = round(float(current) - float(reference), 6)
        experiments[experiment_id] = {
            "dataset": dataset_info(group["dataset"])["label"],
            "run_dir": group["run_dir"],
            "baseline_condition": baseline,
            "comparability_scope": group["comparability_scope"],
            "source_refs": list(group["source_refs"]),
            "conditions": condition_stats,
            "deltas_vs_baseline": deltas,
        }
    return {
        "method": {
            "source_of_truth": (
                "per-seed condition_result.json for every canonical run, including the oracle audit; "
                "run summaries and oracle-audit CSVs are cross-checks only"
            ),
            "statistics": "count, mean, median, sample standard deviation, min, max",
            "inferential_tests": "none claimed",
            "missing_policy": "missing values excluded from denominators and reported as missing_count",
            "no_opportunity_policy": (
                "fault_detection_rate_with_opportunity, recall and f1 are missing when no fault "
                "opportunity exists; no-opportunity faults are not misses"
            ),
        },
        "experiments": experiments,
        "oracle_summary_audit": oracle_summary_tables(),
        "run_audit": audit_runs(),
        "dataset_files": {
            key: {
                "path": value["path"],
                "expected_sha256": value["sha256"],
                "observed_sha256": (
                    sha256_file(ROOT / value["path"]) if value["path"] else ""
                ),
            }
            for key, value in DATASETS.items()
        },
    }


def audit_runs() -> dict[str, Any]:
    roots = [
        ROOT / "artifacts" / "runs",
        ROOT / "artifacts" / "day4" / "runs",
        ROOT / "artifacts" / "day4-1-v2-aligned" / "runs",
        ROOT / "artifacts" / "day4-2-v2-aligned" / "runs",
        ROOT / "artifacts" / "day5-seed-study" / "runs",
        ROOT / "artifacts" / "day6-equal-budget" / "runs",
        ROOT / "artifacts" / "day7-ablation" / "runs",
        ROOT / "artifacts" / "day8-second-dataset" / "runs",
    ]
    records: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for root in roots:
        if not root.exists():
            continue
        for path in sorted(root.rglob("condition_result.json")):
            run_dir = rel(path.parents[2])
            payload = read_json(path)
            records[run_dir].append(
                {
                    "condition": payload.get("condition"),
                    "seed": payload.get("seed"),
                    "status": payload.get("status"),
                    "path": rel(path),
                }
            )
    canonical_dirs = {group["run_dir"]: group for group in ALL_GROUPS}
    canonical_checks: list[dict[str, Any]] = []
    for run_dir, group in canonical_dirs.items():
        items = records.get(run_dir, [])
        counts = Counter((item["condition"], item["seed"]) for item in items)
        expected = {(condition, seed) for condition in group["conditions"] for seed in group["seeds"]}
        actual = set(counts)
        canonical_checks.append(
            {
                "experiment_id": group["experiment_id"],
                "run_dir": run_dir,
                "expected_records": len(expected),
                "observed_records": len(items),
                "missing_records": [
                    f"{condition}/seed-{seed}" for condition, seed in sorted(expected - actual)
                ],
                "duplicate_records": [
                    f"{condition}/seed-{seed}: {count}"
                    for (condition, seed), count in sorted(counts.items())
                    if count > 1
                ],
                "non_completed_records": [
                    item["path"] for item in items if item["status"] != "COMPLETED"
                ],
            }
        )
    excluded: list[dict[str, Any]] = []
    for run_dir, items in sorted(records.items()):
        if run_dir in canonical_dirs:
            continue
        statuses = Counter(str(item["status"]) for item in items)
        counts = Counter((item["condition"], item["seed"]) for item in items)
        excluded.append(
            {
                "run_dir": run_dir,
                "record_count": len(items),
                "status_counts": dict(sorted(statuses.items())),
                "duplicate_records": [
                    f"{condition}/seed-{seed}: {count}"
                    for (condition, seed), count in sorted(counts.items())
                    if count > 1
                ],
            }
        )
    return {
        "canonical_checks": canonical_checks,
        "excluded_run_dirs": excluded,
        "canonical_record_count": sum(check["observed_records"] for check in canonical_checks),
        "oracle_summary_table_rows": len(oracle_summary_tables()["ranking_comparison"]),
        "noncanonical_record_count": sum(item["record_count"] for item in excluded),
        "noncanonical_status_counts": dict(
            sorted(
                Counter(
                    status
                    for item in excluded
                    for status, count in item["status_counts"].items()
                    for _ in range(count)
                ).items()
            )
        ),
    }


def build_cross_dataset(
    descriptive: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    lookup = stats_lookup(descriptive)
    pairs: tuple[tuple[str, str, str, tuple[str, ...], str], ...] = (
        (
            "day6_day8_equal_budget",
            "day6_equal_budget",
            "day8_second_dataset",
            ("C1_schema", "C1R_randomized", "C3_multi_llm"),
            "same 7-case ceiling; shared conditions across Shop v2 and DeskOps",
        ),
        (
            "day7_day8_ablation",
            "day7_ablation",
            "day8_second_dataset",
            (
                "C3_multi_llm",
                "C4_no_planner",
                "C5_no_validator",
                "C8_status_oracle",
                "D7_execution_feedback",
                "D7_no_repair",
            ),
            "same 7-case ceiling and single-variable ablation set",
        ),
    )
    metrics = (
        "clean_api_pass_rate",
        "clean_false_alarm_rate",
        "applicable_fault_opportunities",
        "faults_detected",
        "fault_detection_rate",
        "fault_detection_rate_with_opportunity",
        "false_positives",
        "duration_seconds",
        "llm_calls",
    )
    rows: list[dict[str, Any]] = []
    for comparison_id, shop_id, deskops_id, conditions, scope in pairs:
        for condition in conditions:
            row: dict[str, Any] = {
                "comparison_id": comparison_id,
                "shop_experiment": shop_id,
                "deskops_experiment": deskops_id,
                "condition": condition,
                "dataset_shop": dataset_info(
                    next(group["dataset"] for group in CANONICAL_GROUPS if group["experiment_id"] == shop_id)
                )["label"],
                "dataset_deskops": dataset_info(
                    next(group["dataset"] for group in CANONICAL_GROUPS if group["experiment_id"] == deskops_id)
                )["label"],
                "comparability": scope,
                "replication_status": "descriptive only; no significance test",
            }
            for metric in metrics:
                shop = lookup.get((shop_id, condition, metric), {}).get("mean")
                deskops = lookup.get((deskops_id, condition, metric), {}).get("mean")
                row[f"shop_{metric}_mean"] = shop
                row[f"deskops_{metric}_mean"] = deskops
                row[f"delta_deskops_minus_shop_{metric}"] = (
                    round(float(deskops) - float(shop), 6)
                    if shop is not None and deskops is not None
                    else None
                )
            shop_detection = row["shop_fault_detection_rate_with_opportunity_mean"]
            deskops_detection = row["deskops_fault_detection_rate_with_opportunity_mean"]
            if shop_detection is None or deskops_detection is None:
                row["descriptive_detection_label"] = "inconclusive or no comparable opportunity"
            elif shop_detection > 0 and deskops_detection > 0:
                row["descriptive_detection_label"] = "detection present on both datasets"
            elif shop_detection == 0 and deskops_detection == 0:
                row["descriptive_detection_label"] = "no detection on either dataset"
            else:
                row["descriptive_detection_label"] = "not replicated descriptively"
            rows.append(row)
    return rows


def md_table(headers: tuple[str, ...] | list[str], rows: list[list[Any]]) -> str:
    lines = ["| " + " | ".join(headers) + " |"]
    lines.append("| " + " | ".join("---" for _ in headers) + " |")
    for row in rows:
        lines.append("| " + " | ".join(format_value(value) for value in row) + " |")
    return "\n".join(lines)


def metric_mean(
    descriptive: list[dict[str, Any]], experiment_id: str, condition: str, metric: str
) -> Any:
    return next(
        (
            row["mean"]
            for row in descriptive
            if row["experiment_id"] == experiment_id
            and row["condition"] == condition
            and row["metric"] == metric
        ),
        None,
    )


def condition_n(inventory: list[dict[str, Any]], experiment_id: str, condition: str) -> int:
    return sum(
        1
        for row in inventory
        if row["experiment_id"] == experiment_id and row["condition"] == condition
    )


def build_final_report(
    inventory: list[dict[str, Any]],
    descriptive: list[dict[str, Any]],
    cross: list[dict[str, Any]],
    comparison: dict[str, Any],
    verification: dict[str, Any],
) -> str:
    audit = comparison["run_audit"]
    group_rows: list[list[Any]] = []
    for group in ALL_GROUPS:
        records = [row for row in inventory if row["experiment_id"] == group["experiment_id"]]
        seed_text = (
            f"{min(group['seeds'])}-{max(group['seeds'])}" if group["seeds"] else "summary-only"
        )
        group_rows.append(
            [
                group["experiment_id"],
                dataset_info(group["dataset"])["label"],
                group["run_dir"],
                seed_text,
                len(records),
                group["comparability_scope"],
            ]
        )
    canonical_check_rows = [
        [
            check["experiment_id"],
            check["expected_records"],
            check["observed_records"],
            len(check["missing_records"]),
            len(check["duplicate_records"]),
            len(check["non_completed_records"]),
        ]
        for check in audit["canonical_checks"]
    ]
    condition_rows: list[list[Any]] = []
    for group in ALL_GROUPS:
        for condition in sorted(
            {str(row["condition"]) for row in inventory if row["experiment_id"] == group["experiment_id"]}
        ):
            condition_rows.append(
                [
                    group["experiment_id"],
                    condition,
                    condition_n(inventory, group["experiment_id"], condition),
                    metric_mean(descriptive, group["experiment_id"], condition, "generation_coverage"),
                    metric_mean(descriptive, group["experiment_id"], condition, "execution_coverage"),
                    metric_mean(descriptive, group["experiment_id"], condition, "clean_api_pass_rate"),
                    metric_mean(descriptive, group["experiment_id"], condition, "clean_false_alarm_rate"),
                    metric_mean(
                        descriptive,
                        group["experiment_id"],
                        condition,
                        "applicable_fault_opportunities",
                    ),
                    metric_mean(descriptive, group["experiment_id"], condition, "faults_detected"),
                    metric_mean(descriptive, group["experiment_id"], condition, "fault_detection_rate"),
                    metric_mean(
                        descriptive,
                        group["experiment_id"],
                        condition,
                        "fault_detection_rate_with_opportunity",
                    ),
                    metric_mean(descriptive, group["experiment_id"], condition, "false_positives"),
                    metric_mean(descriptive, group["experiment_id"], condition, "duration_seconds"),
                ]
            )
    cross_rows = [
        [
            row["condition"],
            row["shop_experiment"],
            row["deskops_experiment"],
            row["shop_clean_api_pass_rate_mean"],
            row["deskops_clean_api_pass_rate_mean"],
            row["shop_fault_detection_rate_with_opportunity_mean"],
            row["deskops_fault_detection_rate_with_opportunity_mean"],
            row["delta_deskops_minus_shop_fault_detection_rate_with_opportunity"],
            row["shop_false_positives_mean"],
            row["deskops_false_positives_mean"],
            row["descriptive_detection_label"],
        ]
        for row in cross
    ]
    excluded_rows = [
        [
            item["run_dir"],
            item["record_count"],
            ", ".join(f"{status}: {count}" for status, count in item["status_counts"].items()),
        ]
        for item in audit["excluded_run_dirs"]
    ]
    verification_rows = [
        [check["name"], check.get("result", ""), check.get("detail", "")]
        for check in verification.get("checks", [])
    ]
    verification_text = (
        md_table(("Check", "Result", "Detail"), verification_rows)
        if verification_rows
        else "Verification results are recorded in `verification_results.json`; rerun this script after writing that file."
    )
    return "\n".join(
        [
            "# Day 10 Statistical Analysis and Cross-Dataset Evaluation",
            "",
            "## AUDIT",
            "",
            "- Repository: `<repo-root>`",
            "- Git HEAD: `bd84d12c86149061cb88d1f1447b55cabcf2385d`",
            "- Git branch: `main`",
            "- Pre-change Day 10 status: 10134 entries; 27 modified, 10107 untracked, 0 deleted.",
            "- Pre-change manifest: 19495 files; SHA-256 `fab17e65dfe5881fc55a428ae3a87bbfbbfbc92056c063b497b6a2c73e688abe`.",
            "- No reset, stash, checkout, revert, deletion, commit, push, package installation, paid API call, or external production API call was performed.",
            "- Research artifacts were read only; new files are confined to `artifacts/day10-statistical-analysis/`, `scripts/day10_statistical_analysis.py` and this verification record.",
            "- The only pre-existing file changed by tooling was the non-research Ruff cache entry `.ruff_cache/0.14.6/14780313363954777744`; no dataset, annotation, source, report or historical experiment file changed.",
            "",
            "## SCOPE AND SELECTION",
            "",
            "Canonical per-seed output was selected from final reports and run manifests. Superseded, blocked, smoke, intermediate and retry directories were preserved but excluded from statistics.",
            "",
            md_table(
                ("Experiment", "Dataset", "Run directory", "Seeds", "Records", "Comparability"),
                group_rows,
            ),
            "",
            f"Counted records: {len(inventory)} inventory rows = {audit['canonical_record_count']} completed per-seed condition runs, including the one-seed oracle defect audit.",
            "",
            "Excluded run directories with condition artifacts:",
            "",
            md_table(("Run directory", "Records", "Statuses"), excluded_rows),
            "",
            "## METHOD",
            "",
            "- Source of truth: each `condition_result.json`; summary JSON/CSV artifacts were used to select canonical runs and to cross-check provenance only.",
            "- Statistics: count, mean, median, sample standard deviation, minimum and maximum over seeds within one experiment/condition/dataset.",
            "- Missing values are blank; they are never converted to zero.",
            "- `generation_coverage = cases_generated / max_cases_total` when a budget exists; `execution_coverage = cases_executed / cases_generated` when generated cases exist.",
            "- `fault_detection_rate` is detected faults divided by the full catalogue; it is not a miss rate.",
            "- `fault_detection_rate_with_opportunity`, recall and F1 are blank when a condition has zero fault opportunities; no-opportunity faults are not counted as missed.",
            "- Precision is blank when no fault-pair decision exists; values in `metrics.fault_level_matrix` were used instead of the top-level `None` placeholders.",
            "- No statistically significant findings are claimed. Seeds are repeated runs of one synthetic specification, not independent datasets.",
            "",
            "## INVENTORY CHECKS",
            "",
            md_table(
                (
                    "Experiment",
                    "Expected",
                    "Observed",
                    "Missing",
                    "Duplicates",
                    "Non-completed",
                ),
                canonical_check_rows,
            ),
            "",
            "The oracle audit has one seed per condition. `artifacts/oracle-audit/` CSV/JSON files are derived summaries cross-checked against the per-seed run, not independent evidence.",
            "",
            "## RESULTS",
            "",
            "Descriptive means by experiment and condition. Blank cells are missing or undefined, not zero.",
            "",
            md_table(
                (
                    "Experiment",
                    "Condition",
                    "n",
                    "Gen cover",
                    "Exec cover",
                    "Clean pass",
                    "False alarm",
                    "Opportunities",
                    "Detected",
                    "Detection",
                    "Detection w/ opp",
                    "FP",
                    "Seconds",
                ),
                condition_rows,
            ),
            "",
            "Full per-metric counts, medians, standard deviations, minima and maxima are in `descriptive_statistics.csv`. Structured deltas against each experiment's stated baseline are in `condition_comparison.json`.",
            "",
            "## CROSS-DATASET COMPARISON",
            "",
            "Only same-condition, same-7-case-ceiling comparisons between Shop and DeskOps are reported below. Differences are descriptive.",
            "",
            md_table(
                (
                    "Condition",
                    "Shop run",
                    "DeskOps run",
                    "Shop pass",
                    "DeskOps pass",
                    "Shop det. w/ opp",
                    "DeskOps det. w/ opp",
                    "Delta det.",
                    "Shop FP",
                    "DeskOps FP",
                    "Descriptive label",
                ),
                cross_rows,
            ),
            "",
            "An independent dataset increases confidence only where the direction is preserved; absolute rates are not attributed to a single variable because schema, fault catalogue, authorization rules and mock state differ.",
            "",
            "## ORACLE AUDIT",
            "",
            "The derived oracle-audit summaries report an equal-budget fair score of 0.4167 versus a canonical full-budget reported score of 0.8333, an inflation of 0.4166. `C10_oracle_too_strong` outranks canonical `C1_full_budget` in the audit ranking, so oracle choice materially affects reported rankings. These are descriptive audit findings from one seed.",
            "",
            "Some conditions generate more cases than the nominal configured ceiling: phase4 C1_schema averages 4.25x its 12-case setting, and Day 8 D7_execution_feedback averages 1.14x its 7-case setting. Generation coverage above 1 is retained as observed rather than clipped.",
            "",
            "## VALIDITY",
            "",
            "See `validity_and_limitations.md` for confirmed, suspected, unresolved and corrected threats. Most importantly: Day 9 R2 annotations were assisted, R1 provenance is not independently verified, and the identical R1/R2 labels are not independent human-validation evidence.",
            "",
            "## VERIFICATION",
            "",
            verification_text,
            "",
            "## FILES",
            "",
            "- `experiment_inventory.csv`",
            "- `descriptive_statistics.csv`",
            "- `cross_dataset_comparison.csv`",
            "- `condition_comparison.json`",
            "- `validity_and_limitations.md`",
            "- `verification_results.json`",
            "- `scripts/day10_statistical_analysis.py`",
            "",
            "## NEXT STEP",
            "",
            "Report these results to the user and wait for approval. Do not write the research paper or start Day 11.",
            "",
        ]
    )


def build_validity_document(comparison: dict[str, Any], inventory: list[dict[str, Any]]) -> str:
    audit = comparison["run_audit"]
    confirmed = [
        (
            "Budget non-equivalence",
            "phase4 and day4/day5 use full budgets; day6/day7/day8 use a 7-case ceiling; oracle audit is full-budget/equal-budget mixed.",
            "Pooling rates across these groups would confound budget with condition.",
            "Comparisons are grouped by experiment and budget scope.",
        ),
        (
            "Oracle variant differences",
            "oracle-audit CSVs show oracle variants and a 0.4166 inflation versus fair equal-budget score.",
            "Detection rankings can change with oracle choice.",
            "Oracle audit is kept separate; oracle_variant is recorded in the inventory.",
        ),
        (
            "No-opportunity faults",
            "Several conditions have zero applicable fault opportunities; no-opportunity faults are recorded separately.",
            "Treating them as misses would understate conditions with narrow case coverage.",
            "Opportunity-aware rates are blank when no opportunity exists.",
        ),
        (
            "Oracle-audit derived summaries",
            "artifacts/oracle-audit contains CSV/JSON summaries derived from the one-seed oracle-day3 run.",
            "Ranking and inflation tables do not show seed variability or all run-level fields.",
            "The per-seed oracle-day3 condition_result.json files are the source of truth; CSVs are cross-checks.",
        ),
        (
            "Provider/model metadata mismatch",
            "phase4 run.json config names openai_compatible/gpt-4o-mini while its notes name local Ollama qwen2.5:1.5b.",
            "The actual provider identity for that historical run is not independently established.",
            "No provider attribution is made beyond the recorded fields.",
        ),
        (
            "Local weak model and synthetic fixtures",
            "Day 6-8 final runs use local qwen2.5:1.5b on small synthetic APIs.",
            "Results do not generalise to stronger models or real APIs.",
            "Findings are scoped to these fixtures and this model.",
        ),
        (
            "Seeds are not independent datasets",
            "All seed grids repeat one specification per experiment.",
            "Dispersion does not justify confidence intervals or significance tests.",
            "Only descriptive statistics are reported.",
        ),
        (
            "Day 6 prompt/schema intervention",
            "Day 6 final report documents schema fixes and a complete C2 schema rerun.",
            "Intermediate C2 figures are not comparable to final C2/C3.",
            "Only the final combined run directory is included.",
        ),
        (
            "Invalid Day 7 ablations",
            "Day 7 report excludes C6 as a runtime no-op and C7 as two-variable confounded.",
            "Including them would invalidate single-variable causal interpretation.",
            "They are excluded from the canonical ablation set.",
        ),
        (
            "Day 8 C8 retries",
            "Day 8 report preserves blocked/time-out C8 attempts; only completed results were merged.",
            "Counting retries as independent runs would duplicate or bias C8.",
            "Retry directories remain excluded.",
        ),
        (
            "Day 9 assisted R2",
            "Day 9 final audit classifies R2 as assisted and not independent.",
            "Agreement statistics are not human inter-reviewer validation.",
            "Day 9 evidence is used only as a validity limitation.",
        ),
        (
            "R1/R2 label identity",
            "Day 9 audit found identical labels in all eight judgment fields.",
            "Kappa 1.0 values reflect shared provenance, not independent agreement.",
            "No human-validated claim is made.",
        ),
        (
            "Undefined precision/recall/F1",
            "Several records have no opportunity faults or no positive predictions.",
            "Zero placeholders would be misleading.",
            "Undefined values are blank in the inventory and excluded from means.",
        ),
        (
            "Dataset version changes",
            "day4-v2 has a different v2 hash from the canonical aligned v2 hash; day4-1 used an intermediate state.",
            "Those runs are not comparable to final aligned v2 results.",
            "Only day4-2 is included as the aligned full-budget v2 reference.",
        ),
        (
            "Nominal ceiling not always binding",
            "phase4 C1_schema has mean generation coverage 4.25 against its 12-case setting; Day 8 D7_execution_feedback has 1.142857 against 7 cases.",
            "Configured budget is not a guaranteed quota; clipping would misstate observed behavior.",
            "Generation coverage is retained above 1 and comparisons stay within experiment/budget scope.",
        ),
    ]
    suspected = [
        (
            "C8 runtime variability",
            "Day 8 C8 runtimes vary widely and required retries/time-outs.",
            "May reflect environment/backend variability rather than condition behavior.",
            "Runtime is reported descriptively; no causal interpretation is attached.",
        ),
        (
            "Shared annotation provenance",
            "R1 and R2 are label-identical across all 28 samples.",
            "May indicate shared drafting or review by one agent/person.",
            "Treated as exploratory only; independent review remains required.",
        ),
    ]
    unresolved = [
        (
            "Independent human validation",
            "Main R2 template is blank; adjudication template is empty; R1 provenance unverified.",
            "The study cannot be described as human-validated.",
            "Requires two genuinely independent reviewers and optional third-reviewer adjudication.",
        ),
        (
            "Actual phase4 provider",
            "Config notes disagree about provider/model identity.",
            "Cannot attribute phase4 LLM differences to a named provider.",
            "Needs original run logs or an independent reproduction.",
        ),
    ]
    corrected = [
        "Excluded superseded audit-final, unaligned/intermediate v2, blocked, smoke and retry run directories.",
        "Used the final combined Day 6 run and its re-run C2 instead of earlier intermediate batches.",
        "Used per-seed condition_result.json as the source of truth.",
        "Preserved missing values as blank and excluded them from descriptive denominators.",
        "Excluded no-opportunity faults from missed detections and left opportunity-aware rates undefined when no opportunity exists.",
        "Separated full-budget, equal-budget and oracle-defect evidence; cross-checked derived oracle summaries against their per-seed run.",
        "Separated Shop v1, Shop v2 and DeskOps comparisons.",
        "Reported no significance tests and no research-paper claims.",
    ]

    def section(title: str, rows: list[tuple[str, str, str, str]]) -> str:
        return "\n".join(
            [
                f"## {title}",
                "",
                md_table(("Threat", "Evidence", "Impact", "Action"), [list(row) for row in rows]),
                "",
            ]
        )

    return "\n".join(
        [
            "# Day 10 Validity and Limitations Audit",
            "",
            f"Canonical per-seed records: {audit['canonical_record_count']}. Inventory rows: {len(inventory)}. Superseded/noncanonical condition records left untouched: {audit['noncanonical_record_count']}.",
            "",
            section("Confirmed", confirmed),
            section("Suspected", suspected),
            section("Unresolved", unresolved),
            "## Corrections Applied",
            "",
            *[f"- {item}" for item in corrected],
            "",
            "## Claim Boundary",
            "",
            "All findings are descriptive within the cited synthetic fixtures, budgets, oracle variants and local model. No statistically significant, generally applicable or human-validated claim is made.",
            "",
        ]
    )


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate Day 10 statistical analysis artifacts")
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=DEFAULT_OUTPUT_DIR,
        help="Directory for generated outputs",
    )
    parser.add_argument(
        "--verification-json",
        type=Path,
        help="Optional JSON file with verification check results",
    )
    args = parser.parse_args()

    output_dir = args.output_dir
    output_dir.mkdir(parents=True, exist_ok=True)
    inventory = build_inventory()
    descriptive = build_descriptive(inventory)
    comparison = build_condition_comparison(inventory, descriptive)
    cross = build_cross_dataset(descriptive)
    verification: dict[str, Any] = {}
    if args.verification_json and args.verification_json.exists():
        verification = read_json(args.verification_json)

    write_csv(output_dir / "experiment_inventory.csv", INVENTORY_FIELDS, inventory)
    write_csv(
        output_dir / "descriptive_statistics.csv",
        (
            "experiment_id",
            "dataset",
            "comparability_scope",
            "condition",
            "metric",
            "n",
            "mean",
            "median",
            "stdev",
            "min",
            "max",
            "missing_count",
            "notes",
        ),
        descriptive,
    )
    write_csv(output_dir / "cross_dataset_comparison.csv", tuple(cross[0].keys()), cross)
    (output_dir / "condition_comparison.json").write_text(
        json.dumps(comparison, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    (output_dir / "DAY10_FINAL_REPORT.md").write_text(
        build_final_report(inventory, descriptive, cross, comparison, verification),
        encoding="utf-8",
    )
    (output_dir / "validity_and_limitations.md").write_text(
        build_validity_document(comparison, inventory), encoding="utf-8"
    )
    print(f"WROTE {output_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
