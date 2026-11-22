"""Factory for selecting the local mock API implementation."""

from __future__ import annotations

from collections.abc import Callable

from agenticapi.mock_api.deskops import DeskOpsMockAPIServer
from agenticapi.mock_api.server import MockAPIServer

SERVERS: dict[
    str, Callable[..., MockAPIServer | DeskOpsMockAPIServer]
] = {
    "shop": MockAPIServer,
    "deskops": DeskOpsMockAPIServer,
}

__all__ = ["SERVERS", "build_mock_server"]


def build_mock_server(
    name: str = "shop",
    *,
    port: int = 0,
    fault_id: str | None = None,
) -> MockAPIServer | DeskOpsMockAPIServer:
    try:
        factory = SERVERS[name]
    except KeyError as exc:
        known = ", ".join(SERVERS)
        raise ValueError(f"unknown mock server {name!r}; expected one of: {known}") from exc
    return factory(port=port, fault_id=fault_id)
