"""Regression coverage for documented false-positive semantics."""

from __future__ import annotations

from agenticapi.evaluation.metrics import summarize
from agenticapi.models import OracleResult, Outcome, RequestStep, Technique, TestCase


def _case(case_id: str) -> TestCase:
    return TestCase(
        case_id=case_id,
        operation_id="get_product",
        technique=Technique.FUNCTIONAL,
        steps=[RequestStep(method="GET", path="/products/p1")],
    )


def _always_exercises(_case_dict: dict, _fault_id: str) -> bool:
    return True


def test_false_positive_requires_undetected_fault() -> None:
    cases = [_case("a"), _case("b")]
    clean = [
        OracleResult(case_id="a", outcome=Outcome.PASS),
        OracleResult(case_id="b", outcome=Outcome.FAIL),
    ]
    faults = {
        "F01": [
            OracleResult(case_id="a", outcome=Outcome.FAIL),
            OracleResult(case_id="b", outcome=Outcome.FAIL),
        ],
        "F02": [
            OracleResult(case_id="a", outcome=Outcome.PASS),
            OracleResult(case_id="b", outcome=Outcome.FAIL),
        ],
    }
    metrics = summarize(
        clean,
        faults,
        eligible_fault_ids=["F01", "F02"],
        cases=cases,
        exercises_fault=_always_exercises,
    )
    matrix = metrics["fault_level_matrix"]
    assert metrics["detected_faults"] == ["F01"]
    assert metrics["fault_details"]["F01"]["clean_fail_case_ids"] == ["b"]
    assert matrix["tp"] == 1
    assert matrix["fp"] == 1
    assert matrix["tn"] == 1
    assert matrix["fn"] == 1
    assert matrix["precision"] == 0.5
    assert matrix["recall"] == 0.5
    assert matrix["f1"] == 0.5


def test_no_false_positive_when_detected_fault_has_clean_failure() -> None:
    cases = [_case("a"), _case("b")]
    clean = [
        OracleResult(case_id="a", outcome=Outcome.PASS),
        OracleResult(case_id="b", outcome=Outcome.FAIL),
    ]
    faults = {
        "F01": [
            OracleResult(case_id="a", outcome=Outcome.FAIL),
            OracleResult(case_id="b", outcome=Outcome.FAIL),
        ],
    }
    metrics = summarize(
        clean,
        faults,
        eligible_fault_ids=["F01"],
        cases=cases,
        exercises_fault=_always_exercises,
    )
    matrix = metrics["fault_level_matrix"]
    assert metrics["detected_faults"] == ["F01"]
    assert matrix["fp"] == 0
    assert matrix["precision"] == 1.0
    assert matrix["f1"] == 1.0


def test_undefined_ground_truth_remains_distinct_from_zero() -> None:
    case = _case("a")
    metrics = summarize(
        [OracleResult(case_id="a", outcome=Outcome.PASS)],
        {"F01": [OracleResult(case_id="a", outcome=Outcome.PASS)]},
        eligible_fault_ids=["F01"],
        cases=[case],
        exercises_fault=lambda _case_dict, _fault_id: False,
    )
    matrix = metrics["fault_level_matrix"]
    details = metrics["fault_details"]["F01"]
    assert details["ground_truth_observed"] is None
    assert details["oracle_gap"] is None
    assert details["spurious_detection"] is None
    assert matrix["opportunity_faults"] == 0
    assert matrix["tp"] == 0
    assert matrix["fp"] == 0
    assert matrix["tn"] == 0
    assert matrix["fn"] == 0
    assert matrix["precision"] == 0.0
    assert matrix["recall"] == 0.0
    assert matrix["f1"] == 0.0
    assert matrix["accuracy"] == 0.0


def test_zero_denominators_keep_zero_rates() -> None:
    case = _case("a")
    metrics = summarize(
        [OracleResult(case_id="a", outcome=Outcome.PASS)],
        {"F01": [OracleResult(case_id="a", outcome=Outcome.PASS)]},
        eligible_fault_ids=["F01"],
        cases=[case],
        exercises_fault=_always_exercises,
    )
    matrix = metrics["fault_level_matrix"]
    assert matrix["opportunity_faults"] == 1
    assert matrix["tp"] == 0
    assert matrix["fp"] == 0
    assert matrix["tn"] == 1
    assert matrix["fn"] == 1
    assert matrix["precision"] == 0.0
    assert matrix["recall"] == 0.0
    assert matrix["f1"] == 0.0
    assert matrix["accuracy"] == 0.5


def test_error_and_invalid_outcomes_stay_separate_from_false_positives() -> None:
    cases = [_case("a"), _case("b")]
    clean = [
        OracleResult(case_id="a", outcome=Outcome.PASS),
        OracleResult(case_id="b", outcome=Outcome.PASS),
    ]
    faults = {
        "F01": [
            OracleResult(case_id="a", outcome=Outcome.FAIL),
            OracleResult(case_id="b", outcome=Outcome.ERROR),
        ],
        "F02": [
            OracleResult(case_id="a", outcome=Outcome.PASS),
            OracleResult(case_id="b", outcome=Outcome.INVALID_TEST),
        ],
    }
    metrics = summarize(
        clean,
        faults,
        eligible_fault_ids=["F01", "F02"],
        cases=cases,
        exercises_fault=_always_exercises,
    )
    matrix = metrics["fault_level_matrix"]
    pair_counts = metrics["case_pairs"]
    assert metrics["detected_faults"] == ["F01"]
    assert matrix["fp"] == 0
    assert matrix["tp"] == 1
    assert matrix["fn"] == 1
    assert pair_counts["errors"] == 1
    assert pair_counts["invalid"] == 1
