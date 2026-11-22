"""Independent DeskOps mock API package."""

from __future__ import annotations

from agenticapi.mock_api.deskops.ids import DESKOPS_DEFAULT_PORT, DESKOPS_FAULT_IDS
from agenticapi.mock_api.deskops.server import DeskOpsMockAPIServer

__all__ = [
    "DESKOPS_DEFAULT_PORT",
    "DESKOPS_FAULT_IDS",
    "DeskOpsMockAPIServer",
]
