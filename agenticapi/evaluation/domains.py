"""Dataset-domain bundles: fault catalogue, ground truth and server selection."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

from agenticapi.evaluation.deskops_domain import (
    deskops_all_faults,
    deskops_applicable_fault_ids,
    deskops_case_exercises_fault,
    deskops_differential_ground_truth,
    deskops_fault_by_id,
)
from agenticapi.evaluation.faults import (
    all_faults,
    applicable_fault_ids,
    fault_by_id,
)
from agenticapi.evaluation.ground_truth import (
    case_exercises_fault,
    differential_ground_truth,
)
from agenticapi.models import Fault, Operation

Case = dict[str, object]
Record = dict[str, object]


@dataclass(frozen=True)
class DomainBundle:
    name: str
    fault_catalogue: list[Fault]
    fault_by_id: Callable[[str], Fault]
    applicable_fault_ids: Callable[[list[Operation]], list[str]]
    exercises_fault: Callable[[Case, str], bool]
    differential_gt: Callable[[Case, Record | None, Record, str], bool | None]


SHOP_DOMAIN = DomainBundle(
    name="shop",
    fault_catalogue=all_faults(),
    fault_by_id=fault_by_id,
    applicable_fault_ids=applicable_fault_ids,
    exercises_fault=case_exercises_fault,
    differential_gt=differential_ground_truth,
)

DESKOPS_DOMAIN = DomainBundle(
    name="deskops",
    fault_catalogue=deskops_all_faults(),
    fault_by_id=deskops_fault_by_id,
    applicable_fault_ids=deskops_applicable_fault_ids,
    exercises_fault=deskops_case_exercises_fault,
    differential_gt=deskops_differential_ground_truth,
)

DOMAINS = {
    "shop": SHOP_DOMAIN,
    "deskops": DESKOPS_DOMAIN,
}

__all__ = [
    "DESKOPS_DOMAIN",
    "DOMAINS",
    "SHOP_DOMAIN",
    "DomainBundle",
    "domain_bundle",
]


def domain_bundle(name: str = "shop") -> DomainBundle:
    try:
        return DOMAINS[name]
    except KeyError as exc:
        known = ", ".join(DOMAINS)
        raise ValueError(f"unknown mock/domain {name!r}; expected one of: {known}") from exc
