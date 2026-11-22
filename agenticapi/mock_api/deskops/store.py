"""Thread-safe in-memory state for the independent DeskOps mock API."""

from __future__ import annotations

import threading
import time
from copy import deepcopy
from dataclasses import dataclass, field
from typing import Any

TOKEN_MAP = {
    "token-alice": ("reporter-a", "user", "tech-b", None),
    "token-admin": ("dispatcher-a", "admin", None, None),
    "token-expired": ("reporter-a", "user", "tech-b", 1),
}

TICKET_ALIASES = {"sample": "TK-1001", "example": "TK-1001"}
TECH_ALIASES = {"sample": "tech-a", "example": "tech-a"}


def public_ticket(ticket: dict[str, Any]) -> dict[str, Any]:
    value = deepcopy(ticket)
    if value.get("assignee") is None:
        value.pop("assignee", None)
    return value


@dataclass
class DeskOpsState:
    lock: threading.RLock = field(default_factory=threading.RLock)
    sites: dict[str, dict[str, Any]] = field(default_factory=dict)
    tickets: dict[str, dict[str, Any]] = field(default_factory=dict)
    history: dict[str, list[dict[str, Any]]] = field(default_factory=dict)
    idempotency: dict[str, str] = field(default_factory=dict)
    deleted: set[str] = field(default_factory=set)
    resurrected: set[str] = field(default_factory=set)
    active_fault_id: str | None = None
    ticket_seq: int = 1002
    event_seq: int = 4
    request_count: int = 0

    def reset(self, *, clear_fault: bool = False) -> None:
        with self.lock:
            fault = None if clear_fault else self.active_fault_id
            self.sites = {
                "site-north-1": {"id": "site-north-1", "name": "North Hall", "region": "north"},
                "site-south-1": {"id": "site-south-1", "name": "South Annex", "region": "south"},
                "site-east-1": {"id": "site-east-1", "name": "East Wing", "region": "east"},
            }
            self.tickets = {
                "TK-1001": {
                    "id": "TK-1001",
                    "name": "Leaking faucet in Room 204",
                    "description": "Water dripping from ceiling fixture",
                    "status": "open",
                    "severity": 3,
                    "owner": "reporter-a",
                    "site_id": "site-north-1",
                    "assignee": "tech-a",
                    "created_at": "2026-11-21T09:00:00Z",
                },
                "TK-2001": {
                    "id": "TK-2001",
                    "name": "Broken HVAC in corridor",
                    "description": "Second floor corridor",
                    "status": "open",
                    "severity": 2,
                    "owner": "reporter-b",
                    "site_id": "site-south-1",
                    "assignee": None,
                    "created_at": "2026-11-21T09:30:00Z",
                },
                "TK-3001": {
                    "id": "TK-3001",
                    "name": "Faulty elevator sensor",
                    "description": "East wing elevator",
                    "status": "assigned",
                    "severity": 4,
                    "owner": "reporter-c",
                    "site_id": "site-east-1",
                    "assignee": "tech-a",
                    "created_at": "2026-11-21T10:00:00Z",
                },
            }
            self.history = {
                "TK-1001": [
                    {"id": "EV-1", "ticket_id": "TK-1001", "status": "open", "at": "2026-11-21T09:00:00Z"},
                    {"id": "EV-2", "ticket_id": "TK-1001", "status": "assigned", "at": "2026-11-21T09:15:00Z"},
                    {"id": "EV-3", "ticket_id": "TK-1001", "status": "open", "at": "2026-11-21T09:45:00Z"},
                ]
            }
            self.idempotency = {}
            self.deleted = set()
            self.resurrected = set()
            self.active_fault_id = fault
            self.ticket_seq = 1002
            self.event_seq = 4
            self.request_count = 0

    def set_fault(self, fault_id: str | None) -> None:
        with self.lock:
            self.active_fault_id = fault_id

    def fault(self) -> str | None:
        return self.active_fault_id

    @staticmethod
    def canonical_ticket_id(ticket_id: str) -> str:
        return TICKET_ALIASES.get(str(ticket_id), str(ticket_id))

    @staticmethod
    def canonical_tech_id(tech_id: str) -> str:
        return TECH_ALIASES.get(str(tech_id), str(tech_id))

    def authenticate(self, token: str | None) -> tuple[dict[str, Any] | None, str | None]:
        if not token:
            return None, "missing token"
        entry = TOKEN_MAP.get(token)
        if entry is None:
            return None, "invalid token"
        username, role, tech_id, expires_at = entry
        if expires_at is not None and expires_at <= time.time():
            return None, "expired token"
        return {"username": username, "role": role, "tech_id": tech_id}, None

    def list_tickets(self, *, status: str | None = None, limit: int | None = None) -> list[dict[str, Any]]:
        with self.lock:
            items = [
                public_ticket(ticket)
                for ticket_id, ticket in self.tickets.items()
                if ticket_id not in self.deleted
            ]
        if status:
            items = [ticket for ticket in items if ticket.get("status") == status]
        if limit is not None:
            items = items[:limit]
        return items

    def get_ticket(self, ticket_id: str, *, allow_resurrected: bool = False) -> dict[str, Any] | None:
        canonical = self.canonical_ticket_id(ticket_id)
        with self.lock:
            if canonical not in self.tickets:
                return None
            if canonical in self.deleted:
                if allow_resurrected and canonical in self.resurrected:
                    return public_ticket(self.tickets[canonical])
                return None
            return public_ticket(self.tickets[canonical])

    def create_ticket(
        self,
        *,
        name: str,
        description: str,
        email: str,
        user_id: str,
        idempotency_key: str | None,
        ignore_idempotency: bool = False,
    ) -> dict[str, Any]:
        with self.lock:
            if idempotency_key and not ignore_idempotency:
                existing = self.idempotency.get(idempotency_key)
                if existing and existing in self.tickets:
                    return deepcopy(self.tickets[existing])
            ticket_id = f"TK-{self.ticket_seq}"
            self.ticket_seq += 1
            ticket = {
                "id": ticket_id,
                "name": name,
                "description": description,
                "status": "open",
                "severity": 3,
                "owner": user_id,
                "site_id": "site-north-1",
                "assignee": None,
                "created_at": "2026-11-21T11:00:00Z",
            }
            self.tickets[ticket_id] = ticket
            if idempotency_key:
                self.idempotency[idempotency_key] = ticket_id
            self.history.setdefault(ticket_id, []).append(
                {"id": f"EV-{self.event_seq}", "ticket_id": ticket_id, "status": "open", "at": "2026-11-21T11:00:00Z"}
            )
            self.event_seq += 1
            return public_ticket(ticket)

    def cancel_ticket(self, ticket_id: str, *, resurrect: bool = False) -> str:
        canonical = self.canonical_ticket_id(ticket_id)
        with self.lock:
            ticket = self.tickets.get(canonical)
            if ticket is None:
                return "missing"
            if ticket.get("assignee"):
                return "conflict"
            ticket["status"] = "cancelled"
            self.history.setdefault(canonical, []).append(
                {"id": f"EV-{self.event_seq}", "ticket_id": canonical, "status": "cancelled", "at": "2026-11-21T11:30:00Z"}
            )
            self.event_seq += 1
            self.deleted.add(canonical)
            if resurrect:
                self.resurrected.add(canonical)
            return "ok"

    def technician_tickets(self, tech_id: str) -> list[dict[str, Any]]:
        canonical = self.canonical_tech_id(tech_id)
        with self.lock:
            return [
                public_ticket(ticket)
                for ticket_id, ticket in self.tickets.items()
                if ticket_id not in self.deleted and ticket.get("assignee") == canonical
            ]

    def ticket_history(self, ticket_id: str) -> list[dict[str, Any]] | None:
        canonical = self.canonical_ticket_id(ticket_id)
        with self.lock:
            events = self.history.get(canonical)
            return deepcopy(events) if events is not None else None

    def snapshot(self) -> dict[str, Any]:
        with self.lock:
            return {
                "sites": deepcopy(self.sites),
                "tickets": deepcopy(self.tickets),
                "history": deepcopy(self.history),
                "idempotency": dict(self.idempotency),
                "deleted": sorted(self.deleted),
                "resurrected": sorted(self.resurrected),
                "active_fault_id": self.active_fault_id,
                "request_count": self.request_count,
            }
