"""Independent fault-injectable DeskOps mock API (loopback only)."""

from __future__ import annotations

import json
import re
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any
from urllib.parse import parse_qs, urlparse

from agenticapi.mock_api.deskops.ids import DESKOPS_FAULT_IDS
from agenticapi.mock_api.deskops.store import DeskOpsState

TICKET_ITEM_RE = re.compile(r"^/tickets/([^/]+)$")
TICKET_HISTORY_RE = re.compile(r"^/tickets/([^/]+)/history$")
TECH_TICKETS_RE = re.compile(r"^/technicians/([^/]+)/tickets$")


class DeskOpsRequestHandler(BaseHTTPRequestHandler):
    server_version = "DeskOps-Mock/1.0"
    protocol_version = "HTTP/1.1"

    @property
    def state(self) -> DeskOpsState:
        return self.server.state  # type: ignore[attr-defined]

    def log_message(self, fmt: str, *args: Any) -> None:
        return

    def do_GET(self) -> None:  # noqa: N802
        self._dispatch("GET")

    def do_POST(self) -> None:  # noqa: N802
        self._dispatch("POST")

    def do_DELETE(self) -> None:  # noqa: N802
        self._dispatch("DELETE")

    def _read_body(self) -> bytes:
        length = int(self.headers.get("Content-Length", "0") or "0")
        return self.rfile.read(length) if length else b""

    def _json_body(self) -> dict[str, Any]:
        raw = self._read_body()
        if not raw:
            raise ValueError("request body is required")
        value = json.loads(raw.decode("utf-8"))
        if not isinstance(value, dict):
            raise ValueError("request body must be a JSON object")
        return value

    def _send(self, status: int, body: Any = None) -> None:
        payload = b"" if body is None else json.dumps(body).encode("utf-8")
        self.send_response(status)
        if body is not None:
            self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        if payload:
            self.wfile.write(payload)

    def _error(self, status: int, code: str, message: str) -> None:
        self._send(status, {"code": code, "message": message})

    def _token(self) -> str | None:
        header = self.headers.get("Authorization", "")
        return header[7:].strip() if header.startswith("Bearer ") else None

    def _fault(self, fault_id: str) -> bool:
        return self.state.active_fault_id == fault_id

    def _actor(self, *, bypass: bool = False) -> tuple[dict[str, Any] | None, str | None]:
        user, error = self.state.authenticate(self._token())
        if user is not None:
            return user, None
        if bypass:
            return {"username": "reporter-a", "role": "user", "tech_id": "tech-b"}, None
        return None, error or "authentication required"

    @staticmethod
    def _int_query(raw: dict[str, list[str]], name: str) -> tuple[int | None, str | None]:
        if name not in raw:
            return None, None
        try:
            value = int(raw[name][-1])
        except (TypeError, ValueError):
            return None, f"{name} must be an integer"
        if value < 1 or value > 50:
            return None, f"{name} must be between 1 and 50"
        return value, None

    def _dispatch(self, method: str) -> None:
        parsed = urlparse(self.path)
        path = parsed.path
        query = parse_qs(parsed.query)
        self.state.request_count += 1
        try:
            if path == "/health" and method == "GET":
                self._send(200, {"status": "ok"})
            elif path == "/__admin/reset" and method == "POST":
                self.state.reset()
                self._send(204)
            elif path == "/__admin/fault" and method == "POST":
                payload = self._json_body()
                fault_id = payload.get("fault_id")
                if fault_id is not None and fault_id not in DESKOPS_FAULT_IDS:
                    self._error(400, "invalid_request", f"unknown fault {fault_id!r}")
                    return
                self.state.set_fault(fault_id)
                self._send(200, {"active_fault_id": self.state.active_fault_id})
            elif path == "/__admin/state" and method == "GET":
                self._send(200, self.state.snapshot())
            elif path == "/sites" and method == "GET":
                self._list_sites(query)
            elif path == "/tickets" and method == "GET":
                self._list_tickets(query)
            elif path == "/tickets" and method == "POST":
                self._create_ticket()
            elif (match := TICKET_HISTORY_RE.match(path)) and method == "GET":
                self._get_ticket_history(match.group(1))
            elif (match := TICKET_ITEM_RE.match(path)) and method == "GET":
                self._get_ticket(match.group(1))
            elif (match := TICKET_ITEM_RE.match(path)) and method == "DELETE":
                self._cancel_ticket(match.group(1))
            elif (match := TECH_TICKETS_RE.match(path)) and method == "GET":
                self._list_technician_tickets(match.group(1), query)
            else:
                self._error(404, "not_found", "route not found")
        except ValueError as exc:
            self._error(400, "validation_error", str(exc))

    def _list_sites(self, query: dict[str, list[str]]) -> None:
        limit, error = self._int_query(query, "limit")
        if error:
            self._error(400, "invalid_query", error)
            return
        region = query.get("region", [None])[-1]
        if region is not None and region not in {"north", "south", "east", "west"}:
            self._error(400, "invalid_query", "region is invalid")
            return
        sites = [
            site
            for site in self.state.sites.values()
            if region is None or site["region"] == region
        ]
        if limit is not None:
            sites = sites[:limit]
        self._send(200, sites)

    def _list_tickets(self, query: dict[str, list[str]]) -> None:
        limit, error = self._int_query(query, "limit")
        if error:
            self._error(400, "invalid_query", error)
            return
        status = query.get("status", [None])[-1]
        if status is not None and status not in {"open", "assigned", "resolved", "cancelled"}:
            self._error(400, "invalid_query", "status is invalid")
            return
        tickets = self.state.list_tickets(status=status, limit=limit)
        if tickets and self._fault("L02") and isinstance(tickets[0].get("severity"), int):
            tickets[0]["severity"] = str(tickets[0]["severity"])
        self._send(200, tickets)

    def _get_ticket(self, ticket_id: str) -> None:
        if self._fault("L01") and self.state.canonical_ticket_id(ticket_id) == "TK-1001":
            self._error(500, "injected_failure", "injected ticket read failure")
            return
        ticket = self.state.get_ticket(
            ticket_id, allow_resurrected=self._fault("L05")
        )
        if ticket is None:
            self._error(404, "not_found", "ticket not found")
            return
        self._send(200, ticket)

    def _create_ticket(self) -> None:
        user, error = self._actor()
        if user is None:
            self._error(401, "unauthorized", error or "authentication required")
            return
        body = self._json_body()
        name = body.get("name")
        email = body.get("email")
        user_id = body.get("user_id")
        if not isinstance(name, str) or not name.strip():
            self._error(400, "validation_error", "name is required")
            return
        if not isinstance(email, str) or "@" not in email:
            self._error(400, "validation_error", "email is invalid")
            return
        if not isinstance(user_id, str) or not user_id.strip():
            self._error(400, "validation_error", "user_id is required")
            return
        idempotency_key = self.headers.get("Idempotency-Key")
        ticket = self.state.create_ticket(
            name=name,
            description=str(body.get("description", "")),
            email=email,
            user_id=user_id,
            idempotency_key=idempotency_key,
            ignore_idempotency=self._fault("L06"),
        )
        self._send(201, ticket)

    def _cancel_ticket(self, ticket_id: str) -> None:
        user, error = self._actor()
        if user is None:
            self._error(401, "unauthorized", error or "authentication required")
            return
        if user.get("role") != "admin":
            self._error(403, "forbidden", "dispatcher role required")
            return
        outcome = self.state.cancel_ticket(ticket_id, resurrect=self._fault("L05"))
        if outcome == "missing":
            self._error(404, "not_found", "ticket not found")
            return
        if outcome == "conflict":
            self._error(409, "conflict", "assigned tickets cannot be cancelled")
            return
        self._send(204)

    def _get_ticket_history(self, ticket_id: str) -> None:
        user, error = self._actor(bypass=self._fault("L03"))
        if user is None:
            self._error(401, "unauthorized", error or "authentication required")
            return
        events = self.state.ticket_history(ticket_id)
        if events is None:
            self._error(404, "not_found", "ticket not found")
            return
        self._send(200, events)

    def _list_technician_tickets(self, tech_id: str, query: dict[str, list[str]]) -> None:
        user, error = self._actor()
        if user is None:
            self._error(401, "unauthorized", error or "authentication required")
            return
        canonical = self.state.canonical_tech_id(tech_id)
        if (
            user.get("role") != "admin"
            and user.get("tech_id") != canonical
            and not self._fault("L04")
        ):
            self._error(403, "forbidden", "not the technician owner")
            return
        limit, error = self._int_query(query, "limit")
        if error:
            self._error(400, "invalid_query", error)
            return
        tickets = self.state.technician_tickets(tech_id)
        if limit is not None:
            tickets = tickets[:limit]
        self._send(200, tickets)


