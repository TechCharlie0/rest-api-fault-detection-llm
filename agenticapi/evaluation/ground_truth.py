"""Independent, differential ground truth for injected-fault experiments.

The predicates in this module inspect the case stimulus and the raw HTTP
response.  They do not read generated assertions, expected statuses, or the
spec-derived oracle.  A fault is considered observed only when the injected
signature is present in the fault execution and absent from the paired clean
execution.
"""

from __future__ import annotations

from typing import Any, cast

Case = dict[str, Any]
Record = dict[str, Any]


def _parts(path: str) -> list[str]:
    return str(path).split("?", 1)[0].strip("/").split("/")


def _is_template(segment: str) -> bool:
    return segment.startswith("{") and segment.endswith("}")


def _path_matches(actual: str, expected: str) -> bool:
    actual_parts = _parts(actual)
    expected_parts = _parts(expected)
    if len(actual_parts) != len(expected_parts):
        return False
    for left, right in zip(actual_parts, expected_parts, strict=False):
        if left == right or _is_template(left) or _is_template(right):
            continue
        return False
    return True


def _method(step: dict[str, Any]) -> str:
    return str(step.get("method", "")).upper()


def _body(step: dict[str, Any]) -> dict[str, Any]:
    body = step.get("body")
    return body if isinstance(body, dict) else {}


def _status(step: dict[str, Any]) -> int | None:
    value = step.get("status_code")
    return value if isinstance(value, int) else None


def _statuses_complete(responses: list[dict[str, Any]]) -> bool:
    return all(_status(response) is not None for response in responses)


def _is_number(value: Any) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def _pairs(case: Case, record: Record) -> list[tuple[dict[str, Any], dict[str, Any]]]:
    case_steps = cast(
        list[Any], case.get("steps") if isinstance(case.get("steps"), list) else []
    )
    record_steps = cast(
        list[Any], record.get("steps") if isinstance(record.get("steps"), list) else []
    )
    return [
        (case_step, record_step)
        for case_step, record_step in zip(case_steps, record_steps, strict=False)
        if isinstance(case_step, dict) and isinstance(record_step, dict)
    ]


def _resolve_booleans(values: list[bool]) -> bool | None:
    if not values:
        return None
    if all(values):
        return True
    if not any(values):
        return False
    return None


def _idempotency_key(step: dict[str, Any]) -> str:
    headers = step.get("headers")
    if not isinstance(headers, dict):
        return ""
    for key, value in headers.items():
        if str(key).lower() == "idempotency-key":
            return str(value)
    return ""


def _idempotent_pairs(case: Case) -> list[dict[str, Any]]:
    steps = cast(
        list[Any], case.get("steps") if isinstance(case.get("steps"), list) else []
    )
    return [
        step
        for step in steps
        if isinstance(step, dict)
        and _method(step) == "POST"
        and _path_matches(str(step.get("path", "")), "/orders")
        and _idempotency_key(step)
    ]


