"""Integration tests for conditions and the orchestrated pipeline."""

import json
import socket
from dataclasses import fields
from pathlib import Path
from typing import Any

from agenticapi.agents.generator import GeneratorAgent
from agenticapi.agents.orchestrator import Orchestrator
from agenticapi.agents.planner import PlannerAgent
from agenticapi.agents.spec_analyst import SpecAnalystAgent
from agenticapi.evaluation.conditions import CONDITIONS
from agenticapi.evaluation.oracle_ground import check_fault
from agenticapi.llm.provider import LLMProvider, LLMResponse
from agenticapi.models import ConditionStatus
from agenticapi.spec.graph import build_dependency_graph
from agenticapi.spec.loader import load_spec
from tests.conftest import make_settings

ROOT = Path(__file__).resolve().parents[1]


def get_free_port():
    """Get a free TCP port."""
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.bind(("", 0))
    port = s.getsockname()[1]
    s.close()
    return port


def test_ground_truth_oracle():
    """Verify that the ground‑truth oracle correctly detects (or misses) faults
    based on hard‑coded expectations, independent of generated cases."""
    # F01 – status 500
    assert check_fault({"status": 500, "price": 99.99, "name": "Widget"}, "F01") is True

    # F02 – a string price is the injected signature
    assert check_fault({"status": 200, "price": "99.99", "name": "Widget"}, "F02") is True
    assert check_fault({"status": 200, "price": 99.99, "name": "Widget"}, "F02") is False

    # F03 – name omitted should NOT be detected (expect name_present False)
    assert not check_fault({"status": 200, "price": 99.99, "name": "Widget"}, "F03")

    # F04 – negative price accepted
    assert check_fault({"status": 200, "price": -5, "name": "Widget"}, "F04") is True

    # F12 – status 200 instead of 201
    assert check_fault({"status": 200, "price": 99.99, "name": "Widget"}, "F12") is True

    # Context-dependent faults are inconclusive for a flat case dict
    assert check_fault({"status": 200, "price": 99.99, "name": "Widget"}, "F05") is None


def test_c5_no_validator_spec():
    """C5_no_validator: use_validator=False means validator gate is skipped.

    This is verified from the condition specification alone:
    - use_validator=False
    - C5 has use_repair=True (repair still runs independently)
    - C5 has use_execution_feedback=True (flag should be True)
    """
    c5 = CONDITIONS["C5_no_validator"]
    assert c5.use_validator is False, "C5 should have use_validator=False"
    assert c5.use_repair is True, "C5 should have use_repair=True"
    assert c5.use_execution_feedback is True, "C5 should have use_execution_feedback=True"


def test_c6_no_execution_feedback_spec():
    """C6_no_execution_feedback: use_execution_feedback=False.

    The flag should be False regardless of runtime.
    """
    c6 = CONDITIONS["C6_no_execution_feedback"]
    assert c6.use_execution_feedback is False, "C6 should have use_execution_feedback=False"
    assert c6.execution_feedback_enabled is False


def test_c7_no_repair_spec():
    """C7_no_repair: use_execution_feedback=True and use_repair=False.

    The flag should be True and repair should be disabled.
    """
    c7 = CONDITIONS["C7_no_repair"]
    assert c7.use_execution_feedback is True, "C7 should have use_execution_feedback=True"
    assert c7.execution_feedback_enabled is True
    assert c7.use_repair is False, "C7 should have use_repair=False"


def test_c6_c7_difference():
    """C6 and C7 must have opposite execution_feedback_applied flags.

    This is the key differentiation: C6 disables execution feedback,
    C7 enables it while disabling repair.
    """
    c6 = CONDITIONS["C6_no_execution_feedback"]
    c7 = CONDITIONS["C7_no_repair"]
    assert c6.use_execution_feedback is False
    assert c7.use_execution_feedback is True
    assert c6.execution_feedback_enabled is False
    assert c7.execution_feedback_enabled is True
    assert c6.use_repair is True, "C6 should still have repair enabled"
    assert c7.use_repair is False, "C7 should disable repair"


def test_execution_feedback_replans_and_adapts_generation(context):
    analysis = SpecAnalystAgent().run(context)
    base_plan = PlannerAgent().run(context, analysis)
    base_priority = next(
        item.priority for item in base_plan.items if item.operation_id == "list_products"
    )

    context.extra["execution_feedback"] = {
        "operation_ids": ["list_products"],
        "details": [{"case_id": "list_products__functional"}],
    }
    plan = PlannerAgent().run(context, analysis)
    item = next(entry for entry in plan.items if entry.operation_id == "list_products")
    assert item.priority >= base_priority + 1000
    assert "execution feedback" in item.rationale

    cases = GeneratorAgent().run(context, plan, analysis)
    adapted = [case for case in cases if case.metadata.get("adaptation") == "execution_feedback"]
    assert len(adapted) == 1
    assert adapted[0].operation_id == "list_products"
    assert adapted[0].generated_by == "execution_feedback"

def _condition_flags(condition_id: str) -> dict[str, Any]:
    excluded = {"condition_id", "description", "audit_group"}
    condition = CONDITIONS[condition_id]
    return {
        item.name: getattr(condition, item.name)
        for item in fields(condition)
        if item.name not in excluded
    }


