from __future__ import annotations

import copy
import json
from typing import Any

from agenticapi.agents.base import AgentContext
from agenticapi.agents.generator import GENERATION_ACCOUNTING_KEY, GeneratorAgent
from agenticapi.agents.planner import PlannerAgent
from agenticapi.agents.repairer import RepairerAgent
from agenticapi.agents.spec_analyst import SpecAnalystAgent
from agenticapi.agents.validator import ValidatorAgent
from agenticapi.evaluation.deskops_domain import (
    deskops_differential_ground_truth,
    deskops_observed_fault_signature,
)
from agenticapi.evaluation.ground_truth import (
    differential_ground_truth,
    observed_fault_signature,
)
from agenticapi.evaluation.metrics import summarize
from agenticapi.evaluation.runner import aggregate
from agenticapi.llm.gateway import LLMGateway
from agenticapi.llm.provider import LLMProvider
from agenticapi.models import (
    ConditionResult,
    ConditionStatus,
    LLMResponse,
    OracleResult,
    Outcome,
    RequestStep,
    Technique,
    TestCase,
)


class PayloadProvider(LLMProvider):
    name = "fake"
    is_llm = True

    def __init__(self, payload: dict[str, Any]) -> None:
        self.payload = payload

    @property
    def configured(self) -> bool:
        return True

    @property
    def model(self) -> str:
        return "fake-model"

    def complete(self, messages, *, response_schema=None, task="", timeout=None) -> LLMResponse:
        text = json.dumps(self.payload)
        return LLMResponse(
            provider=self.name,
            model=self.model,
            text=text,
            parsed=self.payload,
            prompt_tokens=1,
            completion_tokens=1,
            is_llm=True,
        )


def _llm_context(context: AgentContext, payload: dict[str, Any]) -> AgentContext:
    context.use_llm = True
    context.extra["llm_roles"] = {"generation"}
    context.gateway = LLMGateway(PayloadProvider(payload))
    return context


def _valid_llm_case(case_id: str) -> dict[str, Any]:
    return {
        "case_id": case_id,
        "operation_id": "health",
        "technique": "functional",
        "description": "LLM health check",
        "steps": [{"method": "GET", "path": "/health", "expected_status": 200}],
        "assertions": [{"kind": "status", "expected": 200}],
        "expected_status": 200,
    }


def _record(steps: list[dict[str, Any]]) -> dict[str, Any]:
    return {"case_id": "case", "steps": steps, "error": ""}


def _gt_case(case_id: str) -> TestCase:
    return TestCase(
        case_id=case_id,
        operation_id="get_product",
        technique=Technique.FUNCTIONAL,
        steps=[RequestStep(method="GET", path="/products/p1")],
    )


def _gt_step(status: int, price: int | str = 99) -> dict[str, Any]:
    return {
        "index": 1,
        "status_code": status,
        "body": {"price": price, "name": "Widget", "stock": 1},
    }


def test_base_budget_is_capped_before_feedback(context: AgentContext) -> None:
    analysis = SpecAnalystAgent().run(context)
    plan = PlannerAgent().run(context, analysis)
    context.config.max_cases_total = 3
    context.extra["execution_feedback"] = {
        "operation_ids": ["list_products"],
        "details": [{"case_id": "list_products__functional"}],
    }
    cases = GeneratorAgent().run(context, plan, analysis)
    accounting = context.extra[GENERATION_ACCOUNTING_KEY]
    base = [case for case in cases if case.generated_by != "execution_feedback"]
    feedback = [case for case in cases if case.generated_by == "execution_feedback"]

    assert len(base) == 3
    assert accounting["base_cases_after_cap"] == 3
    assert accounting["base_cases_before_cap"] > 3
    assert accounting["base_cases_dropped_by_cap"] > 0
    assert accounting["feedback_cases_generated"] == 1
    assert len(feedback) == 1
    assert len(cases) == len(base) + len(feedback)


