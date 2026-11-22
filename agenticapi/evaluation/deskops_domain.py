"""DeskOps fault catalogue and independent differential ground truth.

This module is the single source of truth for the six faults on the independent
DeskOps fixture.  It is deliberately separate from the Shop catalogue so that
Shop results and tests remain unchanged.
"""

from __future__ import annotations

from typing import Any

from agenticapi.evaluation.faults import paths_overlap
from agenticapi.models import Fault, FaultCategory, Operation

Case = dict[str, Any]
Record = dict[str, Any]


def _resolve_booleans(values: list[bool]) -> bool | None:
    if not values:
        return None
    if all(values):
        return True
    if not any(values):
        return False
    return None

DESKOPS_FAULTS: dict[str, Fault] = {
    "L01": Fault(
        fault_id="L01",
        category=FaultCategory.STATUS,
        description="GET /tickets/{ticket_id} returns HTTP 500 instead of 200 for the seeded ticket.",
        operation_id="get_ticket",
        method="GET",
        path="/tickets/{ticket_id}",
        location="response.status",
        expected_behavior="A valid ticket read must return HTTP 200.",
        activation={"resource_id": "TK-1001", "injected_status": 500},
        ground_truth={"detectable_by": ["status assertion"]},
    ),
    "L02": Fault(
        fault_id="L02",
        category=FaultCategory.SCHEMA,
        description="GET /tickets returns severity as a string instead of an integer.",
        operation_id="list_tickets",
        method="GET",
        path="/tickets",
        location="response.body[0].severity",
        expected_behavior="severity must be an integer between 1 and 5.",
        activation={"field": "severity", "injected_type": "string"},
        ground_truth={"detectable_by": ["response schema validation"]},
    ),
    "L03": Fault(
        fault_id="L03",
        category=FaultCategory.AUTH,
        description="GET /tickets/{ticket_id}/history allows an anonymous request.",
        operation_id="get_ticket_history",
        method="GET",
        path="/tickets/{ticket_id}/history",
        location="request.authorization",
        expected_behavior="missing credentials must return HTTP 401.",
        activation={"bypass": "missing_token"},
        ground_truth={"detectable_by": ["authentication test"]},
    ),
    "L04": Fault(
        fault_id="L04",
        category=FaultCategory.AUTHZ,
        description="GET /technicians/{tech_id}/tickets allows a non-owner to read another technician's tickets.",
        operation_id="list_technician_tickets",
        method="GET",
        path="/technicians/{tech_id}/tickets",
        location="request.authorization",
        expected_behavior="a non-owner must receive HTTP 403.",
        activation={"resource_id": "tech-a", "cross_user": "tech-b"},
        ground_truth={"detectable_by": ["authorization test"]},
    ),
    "L05": Fault(
        fault_id="L05",
        category=FaultCategory.STATE,
        description="DELETE /tickets/{ticket_id} succeeds but a later GET still returns the cancelled ticket.",
        operation_id="cancel_ticket",
        method="DELETE",
        path="/tickets/{ticket_id}",
        location="resource.state",
        expected_behavior="after a successful cancel, GET must return HTTP 404.",
        activation={"state_inconsistency": "cancelled_but_readable"},
        ground_truth={"detectable_by": ["stateful cancel-then-read test"]},
    ),
    "L06": Fault(
        fault_id="L06",
        category=FaultCategory.IDEMPOTENCY,
        description="POST /tickets ignores Idempotency-Key and creates tickets with different ids.",
        operation_id="create_ticket",
        method="POST",
        path="/tickets",
        location="request.headers.Idempotency-Key",
        expected_behavior="the same Idempotency-Key must return the same ticket id.",
        activation={"header": "Idempotency-Key", "duplicate": True},
        ground_truth={"detectable_by": ["idempotency state test"]},
    ),
}


def deskops_all_faults() -> list[Fault]:
    return [DESKOPS_FAULTS[key] for key in sorted(DESKOPS_FAULTS)]


def deskops_fault_by_id(fault_id: str) -> Fault:
    return DESKOPS_FAULTS[fault_id]


def deskops_applicable_fault_ids(operations: list[Operation]) -> list[str]:
    return [
        fault.fault_id
        for fault in deskops_all_faults()
        if any(
            operation.method.upper() == fault.method.upper()
            and paths_overlap(operation.path, fault.path)
            for operation in operations
        )
    ]


