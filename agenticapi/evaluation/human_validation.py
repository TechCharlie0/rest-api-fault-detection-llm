"""Utilities for the Day 9 blinded human-validation workflow."""

from __future__ import annotations

import csv
import re
from collections import Counter
from pathlib import Path
from typing import Any

SAMPLE_ID_PATTERN = re.compile(r"^HV-\d{4}$")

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

ANNOTATION_FIELDS = [
    "case_validity",
    "operation_input_validity",
    "assertion_correctness",
    "expected_result_correctness",
    "run_b_failure_genuine",
    "false_positive_classification",
    "overall_quality",
    "confidence",
    "comments_evidence",
]

ANNOTATION_JUDGMENT_FIELDS = [
    "case_validity",
    "operation_input_validity",
    "assertion_correctness",
    "expected_result_correctness",
    "run_b_failure_genuine",
    "false_positive_classification",
    "overall_quality",
]

REVIEWER_FIELDS = ["sample_id", "reviewer_id", *ANNOTATION_FIELDS]

ADJUDICATION_FIELDS = [
    "sample_id",
    "field",
    "adjudicated_label",
    "adjudicator_ids",
    "consensus_reached",
    "notes",
]

NON_COMPARABLE_LABELS = {"", "UNCLEAR", "NOT_APPLICABLE", "N/A", "NA"}


class NoHumanDataError(RuntimeError):
    """Raised when annotation files contain no genuine reviewer judgments."""


def validate_sample_ids(sample_ids: list[str]) -> list[str]:
    errors: list[str] = []
    for sample_id in sample_ids:
        if not SAMPLE_ID_PATTERN.match(sample_id):
            errors.append(f"invalid sample_id: {sample_id!r}")
    duplicates = [item for item, count in Counter(sample_ids).items() if count > 1]
    for sample_id in duplicates:
        errors.append(f"duplicate sample_id: {sample_id}")
    return errors


def read_csv(path: Path, expected_fields: list[str]) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames != expected_fields:
            raise ValueError(
                f"unexpected CSV header in {path.name}: {reader.fieldnames!r}; "
                f"expected {expected_fields!r}"
            )
        return [dict(row) for row in reader]


def write_csv(path: Path, fields: list[str], rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def write_annotation_template(path: Path, sample_ids: list[str]) -> None:
    errors = validate_sample_ids(sample_ids)
    if errors:
        raise ValueError("; ".join(errors))
    rows = [
        {"sample_id": sample_id, "reviewer_id": "", **{field: "" for field in ANNOTATION_FIELDS}}
        for sample_id in sample_ids
    ]
    write_csv(path, REVIEWER_FIELDS, rows)


def annotation_filled(row: dict[str, str]) -> bool:
    return any(str(row.get(field, "")).strip() for field in ANNOTATION_JUDGMENT_FIELDS)


def is_comparable(value: str) -> bool:
    return str(value).strip().upper() not in NON_COMPARABLE_LABELS


def cohen_kappa(pairs: list[tuple[str, str]]) -> dict[str, Any]:
    total = len(pairs)
    if total == 0:
        return {
            "n": 0,
            "observed_agreement": None,
            "expected_agreement": None,
            "kappa": None,
            "note": "no comparable pairs",
        }
    observed = sum(first == second for first, second in pairs) / total
    first_counts = Counter(first for first, _ in pairs)
    second_counts = Counter(second for _, second in pairs)
    categories = sorted(set(first_counts) | set(second_counts))
    expected = sum(
        (first_counts[category] / total) * (second_counts[category] / total)
        for category in categories
    )
    denominator = 1.0 - expected
    if denominator == 0:
        return {
            "n": total,
            "observed_agreement": round(observed, 4),
            "expected_agreement": round(expected, 4),
            "kappa": None,
            "note": "undefined: both reviewers used a single category",
        }
    return {
        "n": total,
        "observed_agreement": round(observed, 4),
        "expected_agreement": round(expected, 4),
        "kappa": round((observed - expected) / denominator, 4),
        "categories": categories,
    }


def confusion_summary(pairs: list[tuple[str, str]]) -> dict[str, int]:
    return {
        f"{first}->{second}": count for (first, second), count in sorted(Counter(pairs).items())
    }


def compute_agreement(
    reviewer1_rows: list[dict[str, str]], reviewer2_rows: list[dict[str, str]]
) -> dict[str, Any]:
    first_by_id = {row["sample_id"]: row for row in reviewer1_rows}
    second_by_id = {row["sample_id"]: row for row in reviewer2_rows}
    if set(first_by_id) != set(second_by_id):
        raise ValueError("reviewer sample_id sets differ")
    errors = validate_sample_ids(list(first_by_id))
    if errors:
        raise ValueError("; ".join(errors))

    fields: dict[str, Any] = {}
    for field in ANNOTATION_JUDGMENT_FIELDS:
        comparable: list[tuple[str, str]] = []
        missing = 0
        uncertain = 0
        for sample_id in sorted(first_by_id):
            first = str(first_by_id[sample_id].get(field, "")).strip().upper()
            second = str(second_by_id[sample_id].get(field, "")).strip().upper()
            if not first or not second:
                missing += 1
                continue
            if first in NON_COMPARABLE_LABELS or second in NON_COMPARABLE_LABELS:
                uncertain += 1
                continue
            comparable.append((first, second))
        stats = cohen_kappa(comparable)
        stats["raw_agreement"] = (
            round(sum(a == b for a, b in comparable) / len(comparable), 4) if comparable else None
        )
        stats["missing_pairs"] = missing
        stats["unclear_or_not_applicable_pairs"] = uncertain
        stats["confusion"] = confusion_summary(comparable)
        fields[field] = stats
    return {
        "status": "HUMAN_ANALYSIS",
        "sample_count": len(first_by_id),
        "fields": fields,
        "confidence_intervals": "not reported: small sample and class imbalance",
    }


def analyze_annotations(
    reviewer1_path: Path,
    reviewer2_path: Path,
    adjudication_path: Path | None = None,
) -> dict[str, Any]:
    first_rows = read_csv(reviewer1_path, REVIEWER_FIELDS)
    second_rows = read_csv(reviewer2_path, REVIEWER_FIELDS)
    if not first_rows or not second_rows:
        raise NoHumanDataError("annotation templates contain no rows")
    if not any(annotation_filled(row) for row in first_rows) or not any(
        annotation_filled(row) for row in second_rows
    ):
        raise NoHumanDataError("annotation templates contain no reviewer judgments")
    result: dict[str, Any] = {
        "human_annotations_received": True,
        "reviewer1_file": reviewer1_path.name,
        "reviewer2_file": reviewer2_path.name,
        "analysis": compute_agreement(first_rows, second_rows),
        "adjudication": {"status": "PENDING"},
    }
    if adjudication_path is not None and adjudication_path.exists():
        rows = read_csv(adjudication_path, ADJUDICATION_FIELDS)
        if rows:
            result["adjudication"] = {
                "status": "RECEIVED",
                "records": len(rows),
                "fields": dict(Counter(row["field"] for row in rows)),
            }
    return result


def scan_for_forbidden_tokens(paths: list[Path], tokens: list[str]) -> list[str]:
    findings: list[str] = []
    for path in paths:
        text = path.read_text(encoding="utf-8")
        for token in tokens:
            if re.search(token, text, flags=re.IGNORECASE):
                findings.append(f"{path.name}: {token}")
    return findings
