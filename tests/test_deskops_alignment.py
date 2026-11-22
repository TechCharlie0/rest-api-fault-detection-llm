from __future__ import annotations

from typing import Any

import pytest
import requests

from agenticapi.evaluation.domains import DESKOPS_DOMAIN, SHOP_DOMAIN, domain_bundle
from agenticapi.evaluation.faults import all_faults
from agenticapi.mock_api.factory import build_mock_server
from agenticapi.spec.loader import load_spec


def call(
    server: Any,
    method: str,
    path: str,
    *,
    token: str | None = None,
    json: Any = None,
    headers: dict[str, str] | None = None,
) -> requests.Response:
    merged = dict(headers or {})
    if token:
        merged["Authorization"] = f"Bearer {token}"
    return requests.request(method, server.base_url + path, json=json, headers=merged, timeout=5)


@pytest.fixture()
def deskops_server() -> Any:
    with build_mock_server("deskops", port=0) as server:
        server.reset(clear_fault=True)
        yield server
        server.reset(clear_fault=True)


def test_spec_independent_and_small() -> None:
    spec = load_spec("datasets/deskops_openapi3.json")
    assert spec.title == "DeskOps Facilities Repair API"
    assert len(spec.operations) == 7
    assert spec.base_url.startswith("http://127.0.0.1:")
    assert sorted(op.operation_id for op in spec.operations) == [
        "cancel_ticket",
        "create_ticket",
        "get_ticket",
        "get_ticket_history",
        "list_sites",
        "list_technician_tickets",
        "list_tickets",
    ]


def test_domain_catalogues_isolated() -> None:
    assert len(SHOP_DOMAIN.fault_catalogue) == 12
    assert len(all_faults()) == 12
    assert [fault.fault_id for fault in DESKOPS_DOMAIN.fault_catalogue] == [
        "L01",
        "L02",
        "L03",
        "L04",
        "L05",
        "L06",
    ]
    spec = load_spec("datasets/deskops_openapi3.json")
    assert DESKOPS_DOMAIN.applicable_fault_ids(spec.operations) == [
        "L01",
        "L02",
        "L03",
        "L04",
        "L05",
        "L06",
    ]
    assert domain_bundle("deskops") is DESKOPS_DOMAIN
    assert domain_bundle("shop") is SHOP_DOMAIN
    with pytest.raises(ValueError):
        domain_bundle("unknown")
    with pytest.raises(ValueError):
        build_mock_server("unknown")


def test_clean_auth_matrix(deskops_server: Any) -> None:
    assert call(deskops_server, "GET", "/health").json() == {"status": "ok"}
    assert call(deskops_server, "GET", "/tickets", token="token-alice").status_code == 200
    assert call(deskops_server, "GET", "/tickets/TK-1001").status_code == 200
    assert call(deskops_server, "GET", "/tickets/TK-1001/history").status_code == 401
    assert (
        call(deskops_server, "GET", "/tickets/TK-1001/history", token="token-alice").status_code
        == 200
    )
    assert call(deskops_server, "GET", "/technicians/tech-a/tickets").status_code == 401
    assert (
        call(
            deskops_server,
            "GET",
            "/technicians/tech-a/tickets",
            token="token-alice",
        ).status_code
        == 403
    )
    assert (
        call(
            deskops_server,
            "GET",
            "/technicians/tech-a/tickets",
            token="token-admin",
        ).status_code
        == 200
    )


def test_clean_idempotency(deskops_server: Any) -> None:
    payload = {"name": "Broken lamp", "email": "a@example.edu", "user_id": "reporter-a"}
    headers = {"Idempotency-Key": "same-key"}
    first = call(
        deskops_server,
        "POST",
        "/tickets",
        token="token-alice",
        json=payload,
        headers=headers,
    )
    second = call(
        deskops_server,
        "POST",
        "/tickets",
        token="token-alice",
        json=payload,
        headers=headers,
    )
    assert first.status_code == second.status_code == 201
    assert first.json()["id"] == second.json()["id"]


def test_clean_cancel_read_consistency(deskops_server: Any) -> None:
    assert (
        call(
            deskops_server,
            "DELETE",
            "/tickets/TK-2001",
            token="token-admin",
        ).status_code
        == 204
    )
    assert call(deskops_server, "GET", "/tickets/TK-2001").status_code == 404


def test_l01_status_fault(deskops_server: Any) -> None:
    assert call(deskops_server, "GET", "/tickets/TK-1001").status_code == 200
    deskops_server.set_fault("L01")
    assert call(deskops_server, "GET", "/tickets/TK-1001").status_code == 500
    assert call(deskops_server, "GET", "/tickets/TK-2001").status_code == 200


def test_l02_schema_fault(deskops_server: Any) -> None:
    clean = call(deskops_server, "GET", "/tickets").json()
    assert isinstance(clean[0]["severity"], int)
    deskops_server.set_fault("L02")
    injected = call(deskops_server, "GET", "/tickets").json()
    assert isinstance(injected[0]["severity"], str)


def test_l03_auth_fault(deskops_server: Any) -> None:
    deskops_server.set_fault("L03")
    assert call(deskops_server, "GET", "/tickets/TK-1001/history").status_code == 200


def test_l04_authz_fault(deskops_server: Any) -> None:
    deskops_server.set_fault("L04")
    assert (
        call(
            deskops_server,
            "GET",
            "/technicians/tech-a/tickets",
            token="token-alice",
        ).status_code
        == 200
    )


def test_l05_state_fault(deskops_server: Any) -> None:
    deskops_server.set_fault("L05")
    assert (
        call(
            deskops_server,
            "DELETE",
            "/tickets/TK-2001",
            token="token-admin",
        ).status_code
        == 204
    )
    assert call(deskops_server, "GET", "/tickets/TK-2001").status_code == 200


def test_l06_idempotency_fault(deskops_server: Any) -> None:
    payload = {"name": "Broken lamp", "email": "a@example.edu", "user_id": "reporter-a"}
    headers = {"Idempotency-Key": "dup-key"}
    deskops_server.set_fault("L06")
    first = call(
        deskops_server,
        "POST",
        "/tickets",
        token="token-alice",
        json=payload,
        headers=headers,
    )
    second = call(
        deskops_server,
        "POST",
        "/tickets",
        token="token-alice",
        json=payload,
        headers=headers,
    )
    assert first.status_code == second.status_code == 201
    assert first.json()["id"] != second.json()["id"]


def test_desktop_domain_ground_truth_helpers() -> None:
    case = {
        "steps": [
            {
                "method": "GET",
                "path": "/tickets/TK-1001",
                "auth": None,
                "headers": {},
            }
        ]
    }
    record = {"steps": [{"method": "GET", "path": "/tickets/TK-1001", "status_code": 500}]}
    clean = {"steps": [{"method": "GET", "path": "/tickets/TK-1001", "status_code": 200}]}
    assert DESKOPS_DOMAIN.exercises_fault(case, "L01")
    assert DESKOPS_DOMAIN.differential_gt(case, clean, record, "L01") is True
    assert DESKOPS_DOMAIN.differential_gt(case, record, record, "L01") is None