def _parts(path: str) -> list[str]:
    return str(path).split("?", 1)[0].strip("/").split("/")


def _path_matches(actual: str, expected: str) -> bool:
    actual_parts = _parts(actual)
    expected_parts = _parts(expected)
    if len(actual_parts) != len(expected_parts):
        return False
    for left, right in zip(actual_parts, expected_parts, strict=False):
        if left == right or (left.startswith("{") and left.endswith("}")) or (
            right.startswith("{") and right.endswith("}")
        ):
            continue
        return False
    return True


def _method(step: dict[str, Any]) -> str:
    return str(step.get("method", "")).upper()


def _status(step: dict[str, Any]) -> int | None:
    value = step.get("status_code")
    return value if isinstance(value, int) else None


def _statuses_complete(responses: list[dict[str, Any]]) -> bool:
    return all(_status(response) is not None for response in responses)


def _body(step: dict[str, Any]) -> Any:
    return step.get("body")


def _steps(case: Case) -> list[dict[str, Any]]:
    raw = case.get("steps")
    return [step for step in raw if isinstance(step, dict)] if isinstance(raw, list) else []


def _pairs(case: Case, record: Record) -> list[tuple[dict[str, Any], dict[str, Any]]]:
    raw = record.get("steps")
    responses = [step for step in raw if isinstance(step, dict)] if isinstance(raw, list) else []
    return [
        (stimulus, response)
        for stimulus, response in zip(_steps(case), responses, strict=False)
    ]


def _idem_key(step: dict[str, Any]) -> str:
    headers = step.get("headers")
    if not isinstance(headers, dict):
        return ""
    for key, value in headers.items():
        if str(key).lower() == "idempotency-key":
            return str(value)
    return ""


def _post_ticket_steps(case: Case) -> list[dict[str, Any]]:
    return [
        step
        for step in _steps(case)
        if _method(step) == "POST" and _path_matches(str(step.get("path", "")), "/tickets")
    ]


def _delete_then_get(case: Case) -> list[dict[str, Any]]:
    deleted: set[str] = set()
    relevant: list[dict[str, Any]] = []
    for step in _steps(case):
        path = str(step.get("path", ""))
        if _method(step) == "DELETE" and _path_matches(path, "/tickets/{ticket_id}"):
            deleted.add(path)
        elif deleted and _method(step) == "GET" and _path_matches(path, "/tickets/{ticket_id}"):
            relevant.append(step)
    return relevant


def deskops_case_exercises_fault(case: Case, fault_id: str) -> bool:
    steps = _steps(case)
    if fault_id == "L01":
        return any(
            _method(step) == "GET" and _path_matches(str(step.get("path", "")), "/tickets/{ticket_id}")
            for step in steps
        )
    if fault_id == "L02":
        return any(
            _method(step) == "GET" and _path_matches(str(step.get("path", "")), "/tickets")
            for step in steps
        )
    if fault_id == "L03":
        return any(
            _method(step) == "GET"
            and _path_matches(str(step.get("path", "")), "/tickets/{ticket_id}/history")
            and not step.get("auth")
            for step in steps
        )
    if fault_id == "L04":
        return any(
            _method(step) == "GET"
            and _path_matches(str(step.get("path", "")), "/technicians/{tech_id}/tickets")
            and bool(step.get("auth"))
            for step in steps
        )
    if fault_id == "L05":
        return bool(_delete_then_get(case))
    if fault_id == "L06":
        posts = _post_ticket_steps(case)
        keys = [_idem_key(step) for step in posts]
        return len(posts) >= 2 and bool(keys[0]) and len(set(keys)) == 1
    return False