def test_day7_ablation_conditions_are_single_variable():
    base = _condition_flags("C3_multi_llm")

    def expect(condition_id: str, **changes: Any) -> None:
        expected = dict(base)
        expected.update(changes)
        assert _condition_flags(condition_id) == expected

    expect("C4_no_planner", use_planner=False)
    expect("C5_no_validator", use_validator=False)
    expect("C8_status_oracle", oracle_mode="status")
    expect("D7_execution_feedback", execution_feedback_enabled=True)
    expect("D7_no_repair", use_repair=False)

    assert {
        name for name in base if _condition_flags("C6_no_execution_feedback")[name] != base[name]
    } == {"use_execution_feedback"}
    assert {
        name
        for name in base
        if _condition_flags("C7_no_repair")[name] != base[name]
    } == {"use_repair", "execution_feedback_enabled"}


class _AblationProvider(LLMProvider):
    name = "ablation-test"
    is_llm = True

    def __init__(self) -> None:
        self.generation_calls = 0

    @property
    def configured(self) -> bool:
        return True

    @property
    def model(self) -> str:
        return self.name

    def complete(self, messages, *, response_schema=None, task="", timeout=None):
        if task == "spec_analysis":
            payload: dict[str, Any] = {"summary": "ablation test"}
        elif task == "planning":
            payload = {"items": []}
        elif task == "generation":
            self.generation_calls += 1
            if self.generation_calls == 1:
                payload = {
                    "cases": [
                        {
                            "case_id": "health__ok",
                            "operation_id": "health",
                            "technique": "functional",
                            "description": "valid",
                            "steps": [
                                {"method": "GET", "path": "/health", "expected_status": 200}
                            ],
                            "expected_status": 200,
                            "assertions": [{"kind": "status", "expected": 200}],
                        },
                        {
                            "case_id": "health__fail",
                            "operation_id": "health",
                            "technique": "negative",
                            "description": "clean failure",
                            "steps": [
                                {"method": "GET", "path": "/health", "expected_status": 500}
                            ],
                            "expected_status": 500,
                            "assertions": [{"kind": "status", "expected": 500}],
                        },
                        {
                            "case_id": "products__invalid",
                            "operation_id": "list_products",
                            "technique": "negative",
                            "description": "invalid path",
                            "steps": [
                                {
                                    "method": "GET",
                                    "path": "/not-documented",
                                    "expected_status": 999,
                                }
                            ],
                            "expected_status": 999,
                            "assertions": [{"kind": "status", "expected": 999}],
                        },
                    ]
                }
            else:
                payload = {
                    "cases": [
                        {
                            "case_id": "health__feedback",
                            "operation_id": "health",
                            "technique": "functional",
                            "description": "feedback adapted",
                            "steps": [
                                {"method": "GET", "path": "/health", "expected_status": 200}
                            ],
                            "expected_status": 200,
                            "assertions": [{"kind": "status", "expected": 200}],
                        }
                    ]
                }
        elif task == "repair":
            payload = {"cases": []}
        else:
            payload = {}
        text = json.dumps(payload)
        return LLMResponse(
            provider=self.name,
            model=self.model,
            text=text,
            parsed=payload,
            prompt_tokens=1,
            completion_tokens=1,
            is_llm=True,
        )


def _run_ablation(tmp_path, live_server, condition_id: str):
    spec = load_spec(ROOT / "datasets" / "shop_openapi3_v2.json")
    settings = make_settings(tmp_path / "settings", llm_model="ablation-test")
    run_dir = tmp_path / condition_id
    orchestrator = Orchestrator(
        settings,
        spec,
        build_dependency_graph(spec),
        live_server,
        run_dir,
        provider=_AblationProvider(),
    )
    result = orchestrator.run_condition(CONDITIONS[condition_id], seed=1)
    case_dir = run_dir / condition_id / "seed-1"
    cases = json.loads((case_dir / "cases_executable.json").read_text())
    return result, case_dir, cases


def test_validator_ablation_keeps_cases_rejected_by_repair(tmp_path, live_server):
    baseline, _, baseline_cases = _run_ablation(
        tmp_path, live_server, "C3_multi_llm"
    )
    ablated, _, ablated_cases = _run_ablation(
        tmp_path, live_server, "C5_no_validator"
    )

    assert baseline.status is ConditionStatus.COMPLETED
    assert ablated.status is ConditionStatus.COMPLETED
    assert {case["case_id"] for case in baseline_cases} == {
        "health__ok",
        "health__fail",
    }
    assert {case["case_id"] for case in ablated_cases} == {
        "health__ok",
        "health__fail",
        "products__invalid",
    }


def test_feedback_and_repair_ablations_change_runtime_behavior(tmp_path, live_server):
    baseline, baseline_dir, baseline_cases = _run_ablation(
        tmp_path, live_server, "C3_multi_llm"
    )
    feedback, feedback_dir, feedback_cases = _run_ablation(
        tmp_path, live_server, "D7_execution_feedback"
    )
    no_repair, no_repair_dir, no_repair_cases = _run_ablation(
        tmp_path, live_server, "D7_no_repair"
    )

    assert baseline.execution_feedback_applied is False
    assert not (baseline_dir / "execution_feedback.json").exists()
    assert (baseline_dir / "repair.json").exists()

    assert feedback.execution_feedback_applied is True
    assert (feedback_dir / "execution_feedback.json").exists()
    assert (feedback_dir / "feedback_plan.json").exists()
    assert len(feedback_cases) == len(baseline_cases) + 1

    assert no_repair.execution_feedback_applied is False
    assert not (no_repair_dir / "repair.json").exists()
    assert no_repair_cases == baseline_cases
