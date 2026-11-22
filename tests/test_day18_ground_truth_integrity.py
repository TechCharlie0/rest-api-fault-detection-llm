from agenticapi.evaluation.deskops_domain import deskops_observed_fault_signature
from agenticapi.evaluation.ground_truth import (
    differential_ground_truth,
    observed_fault_signature,
)


def _case(method: str, path: str, **extra: object) -> dict[str, object]:
    return {"steps": [{"method": method, "path": path, **extra}]}


def _record(**response: object) -> dict[str, object]:
    return {"steps": [response]}


def test_shop_missing_status_is_unresolved_not_false() -> None:
    case = _case("GET", "/products/p1")
    incomplete = _record(body={"name": "p1", "price": 1, "stock": 1})
    assert observed_fault_signature(case, incomplete, "F01") is None


def test_shop_complete_negative_status_stays_false() -> None:
    case = _case("GET", "/products/p1")
    clean = _record(status_code=200, body={"name": "p1", "price": 1, "stock": 1})
    assert observed_fault_signature(case, clean, "F01") is False


def test_shop_missing_body_field_is_unresolved() -> None:
    case = _case("GET", "/products/p1")
    incomplete = _record(status_code=200, body={"price": 1, "stock": 1})
    assert observed_fault_signature(case, incomplete, "F03") is None


def test_shop_differential_incomplete_fault_record_is_unresolved() -> None:
    case = _case("GET", "/products/p1")
    clean = _record(status_code=200, body={"name": "p1", "price": 1, "stock": 1})
    incomplete = _record(body={"name": "p1", "price": 1, "stock": 1})
    assert differential_ground_truth(case, clean, incomplete, "F01") is None


def test_deskops_missing_status_is_unresolved_not_false() -> None:
    case = _case("GET", "/tickets/TK-1001")
    incomplete = _record(body={"id": "TK-1001"})
    assert deskops_observed_fault_signature(case, incomplete, "L01") is None


def test_deskops_complete_negative_status_stays_false() -> None:
    case = _case("GET", "/tickets/TK-1001")
    clean = _record(status_code=200, body={"id": "TK-1001"})
    assert deskops_observed_fault_signature(case, clean, "L01") is False