class DeskOpsMockAPIServer:
    """Context-managed local DeskOps mock API server."""

    def __init__(
        self,
        host: str = "127.0.0.1",
        port: int = 0,
        fault_id: str | None = None,
    ) -> None:
        if host not in {"127.0.0.1", "localhost", "::1"}:
            raise ValueError("mock API may only bind to a loopback address")
        self.host = host
        self.port = port
        self.state = DeskOpsState()
        self.state.reset(clear_fault=True)
        self.state.set_fault(fault_id)
        self._server: ThreadingHTTPServer | None = None
        self._thread: threading.Thread | None = None

    @property
    def base_url(self) -> str:
        if self._server is None:
            raise RuntimeError("server is not started")
        host = "127.0.0.1" if self.host in {"localhost", "::1"} else self.host
        return f"http://{host}:{self._server.server_address[1]}"

    def start(self) -> DeskOpsMockAPIServer:
        server = ThreadingHTTPServer((self.host, self.port), DeskOpsRequestHandler)
        server.state = self.state  # type: ignore[attr-defined]
        server.daemon_threads = True
        self._server = server
        self._thread = threading.Thread(target=server.serve_forever, daemon=True)
        self._thread.start()
        return self

    def stop(self) -> None:
        if self._server is not None:
            self._server.shutdown()
            self._server.server_close()
        if self._thread is not None:
            self._thread.join(timeout=5)
        self._server = None
        self._thread = None

    def reset(self, *, clear_fault: bool = False) -> None:
        self.state.reset(clear_fault=clear_fault)

    def set_fault(self, fault_id: str | None) -> None:
        self.state.set_fault(fault_id)

    def __enter__(self) -> DeskOpsMockAPIServer:
        return self.start()

    def __exit__(self, *args: object) -> None:
        self.stop()
