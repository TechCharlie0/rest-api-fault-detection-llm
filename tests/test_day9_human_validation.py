"""Day 9 human-validation infrastructure tests using synthetic annotations only."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from agenticapi.evaluation.human_validation import (
    ADJUDICATION_FIELDS,
    ANNOTATION_FIELDS,
    BLINDED_FIELDS,
    REVIEWER_FIELDS,
    NoHumanDataError,
    analyze_annotations,
    cohen_kappa,
    compute_agreement,
    scan_for_forbidden_tokens,
    validate_sample_ids,
    write_annotation_template,
    write_csv,
)

ROOT = Path(__file__).resolve().parents[1]
PACKAGE = ROOT / "artifacts/day9-human-validation/blinded_review_package"
PRIVATE_MAPPING = ROOT / "artifacts/day9-human-validation/sample_mapping_private.csv"
CONTRACTS = {
    "API-A": PACKAGE / "api_a_openapi.json",
    "API-B": PACKAGE / "api_b_openapi.json",
}


def test_annotation_and_blinded_schemas() -> None:
    assert REVIEWER_FIELDS[:2] == ["sample_id", "reviewer_id"]
    assert set(ANNOTATION_FIELDS) <= set(REVIEWER_FIELDS)
    assert "condition" not in BLINDED_FIELDS
    assert "detected_fault" not in BLINDED_FIELDS
    assert "source_dir" not in BLINDED_FIELDS
    assert set(PACKAGE.glob("*.csv"))


def test_stable_sample_ids_and_duplicate_detection(tmp_path: Path) -> None:
    write_annotation_template(tmp_path / "r1.csv", ["HV-0001", "HV-0002"])
    assert not validate_sample_ids(["HV-0001", "HV-0002"])
    errors = validate_sample_ids(["HV-0001", "HV-0001", "bad-id"])
    assert any("duplicate" in error for error in errors)
    assert any("invalid" in error for error in errors)


def test_blinded_package_has_no_provenance_leakage() -> None:
    paths = sorted(path for path in PACKAGE.iterdir() if path.is_file())
    tokens = [
        "C1_schema",
        "C1R_randomized",
        "C3_multi_llm",
        "C4_no_planner",
        "C5_no_validator",
        "C8_status_oracle",
        "D7_no_repair",
        "D7_execution_feedback",
        "F01",
        "F02",
        "F03",
        "F04",
        "F05",
        "F06",
        "F07",
        "F08",
        "F09",
        "F10",
        "F11",
        "F12",
        "L01",
        "L02",
        "L03",
        "L04",
        "L05",
        "L06",
        "detected_fault",
        "ground_truth",
        "source_dir",
        "artifacts/",
        "sample_mapping_private.csv",
        "seed-",
        "day7-ablation",
        "day8-second-dataset",
        "20261121T065022Z",
        "20261121T125027Z",
        "Shop",
        "shop_openapi3",
        "DeskOps",
        "deskops_openapi3",
        "Facilities",
        "x-agenticapi",
        "deskAuth",
        "desk-session",
        "desk-key",
    ]
    assert scan_for_forbidden_tokens(paths, tokens) == []


def test_blinded_contracts_exist_and_are_labeled() -> None:
    for label, path in CONTRACTS.items():
        assert path.is_file()
        data = json.loads(path.read_text(encoding="utf-8"))
        assert data["openapi"].startswith("3.")
        assert data["info"]["title"] == label
        assert data["paths"]


def test_reviewer_docs_reference_matching_contracts() -> None:
    texts = [
        (PACKAGE / "README.md").read_text(encoding="utf-8"),
        (PACKAGE / "reviewer_instructions.md").read_text(encoding="utf-8"),
    ]
    for text in texts:
        assert "API-A" in text
        assert "api_a_openapi.json" in text
        assert "API-B" in text
        assert "api_b_openapi.json" in text


def test_private_mapping_remains_outside_blinded_package() -> None:
    assert not (PACKAGE / PRIVATE_MAPPING.name).exists()
    if PRIVATE_MAPPING.is_file():
        assert PRIVATE_MAPPING.parent != PACKAGE


def test_missing_and_unclear_annotations_are_excluded_from_agreement() -> None:
    first = [
        {"sample_id": "HV-0001", "case_validity": "VALID"},
        {"sample_id": "HV-0002", "case_validity": ""},
        {"sample_id": "HV-0003", "case_validity": "UNCLEAR"},
    ]
    second = [
        {"sample_id": "HV-0001", "case_validity": "VALID"},
        {"sample_id": "HV-0002", "case_validity": "VALID"},
        {"sample_id": "HV-0003", "case_validity": "INVALID"},
    ]
    stats = compute_agreement(first, second)["fields"]["case_validity"]
    assert stats["n"] == 1
    assert stats["raw_agreement"] == 1.0
    assert stats["kappa"] is None
    assert stats["missing_pairs"] == 1
    assert stats["unclear_or_not_applicable_pairs"] == 1


def test_cohen_kappa_known_synthetic_inputs() -> None:
    assert cohen_kappa([("YES", "YES"), ("YES", "YES"), ("NO", "NO"), ("NO", "NO")])["kappa"] == 1.0
    assert cohen_kappa([("YES", "YES"), ("YES", "NO"), ("NO", "YES"), ("NO", "NO")])["kappa"] == 0.0
    assert cohen_kappa([("YES", "YES"), ("YES", "YES")])["kappa"] is None


def test_empty_templates_never_produce_human_results(tmp_path: Path) -> None:
    write_annotation_template(tmp_path / "r1.csv", ["HV-0001", "HV-0002"])
    write_annotation_template(tmp_path / "r2.csv", ["HV-0001", "HV-0002"])
    with pytest.raises(NoHumanDataError):
        analyze_annotations(tmp_path / "r1.csv", tmp_path / "r2.csv")
    assert not (tmp_path / "annotation_analysis.json").exists()


def test_analysis_handles_filled_rows_and_pending_adjudication(tmp_path: Path) -> None:
    rows1 = [
        {
            "sample_id": "HV-0001",
            "reviewer_id": "SYNTH-R1",
            **{field: "" for field in ANNOTATION_FIELDS},
        }
        for _ in range(1)
    ]
    rows2 = [
        {
            "sample_id": "HV-0001",
            "reviewer_id": "SYNTH-R2",
            **{field: "" for field in ANNOTATION_FIELDS},
        }
        for _ in range(1)
    ]
    for row in (rows1[0], rows2[0]):
        row["case_validity"] = "VALID"
        row["expected_result_correctness"] = "CORRECT"
    write_csv(tmp_path / "r1.csv", REVIEWER_FIELDS, rows1)
    write_csv(tmp_path / "r2.csv", REVIEWER_FIELDS, rows2)
    write_csv(tmp_path / "adj.csv", ADJUDICATION_FIELDS, [])
    result = analyze_annotations(tmp_path / "r1.csv", tmp_path / "r2.csv", tmp_path / "adj.csv")
    assert result["human_annotations_received"] is True
    assert result["analysis"]["sample_count"] == 1
    assert result["adjudication"] == {"status": "PENDING"}