def case_exercises_fault(case: Case, fault_id: str) -> bool:
    """Return whether the case stimulus can expose ``fault_id``."""
    steps = cast(
        list[Any], case.get("steps") if isinstance(case.get("steps"), list) else []
    )
    steps = [step for step in steps if isinstance(step, dict)]
    if fault_id in {"F01", "F02", "F03", "F10"}:
        return any(
            _method(step) == "GET"
            and _path_matches(str(step.get("path", "")), "/products/p1")
            for step in steps
        )
    if fault_id == "F04":
        return any(
            _method(step) == "POST"
            and _path_matches(str(step.get("path", "")), "/products")
            and (price := _body(step).get("price")) is not None
            and _is_number(price)
            and price < 0
            for step in steps
        )
    if fault_id == "F05":
        return any(
            _method(step) == "GET"
            and _path_matches(str(step.get("path", "")), "/orders")
            and not step.get("auth")
            for step in steps
        )
    if fault_id == "F06":
        return any(
            _method(step) == "GET"
            and _path_matches(str(step.get("path", "")), "/orders/o1")
            and bool(step.get("auth"))
            for step in steps
        )
    if fault_id == "F07":
        deleted = {
            str(step.get("path", ""))
            for step in steps
            if _method(step) == "DELETE"
            and _path_matches(str(step.get("path", "")), "/products/{product_id}")
        }
        return bool(deleted) and any(
            _method(step) == "GET"
            and _path_matches(str(step.get("path", "")), "/products/{product_id}")
            for step in steps
        )
    if fault_id == "F08":
        return any(
            _method(step) == "POST"
            and _path_matches(str(step.get("path", "")), "/orders")
            and _is_number(_body(step).get("quantity"))
            and _body(step)["quantity"] > 5
            for step in steps
        )
    if fault_id == "F09":
        pairs = _idempotent_pairs(case)
        keys = [_idempotency_key(step) for step in pairs]
        return len(pairs) >= 2 and len(set(keys)) == 1
    if fault_id == "F11":
        return any(
            _method(step) == "POST"
            and _path_matches(str(step.get("path", "")), "/products")
            and not _body(step).get("name")
            for step in steps
        )
    if fault_id == "F12":
        return any(
            _method(step) == "POST"
            and _path_matches(str(step.get("path", "")), "/products")
            and bool(_body(step).get("name"))
            and _is_number(_body(step).get("price"))
            and _body(step)["price"] >= 0
            for step in steps
        )
    return False