def deskops_observed_fault_signature(case: Case, record: Record, fault_id: str) -> bool | None:
    pairs = _pairs(case, record)
    if fault_id == "L01":
        relevant = [
            response
            for stimulus, response in pairs
            if _method(stimulus) == "GET"
            and _path_matches(str(stimulus.get("path", "")), "/tickets/{ticket_id}")
        ]
        if not relevant or not _statuses_complete(relevant):
            return None
        return _resolve_booleans(
            [_status(response) == 500 for response in relevant]
        )
    if fault_id == "L02":
        relevant = [
            response
            for stimulus, response in pairs
            if _method(stimulus) == "GET" and _path_matches(str(stimulus.get("path", "")), "/tickets")
        ]
        if not relevant:
            return None
        bodies = [_body(response) for response in relevant]
        if any(
            not (isinstance(body, list) and body and isinstance(body[0], dict))
            for body in bodies
        ):
            return None
        if any("severity" not in body[0] for body in bodies):
            return None
        severity_signatures = [
            isinstance(body[0].get("severity"), str)
            for body in bodies
        ]
        return _resolve_booleans(severity_signatures)
    if fault_id == "L03":
        relevant = [
            response
            for stimulus, response in pairs
            if _method(stimulus) == "GET"
            and _path_matches(str(stimulus.get("path", "")), "/tickets/{ticket_id}/history")
            and not stimulus.get("auth")
        ]
        if not relevant or not _statuses_complete(relevant):
            return None
        return _resolve_booleans(
            [_status(response) == 200 for response in relevant]
        )
    if fault_id == "L04":
        relevant = [
            response
            for stimulus, response in pairs
            if _method(stimulus) == "GET"
            and _path_matches(str(stimulus.get("path", "")), "/technicians/{tech_id}/tickets")
            and bool(stimulus.get("auth"))
        ]
        if not relevant or not _statuses_complete(relevant):
            return None
        return _resolve_booleans(
            [_status(response) == 200 for response in relevant]
        )
    if fault_id == "L05":
        deleted: set[str] = set()
        relevant_responses: list[dict[str, Any]] = []
        for stimulus, response in pairs:
            path = str(stimulus.get("path", ""))
            if _method(stimulus) == "DELETE" and _path_matches(path, "/tickets/{ticket_id}"):
                deleted.add(path)
                continue
            if deleted and _method(stimulus) == "GET" and _path_matches(path, "/tickets/{ticket_id}"):
                relevant_responses.append(response)
        if not relevant_responses or not _statuses_complete(relevant_responses):
            return None
        return _resolve_booleans(
            [_status(response) == 200 for response in relevant_responses]
        )
    if fault_id == "L06":
        relevant = [
            response
            for stimulus, response in pairs
            if _method(stimulus) == "POST"
            and _path_matches(str(stimulus.get("path", "")), "/tickets")
            and _idem_key(stimulus)
        ]
        if len(relevant) < 2 or not _statuses_complete(relevant):
            return None
        if any(
            _status(response) == 201
            and not (isinstance(_body(response), dict) and _body(response).get("id"))
            for response in relevant
        ):
            return None
        ids = [
            _body(response).get("id")
            for response in relevant
            if isinstance(_body(response), dict) and _status(response) == 201
        ]
        if not ids and any(_status(response) is None for response in relevant):
            return None
        if ids and len(ids) < 2 and any(
            _status(response) is None for response in relevant
        ):
            return None
        return (
            _resolve_booleans([len(ids) >= 2, len(set(ids)) > 1]) is True
        )
    return None


def deskops_differential_ground_truth(
    case: Case,
    clean_record: Record | None,
    fault_record: Record,
    fault_id: str,
) -> bool | None:
    fault_signal = deskops_observed_fault_signature(case, fault_record, fault_id)
    if fault_signal is None or clean_record is None:
        return None
    clean_signal = deskops_observed_fault_signature(case, clean_record, fault_id)
    if clean_signal is None:
        return None
    if fault_signal is True and clean_signal is False:
        return True
    if fault_signal is False and clean_signal is False:
        return False
    return None


def deskops_check_fault(actual_case: dict[str, Any], fault_id: str) -> bool | None:
    """Flat runtime checker used by focused alignment tests."""
    if fault_id == "L01":
        return actual_case.get("status") == 500
    if fault_id == "L02":
        return isinstance(actual_case.get("severity"), str)
    if fault_id in {"L03", "L04"}:
        return None
    if fault_id == "L05":
        return bool(actual_case.get("deleted_ticket_readable"))
    if fault_id == "L06":
        ids = actual_case.get("ids")
        return isinstance(ids, list) and len(ids) >= 2 and len(set(ids)) > 1
    return False


__all__ = [
    "DESKOPS_FAULTS",
    "deskops_all_faults",
    "deskops_applicable_fault_ids",
    "deskops_case_exercises_fault",
    "deskops_check_fault",
    "deskops_differential_ground_truth",
    "deskops_fault_by_id",
    "deskops_observed_fault_signature",
]