def test_invalid_llm_entries_consume_the_base_budget(context: AgentContext) -> None:
    invalid_one = _valid_llm_case("invalid_1")
    invalid_one["operation_id"] = "missing_operation"
    invalid_two = _valid_llm_case("invalid_2")
    invalid_two["operation_id"] = "another_missing_operation"
    context = _llm_context(
        context,
        {"cases": [invalid_one, invalid_two, _valid_llm_case("llm_valid")]},
    )
    context.config.max_cases_total = 3
    plan = PlannerAgent.default_plan(context)
    cases = GeneratorAgent().run(context, plan)
    accounting = context.extra[GENERATION_ACCOUNTING_KEY]

    assert [case.case_id for case in cases] == ["llm_valid"]
    assert accounting["llm_raw_attempts"] == 3
    assert accounting["raw_attempts_within_budget"] >= 3
    assert accounting["invalid_generated_cases"] >= 2
    assert accounting["base_cases_after_cap"] == 1


def test_duplicate_generation_identity_is_accounted(context: AgentContext) -> None:
    context = _llm_context(
        context,
        {"cases": [_valid_llm_case("dup_1"), _valid_llm_case("dup_2")]},
    )
    context.config.max_cases_total = 4
    cases = GeneratorAgent().run(context, PlannerAgent.default_plan(context))
    accounting = context.extra[GENERATION_ACCOUNTING_KEY]

    assert len(cases) == 1
    assert accounting["duplicate_generated_cases"] == 1
    assert accounting["base_cases_before_cap"] == 1


def test_repair_does_not_change_generation_accounting(context: AgentContext) -> None:
    analysis = SpecAnalystAgent().run(context)
    plan = PlannerAgent().run(context, analysis)
    GeneratorAgent().run(context, plan, analysis)
    accounting = copy.deepcopy(context.extra[GENERATION_ACCOUNTING_KEY])
    invalid = TestCase(
        case_id="repair_me",
        operation_id="health",
        technique=Technique.FUNCTIONAL,
        steps=[RequestStep(method="GET", path="/health")],
    )
    report = ValidatorAgent().run(context, [invalid])
    RepairerAgent().run(context, report)

    assert context.extra[GENERATION_ACCOUNTING_KEY] == accounting


def test_aggregate_reports_two_budget_and_ground_truth_fields() -> None:
    result = ConditionResult(
        condition="C1_schema",
        seed=1,
        status=ConditionStatus.COMPLETED,
        cases_generated=5,
        cases_valid=5,
        cases_executed=5,
        duration_seconds=0.1,
        metrics={
            "case_budget": {
                "base_generated_cases": 3,
                "base_cases_dropped_by_cap": 1,
                "feedback_generated_cases": 2,
                "feedback_added_cases": 2,
                "feedback_executed_cases": 2,
                "total_generated_cases": 5,
                "final_executable_cases": 5,
                "raw_generated_attempts": 9,
                "invalid_generated_cases": 2,
                "duplicate_generated_cases": 1,
                "repair_replaced_cases": 1,
            },
            "ground_truth": {
                "comparable_case_pairs": 3,
                "unresolved_case_pairs": 1,
                "unresolved_fault_count": 2,
            },
        },
    )
    summary = aggregate([result], ["C1_schema"], [1])
    conditions = summary["conditions"]["C1_schema"]

    assert conditions["base_generated_cases_mean"] == 3.0
    assert conditions["feedback_generated_cases_mean"] == 2.0
    assert conditions["total_generated_cases_mean"] == 5.0
    assert conditions["final_executable_cases_mean"] == 5.0
    assert conditions["repair_replaced_cases_mean"] == 1.0
    assert conditions["ground_truth_unresolved_cases_mean"] == 1.0


def test_mixed_and_missing_evidence_are_unresolved() -> None:
    case = {
        "case_id": "mixed",
        "steps": [
            {"method": "GET", "path": "/products/p1"},
            {"method": "GET", "path": "/products/p1"},
        ],
    }
    mixed = _record(
        [_gt_step(500), {"index": 2, "status_code": 200, "body": {"price": 99}}]
    )
    clean = _record([_gt_step(200), _gt_step(200)])
    empty = _record([])

    fault_positive = _record([_gt_step(500)])

    assert observed_fault_signature(case, mixed, "F01") is None
    assert differential_ground_truth(case, clean, mixed, "F01") is None
    assert differential_ground_truth(case, None, fault_positive, "F01") is None
    assert differential_ground_truth(case, empty, fault_positive, "F01") is None
    assert differential_ground_truth(case, clean, fault_positive, "F01") is True