def observed_fault_signature(case: Case, record: Record, fault_id: str) -> bool | None:
    """Return whether the raw response contains the injected signature.

    ``True`` means the injected fault is visible, ``False`` means the relevant
    request was executed without the signature, and ``None`` means the case did
    not exercise the fault or the record is incomplete.
    """
    pairs = _pairs(case, record)
    if fault_id in {"F01", "F02", "F03", "F10"}:
        relevant = [
            response
            for stimulus, response in pairs
            if _method(stimulus) == "GET"
            and _path_matches(str(stimulus.get("path", "")), "/products/p1")
        ]
        if not relevant:
            return None
        if not _statuses_complete(relevant):
            return None
        if fault_id == "F01":
            return _resolve_booleans(
                [_status(response) == 500 for response in relevant]
            )
        bodies = [_body(response) for response in relevant]
        if fault_id == "F02":
            if any("price" not in body for body in bodies):
                return None
            return _resolve_booleans(
                [isinstance(body.get("price"), str) for body in bodies]
            )
        if fault_id == "F03":
            if any("name" not in body for body in bodies):
                return None
            return _resolve_booleans([not body.get("name") for body in bodies])
        if any("stock" not in body for body in bodies):
            return None
        return _resolve_booleans(
            [
                _is_number(body.get("stock")) and body["stock"] < 0
                for body in bodies
            ]
        )
    if fault_id == "F04":
        relevant = [
            response
            for stimulus, response in pairs
            if _method(stimulus) == "POST"
            and _path_matches(str(stimulus.get("path", "")), "/products")
            and _is_number(_body(stimulus).get("price"))
            and _body(stimulus)["price"] < 0
        ]
        if not relevant or not _statuses_complete(relevant):
            return None
        return _resolve_booleans(
            [_status(response) == 201 for response in relevant]
        )
    if fault_id == "F05":
        relevant = [
            response
            for stimulus, response in pairs
            if _method(stimulus) == "GET"
            and _path_matches(str(stimulus.get("path", "")), "/orders")
            and not stimulus.get("auth")
        ]
        if not relevant or not _statuses_complete(relevant):
            return None
        return _resolve_booleans(
            [_status(response) == 200 for response in relevant]
        )
    if fault_id == "F06":
        relevant = [
            response
            for stimulus, response in pairs
            if _method(stimulus) == "GET"
            and _path_matches(str(stimulus.get("path", "")), "/orders/o1")
            and bool(stimulus.get("auth"))
        ]
        if not relevant or not _statuses_complete(relevant):
            return None
        return _resolve_booleans(
            [_status(response) == 200 for response in relevant]
        )
    if fault_id == "F07":
        deleted: set[str] = set()
        relevant_responses: list[dict[str, Any]] = []
        for stimulus, response in pairs:
            path = str(stimulus.get("path", ""))
            if _method(stimulus) == "DELETE" and _path_matches(
                path, "/products/{product_id}"
            ):
                deleted.add(path)
                continue
            if (
                deleted
                and _method(stimulus) == "GET"
                and _path_matches(path, "/products/{product_id}")
            ):
                relevant_responses.append(response)
        if not relevant_responses or not _statuses_complete(relevant_responses):
            return None
        return _resolve_booleans(
            [_status(response) == 200 for response in relevant_responses]
        )
    if fault_id == "F08":
        relevant = [
            response
            for stimulus, response in pairs
            if _method(stimulus) == "POST"
            and _path_matches(str(stimulus.get("path", "")), "/orders")
            and _is_number(_body(stimulus).get("quantity"))
            and _body(stimulus)["quantity"] > 5
        ]
        if not relevant or not _statuses_complete(relevant):
            return None
        return _resolve_booleans(
            [_status(response) == 201 for response in relevant]
        )
    if fault_id == "F09":
        relevant = [
            response
            for stimulus, response in pairs
            if _method(stimulus) == "POST"
            and _path_matches(str(stimulus.get("path", "")), "/orders")
            and _idempotency_key(stimulus)
        ]
        if len(relevant) < 2 or not _statuses_complete(relevant):
            return None
        if any(
            _status(response) == 201 and not _body(response).get("id")
            for response in relevant
        ):
            return None
        ids = [
            _body(response).get("id")
            for response in relevant
            if _status(response) == 201
        ]
        if not ids and any(_status(response) is None for response in relevant):
            return None
        if ids and len(ids) < 2 and any(
            _status(response) is None for response in relevant
        ):
            return None
        return _resolve_booleans([len(ids) >= 2, len(set(ids)) > 1]) is True
    if fault_id == "F11":
        relevant = [
            response
            for stimulus, response in pairs
            if _method(stimulus) == "POST"
            and _path_matches(str(stimulus.get("path", "")), "/products")
            and not _body(stimulus).get("name")
        ]
        if not relevant or not _statuses_complete(relevant):
            return None
        return _resolve_booleans(
            [_status(response) == 201 for response in relevant]
        )
    if fault_id == "F12":
        relevant = [
            response
            for stimulus, response in pairs
            if _method(stimulus) == "POST"
            and _path_matches(str(stimulus.get("path", "")), "/products")
            and bool(_body(stimulus).get("name"))
            and _is_number(_body(stimulus).get("price"))
            and _body(stimulus)["price"] >= 0
        ]
        if not relevant or not _statuses_complete(relevant):
            return None
        return _resolve_booleans(
            [_status(response) == 200 for response in relevant]
        )
    return None


def differential_ground_truth(
    case: Case,
    clean_record: Record | None,
    fault_record: Record,
    fault_id: str,
) -> bool | None:
    """Return a tri-state differential result.

    ``True`` means the fault signature is confirmed under injection and absent
    from the paired clean execution. ``False`` means both executions confirm
    absence. ``None`` means either execution is missing, incomplete,
    inconclusive, or conflicting.
    """
    fault_signal = observed_fault_signature(case, fault_record, fault_id)
    if fault_signal is None or clean_record is None:
        return None
    clean_signal = observed_fault_signature(case, clean_record, fault_id)
    if clean_signal is None:
        return None
    if fault_signal is True and clean_signal is False:
        return True
    if fault_signal is False and clean_signal is False:
        return False
    return None
