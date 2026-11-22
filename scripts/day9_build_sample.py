"""Build a blinded Day 9 review sample from real Day 7 and Day 8 artifacts."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from agenticapi.evaluation.human_validation import (
    ADJUDICATION_FIELDS,
    write_annotation_template,
    write_csv,
)

ROOT = Path(__file__).resolve().parents[1]
DAY7 = ROOT / "artifacts/day7-ablation/runs/20261121T065022Z-day7-ablation"
DAY8 = ROOT / "artifacts/day8-second-dataset/runs/20261121T125027Z-day8-second-dataset"

SLOTS = [
    ("HV-0001", "day7", "C3_multi_llm", 1, "clean_pass"),
    ("HV-0002", "day7", "C3_multi_llm", 1, "invalid_case"),
    ("HV-0003", "day7", "C4_no_planner", 2, "detected_fault"),
    ("HV-0004", "day7", "C4_no_planner", 1, "incomplete_assertions"),
    ("HV-0005", "day7", "C4_no_planner", 1, "clean_fail"),
    ("HV-0006", "day7", "C5_no_validator", 1, "clean_fail"),
    ("HV-0007", "day7", "C5_no_validator", 1, "invalid_case"),
    ("HV-0008", "day7", "C5_no_validator", 1, "clean_pass"),
    ("HV-0009", "day7", "C8_status_oracle", 1, "clean_pass"),
    ("HV-0010", "day7", "C8_status_oracle", 1, "invalid_case"),
    ("HV-0011", "day7", "D7_execution_feedback", 1, "clean_pass"),
    ("HV-0012", "day7", "D7_execution_feedback", 1, "invalid_case"),
    ("HV-0013", "day7", "D7_no_repair", 1, "clean_pass"),
    ("HV-0014", "day7", "D7_no_repair", 1, "invalid_case"),
    ("HV-0015", "day8", "C1_schema", 1, "clean_pass"),
    ("HV-0016", "day8", "C1_schema", 1, "detected_fault"),
    ("HV-0017", "day8", "C1R_randomized", 1, "clean_pass"),
    ("HV-0018", "day8", "C1R_randomized", 1, "detected_fault"),
    ("HV-0019", "day8", "C3_multi_llm", 1, "clean_pass"),
    ("HV-0020", "day8", "C3_multi_llm", 1, "clean_fail"),
    ("HV-0021", "day8", "C3_multi_llm", 1, "detected_fault"),
    ("HV-0022", "day8", "C4_no_planner", 1, "clean_pass"),
    ("HV-0023", "day8", "C4_no_planner", 1, "detected_fault"),
    ("HV-0024", "day8", "C5_no_validator", 1, "clean_fail"),
    ("HV-0025", "day8", "C8_status_oracle", 1, "clean_fail"),
    ("HV-0026", "day8", "D7_no_repair", 1, "clean_fail"),
    ("HV-0027", "day8", "D7_execution_feedback", 1, "clean_pass"),
    ("HV-0028", "day8", "D7_execution_feedback", 1, "detected_fault"),
]

SOURCE = {
    "day7": ("Shop v2", "API-A", DAY7),
    "day8": ("DeskOps", "API-B", DAY8),
}

BLINDED_FIELDS = [
    "sample_id",
    "api_fixture",
    "case_title",
    "operation_summary",
    "request_steps_json",
    "assertions_json",
    "expected_status",
    "run_a_outcome",
    "run_a_status_codes",
    "run_b_available",
    "run_b_outcome",
    "run_b_status_codes",
    "evidence_notes",
]

MAPPING_FIELDS = [
    "sample_id",
    "dataset",
    "condition",
    "seed",
    "case_id",
    "sample_category",
    "source_dir",
    "source_case_file",
    "fault_id",
    "automated_clean_outcome",
    "automated_fault_outcome",
    "automated_detected_faults",
]


def load(seed_dir: Path, name: str, default: Any) -> Any:
    path = seed_dir / name
    if not path.exists():
        return default
    return json.loads(path.read_text(encoding="utf-8"))


def status_codes(entries: list[dict[str, Any]], case_id: str) -> str:
    for entry in entries:
        if entry.get("case_id") != case_id:
            continue
        record = entry.get("record", {})
        codes = [step.get("status_code") for step in record.get("steps", [])]
        return json.dumps(codes)
    return ""


def compact(value: Any) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"))


def candidates(
    seed_dir: Path, category: str, used: set[tuple[str, str, int, str]]
) -> list[dict[str, Any]]:
    cases = load(seed_dir, "cases_executable.json", [])
    clean = {item["case_id"]: item for item in load(seed_dir, "clean_results.json", [])}
    clean_exec = load(seed_dir, "clean_execution.json", [])
    faults = load(seed_dir, "fault_results.json", {})
    fault_exec = load(seed_dir, "fault_execution.json", {})
    result = load(seed_dir, "condition_result.json", {})
    detected = result.get("metrics", {}).get("detected_faults", []) or []
    key_prefix = str(seed_dir.parent.parent.relative_to(ROOT))
    condition = seed_dir.parent.name
    seed = int(seed_dir.name.split("-")[1])
    output: list[dict[str, Any]] = []

    def case_key(case_id: str) -> tuple[str, str, int, str]:
        return (key_prefix, condition, seed, case_id)

    if category == "invalid_case":
        for case, errors in load(seed_dir, "validation.json", {}).get("invalid", []):
            case_id = case["case_id"]
            if case_key(case_id) in used:
                continue
            output.append({"case": case, "fault_id": "", "errors": errors})
    elif category == "incomplete_assertions":
        for case in cases:
            case_id = case["case_id"]
            if case_key(case_id) in used or case.get("assertions"):
                continue
            output.append({"case": case, "fault_id": "", "errors": []})
    elif category == "detected_fault":
        for fault_id in detected:
            for item in faults.get(fault_id, []):
                case_id = item["case_id"]
                if case_key(case_id) in used:
                    continue
                if (
                    clean.get(case_id, {}).get("outcome") == "PASS"
                    and item.get("outcome") == "FAIL"
                ):
                    output.append(
                        {
                            "case": next((c for c in cases if c["case_id"] == case_id), None),
                            "fault_id": fault_id,
                            "errors": [],
                            "fault_run": item,
                            "fault_exec": fault_exec.get(fault_id, []),
                        }
                    )
                    break
            if output:
                break
    else:
        wanted = "PASS" if category == "clean_pass" else "FAIL"
        for case in cases:
            case_id = case["case_id"]
            if case_key(case_id) in used or clean.get(case_id, {}).get("outcome") != wanted:
                continue
            output.append({"case": case, "fault_id": "", "errors": [], "clean_exec": clean_exec})
    return [item for item in output if item.get("case") is not None]


def neutral_fault_run(seed_dir: Path, case_id: str, clean_outcome: str) -> tuple[str, str, str]:
    faults = load(seed_dir, "fault_results.json", {})
    fault_exec = load(seed_dir, "fault_execution.json", {})
    for entries in faults.values():
        for entry in entries:
            if entry.get("case_id") == case_id and entry.get("outcome") == clean_outcome:
                for fault_id, records in fault_exec.items():
                    if any(record.get("case_id") == case_id for record in records):
                        return fault_id, entry.get("outcome", ""), status_codes(records, case_id)
    return "", "", ""


def build_blinded_row(
    sample_id: str, api: str, category: str, candidate: dict[str, Any], seed_dir: Path
) -> dict[str, str]:
    case = candidate["case"]
    case_id = case["case_id"]
    clean_results = {item["case_id"]: item for item in load(seed_dir, "clean_results.json", [])}
    clean_outcome_info = clean_results.get(case_id)
    clean_outcome = (
        clean_outcome_info.get("outcome", "NOT_EXECUTED") if clean_outcome_info else "NOT_EXECUTED"
    )
    clean_exec = load(seed_dir, "clean_execution.json", [])
    if category == "detected_fault":
        fault_outcome = candidate["fault_run"].get("outcome", "")
        fault_codes = status_codes(candidate["fault_exec"], case_id)
        evidence = "Run B records a hidden server variant. Judge whether the case's Run B result reflects a genuine API contract violation."
    elif clean_outcome in {"PASS", "FAIL"}:
        _, fault_outcome, fault_codes = neutral_fault_run(seed_dir, case_id, clean_outcome)
        if fault_outcome:
            evidence = "Two recorded server runs are shown without labels; compare the assertions and status codes."
        else:
            evidence = "Only one executed server run is available for this case."
        if clean_outcome == "FAIL":
            messages = clean_outcome_info.get("messages", []) if clean_outcome_info else []
            evidence += " Run A assertion messages: " + " | ".join(messages)
    else:
        fault_outcome = ""
        fault_codes = ""
        evidence = "Validation errors: " + " | ".join(
            str(error) for error in candidate.get("errors", [])
        )
    return {
        "sample_id": sample_id,
        "api_fixture": api,
        "case_title": case_id,
        "operation_summary": str(case.get("operation_id", "")),
        "request_steps_json": compact(case.get("steps", [])),
        "assertions_json": compact(case.get("assertions", [])),
        "expected_status": ""
        if case.get("expected_status") is None
        else str(case["expected_status"]),
        "run_a_outcome": clean_outcome,
        "run_a_status_codes": status_codes(clean_exec, case_id),
        "run_b_available": "YES" if fault_outcome else "NO",
        "run_b_outcome": fault_outcome,
        "run_b_status_codes": fault_codes,
        "evidence_notes": evidence,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Build the blinded Day 9 human-validation sample")
    parser.add_argument("--output-dir", type=Path, default=ROOT / "artifacts/day9-human-validation")
    args = parser.parse_args()
    output = args.output_dir
    package = output / "blinded_review_package"
    package.mkdir(parents=True, exist_ok=True)

    used: set[tuple[str, str, int, str]] = set()
    blinded_rows: list[dict[str, str]] = []
    mapping_rows: list[dict[str, Any]] = []
    selected: list[dict[str, Any]] = []
    skipped: list[dict[str, Any]] = []

    for sample_id, dataset, condition, seed, category in SLOTS:
        dataset_name, api, base = SOURCE[dataset]
        seed_dir = base / condition / f"seed-{seed}"
        matches = candidates(seed_dir, category, used)
        if not matches:
            skipped.append(
                {
                    "sample_id": sample_id,
                    "dataset": dataset,
                    "condition": condition,
                    "seed": seed,
                    "category": category,
                }
            )
            continue
        candidate = matches[0]
        case = candidate["case"]
        case_id = case["case_id"]
        used.add((str(seed_dir.parent.parent.relative_to(ROOT)), condition, seed, case_id))
        blinded_rows.append(build_blinded_row(sample_id, api, category, candidate, seed_dir))
        result = load(seed_dir, "condition_result.json", {})
        mapping_rows.append(
            {
                "sample_id": sample_id,
                "dataset": dataset_name,
                "condition": condition,
                "seed": seed,
                "case_id": case_id,
                "sample_category": category,
                "source_dir": str(seed_dir.relative_to(ROOT)),
                "source_case_file": str((seed_dir / "cases_executable.json").relative_to(ROOT)),
                "fault_id": candidate.get("fault_id", ""),
                "automated_clean_outcome": load(seed_dir, "clean_results.json", [])
                and next(
                    (
                        item.get("outcome", "")
                        for item in load(seed_dir, "clean_results.json", [])
                        if item.get("case_id") == case_id
                    ),
                    "",
                ),
                "automated_fault_outcome": candidate.get("fault_run", {}).get("outcome", ""),
                "automated_detected_faults": compact(
                    result.get("metrics", {}).get("detected_faults", []) or []
                ),
            }
        )
        selected.append(
            {
                "sample_id": sample_id,
                "dataset": dataset,
                "condition": condition,
                "seed": seed,
                "category": category,
                "case_id": case_id,
            }
        )

    write_csv(package / "blinded_sample.csv", BLINDED_FIELDS, blinded_rows)
    write_annotation_template(
        package / "reviewer1_template.csv", [row["sample_id"] for row in blinded_rows]
    )
    write_annotation_template(
        package / "reviewer2_template.csv", [row["sample_id"] for row in blinded_rows]
    )
    write_csv(package / "adjudication_template.csv", ADJUDICATION_FIELDS, [])
    write_csv(output / "sample_mapping_private.csv", MAPPING_FIELDS, mapping_rows)

    from collections import Counter

    log = {
        "sample_count": len(blinded_rows),
        "slots_defined": len(SLOTS),
        "selected_by_dataset": dict(Counter(item["dataset"] for item in selected)),
        "selected_by_condition": dict(Counter(item["condition"] for item in selected)),
        "selected_by_category": dict(Counter(item["category"] for item in selected)),
        "selected": selected,
        "skipped": skipped,
        "limitations": [
            "Day 7 and Day 8 canonical runs contain no single-LLM condition; no single-LLM case was sampled.",
            "Day 8 has no validation-invalid or assertion-empty cases; invalid/incomplete samples are from Day 7 only.",
            "Samples are from fixed seeds 1 and 2 and are a purposeive review set, not a probability sample or population estimate.",
        ],
    }
    (output / "sampling_log.json").write_text(json.dumps(log, indent=2) + "\n", encoding="utf-8")
    print("sample_count", len(blinded_rows))
    print("by_dataset", log["selected_by_dataset"])
    print("by_category", log["selected_by_category"])
    print("skipped", len(skipped))


if __name__ == "__main__":
    main()