def test_desktop_domain_uses_tri_state_ground_truth() -> None:
    case = {
        "case_id": "deskops",
        "steps": [
            {"method": "GET", "path": "/tickets/TK-1001"},
            {"method": "GET", "path": "/tickets/TK-1001"},
        ],
    }
    fault = _record(
        [
            {"index": 1, "status_code": 500, "body": {}},
            {"index": 2, "status_code": 200, "body": {}},
        ]
    )
    clean = _record(
        [
            {"index": 1, "status_code": 200, "body": {}},
            {"index": 2, "status_code": 200, "body": {}},
        ]
    )

    assert deskops_observed_fault_signature(case, fault, "L01") is None
    assert deskops_differential_ground_truth(case, clean, fault, "L01") is None
    assert (
        deskops_differential_ground_truth(
            case,
            clean,
            _record([{"index": 1, "status_code": 500, "body": {}}]),
            "L01",
        )
        is True
    )


def test_metrics_exclude_unresolved_pairs_and_report_zero_denominator() -> None:
    positive = _gt_case("positive")
    negative = _gt_case("negative")
    unresolved = _gt_case("unresolved")
    clean = [
        OracleResult(case_id="positive", outcome=Outcome.PASS),
        OracleResult(case_id="negative", outcome=Outcome.PASS),
        OracleResult(case_id="unresolved", outcome=Outcome.PASS),
    ]
    fault_results = {
        "F02": [
            OracleResult(case_id="positive", outcome=Outcome.PASS),
            OracleResult(case_id="negative", outcome=Outcome.PASS),
            OracleResult(case_id="unresolved", outcome=Outcome.PASS),
        ]
    }
    fault_records = {
        "F02": [
            {
                "case": positive.to_dict(),
                "record": _record([_gt_step(200, "bad")]),
            },
            {
                "case": negative.to_dict(),
                "record": _record([_gt_step(200)]),
            },
            {
                "case": unresolved.to_dict(),
                "record": _record([_gt_step(200, "bad")]),
            },
        ]
    }
    clean_records = {
        "positive": _record([_gt_step(200)]),
        "negative": _record([_gt_step(200)]),
    }
    metrics = summarize(
        clean,
        fault_results,
        eligible_fault_ids=["F02"],
        cases=[positive, negative, unresolved],
        clean_records=clean_records,
        fault_records=fault_records,
    )
    ground_truth = metrics["ground_truth"]
    details = metrics["fault_details"]["F02"]

    assert ground_truth["observed_faults"] == ["F02"]
    assert ground_truth["comparable_case_pairs"] == 2
    assert ground_truth["unresolved_case_pairs"] == 1
    assert details["ground_truth_status"] == "positive"
    assert details["ground_truth_comparable_cases"] == 2
    assert details["ground_truth_unresolved_cases"] == 1

    unresolved_only = summarize(
        [OracleResult(case_id="unresolved", outcome=Outcome.PASS)],
        {
            "F02": [
                OracleResult(case_id="unresolved", outcome=Outcome.PASS),
            ]
        },
        eligible_fault_ids=["F02"],
        cases=[unresolved],
        fault_records={"F02": [{"case": unresolved.to_dict(), "record": _record([_gt_step(200, "bad")])}]},
    )
    unresolved_metrics = unresolved_only["ground_truth"]
    assert unresolved_metrics["unresolved_faults"] == ["F02"]
    assert unresolved_metrics["comparable_faults"] == 0
    assert unresolved_metrics["oracle_gap_rate"] is None
    assert unresolved_metrics["spurious_detection_rate"] is None
    assert unresolved_metrics["agreement_rate"] is None
