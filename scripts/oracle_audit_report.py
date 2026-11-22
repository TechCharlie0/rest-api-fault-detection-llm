"""Generate oracle-audit ranking and score-inflation tables."""

from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path
from typing import Any


def _load_summary(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def _write_csv(path: Path, fields: list[str], rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def main() -> int:
    parser = argparse.ArgumentParser(description="Summarize an oracle reliability audit run")
    parser.add_argument("summary", type=Path, help="summary.json from an agenticapi run")
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("artifacts/oracle-audit"),
        help="directory for generated tables",
    )
    args = parser.parse_args()

    summary = _load_summary(args.summary)
    conditions: dict[str, Any] = summary["conditions"]
    rows: list[dict[str, Any]] = []
    for condition_id, data in conditions.items():
        rows.append(
            {
                "condition": condition_id,
                "oracle_variant": data.get("oracle_variant", "canonical"),
                "audit_group": data.get("audit_group", ""),
                "cases_executed": data.get("cases_executed_mean", 0),
                "pass_rate": data.get("pass_rate_mean", 0),
                "clean_false_alarm_rate": data.get("clean_false_alarm_rate_mean", 0),
                "faults_detected": data.get("faults_detected_mean", 0),
                "detection_rate": data.get("fault_detection_rate_mean", 0),
            }
        )

    ranked = sorted(rows, key=lambda row: (-float(row["detection_rate"]), row["condition"]))
    for index, row in enumerate(ranked, start=1):
        row["rank"] = index

    canonical_score = next(
        (float(row["detection_rate"]) for row in rows if row["condition"] == "C1_full_budget"),
        max(float(row["detection_rate"]) for row in rows if row["oracle_variant"] == "canonical"),
    )
    fair_score = next(
        (float(row["detection_rate"]) for row in rows if row["condition"] == "C1_equal_budget"),
        canonical_score,
    )

    inflation_rows: list[dict[str, Any]] = []
    for row in ranked:
        score = float(row["detection_rate"])
        inflation_rows.append(
            {
                "condition": row["condition"],
                "oracle_variant": row["oracle_variant"],
                "detection_rate": score,
                "canonical_full_budget_score": canonical_score,
                "equal_budget_fair_score": fair_score,
                "delta_vs_canonical": round(score - canonical_score, 4),
                "inflation_vs_fair": round(score - fair_score, 4),
                "canonical_reported_minus_fair": round(canonical_score - fair_score, 4),
            }
        )

    full_budget_rank = next(
        row["rank"] for row in ranked if row["condition"] == "C1_full_budget"
    )
    reversal_rows: list[dict[str, Any]] = []
    for row in ranked:
        if row["oracle_variant"] == "canonical":
            continue
        rank = int(row["rank"])
        reversal_rows.append(
            {
                "condition": row["condition"],
                "oracle_variant": row["oracle_variant"],
                "detection_rate": row["detection_rate"],
                "rank_in_audit": rank,
                "canonical_full_budget_rank": full_budget_rank,
                "ranking_reversal": rank < full_budget_rank,
            }
        )

    args.output_dir.mkdir(parents=True, exist_ok=True)
    _write_csv(
        args.output_dir / "ranking_comparison.csv",
        [
            "rank",
            "condition",
            "oracle_variant",
            "audit_group",
            "cases_executed",
            "pass_rate",
            "clean_false_alarm_rate",
            "faults_detected",
            "detection_rate",
        ],
        ranked,
    )
    _write_csv(
        args.output_dir / "score_inflation.csv",
        [
            "condition",
            "oracle_variant",
            "detection_rate",
            "canonical_full_budget_score",
            "equal_budget_fair_score",
            "delta_vs_canonical",
            "inflation_vs_fair",
            "canonical_reported_minus_fair",
        ],
        inflation_rows,
    )
    reversal_path = args.output_dir / "ranking_reversals.json"
    reversal_path.write_text(json.dumps(reversal_rows, indent=2, sort_keys=True), encoding="utf-8")

    print(
        json.dumps(
            {
                "canonical_full_budget_score": canonical_score,
                "equal_budget_fair_score": fair_score,
                "ranking_reversals": sum(1 for row in reversal_rows if row["ranking_reversal"]),
                "output_dir": str(args.output_dir),
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
