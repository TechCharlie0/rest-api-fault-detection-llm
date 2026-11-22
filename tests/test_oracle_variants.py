"""Oracle-variant reliability audit tests."""

from __future__ import annotations

from pathlib import Path

import pytest

from agenticapi.agents.base import AgentContext
from agenticapi.agents.oracle import OracleAgent
from agenticapi.config import Settings
from agenticapi.evaluation.conditions import condition_by_id
from agenticapi.evaluation.oracle_ground import (
    GROUND_TRUTH,
    ORACLE_VARIANTS,
    oracle_variant_by_id,
)
from agenticapi.evaluation.runner import run_experiment
from agenticapi.execution.executor import ExecutionRecord, StepExecution
from agenticapi.llm.gateway import LLMGateway
from agenticapi.llm.provider import DeterministicProvider
from agenticapi.models import (
    ExperimentConfig,
    OracleResult,
    Outcome,
    RequestStep,
    Technique,
    TestCase,
)
from agenticapi.spec.graph import build_dependency_graph
from agenticapi.spec.loader import load_spec


def _settings(tmp_path: Path) -> Settings:
    root = Path(__file__).resolve().parent.parent
    return Settings(
        root=root,
        artifacts_dir=tmp_path / "artifacts",
        datasets_dir=root / "datasets",
        configs_dir=root / "configs",
        llm_provider="ollama",
        llm_api_key="",
        llm_base_url="http://localhost:11434",
        llm_model="qwen2.5:1.5b",
        llm_timeout_seconds=5.0,
        llm_max_retries=0,
        input_price_per_million=None,
        output_price_per_million=None,
        default_base_url="http://127.0.0.1:8765",
        default_token="token-alice",
    )


def _context(tmp_path: Path) -> AgentContext:
    root = Path(__file__).resolve().parent.parent
    settings = _settings(tmp_path)
    spec = load_spec(str(root / "datasets" / "shop_openapi3.json"))
    graph = build_dependency_graph(spec)
    gateway = LLMGateway(DeterministicProvider(), settings, max_calls=1)
    return AgentContext(
        settings=settings,
        spec=spec,
        graph=graph,
        config=ExperimentConfig(),
        artifact_dir=tmp_path,
        gateway=gateway,
    )


def _evaluate(
    context: AgentContext,
    *,
    variant: str = "canonical",
    technique: Technique = Technique.FUNCTIONAL,
    expected: int = 200,
    status: int = 200,
    body: object = None,
) -> OracleResult:
    case = TestCase(
        case_id="audit-case",
        operation_id="get_product",
        technique=technique,
        steps=[RequestStep(method="GET", path="/products/p1", expected_status=expected)],
    )
    record = ExecutionRecord(
        case_id="audit-case",
        steps=[
            StepExecution(
                index=1,
                method="GET",
                path="/products/p1",
                status_code=status,
                body=body,
            )
        ],
    )
    return OracleAgent().evaluate(context, case, record, mode="full", oracle_variant=variant)


def _signature(result: OracleResult) -> tuple[object, object, object, object]:
    return (result.outcome, result.failure_kind, result.messages, result.step_results)


def test_oracle_variants_are_documented_and_lookup_is_strict() -> None:
    assert set(ORACLE_VARIANTS) == {
        "canonical",
        "status_only",
        "too_strong",
        "auth_blind",
        "state_blind",
        "false_positive_bias",
    }
    for variant_id, variant in ORACLE_VARIANTS.items():
        assert variant.variant_id == variant_id
        assert variant.description
    with pytest.raises(KeyError):
        oracle_variant_by_id("unknown_variant")


def test_canonical_is_backward_compatible(tmp_path: Path) -> None:
    context = _context(tmp_path)
    case = TestCase(
        case_id="canonical",
        operation_id="get_product",
        technique=Technique.FUNCTIONAL,
        steps=[RequestStep(method="GET", path="/products/p1", expected_status=200)],
    )
    record = ExecutionRecord(
        case_id="canonical",
        steps=[StepExecution(index=1, method="GET", path="/products/p1", status_code=200)],
    )
    oracle = OracleAgent()
    default = oracle.evaluate(context, case, record, mode="full")
    explicit = oracle.evaluate(context, case, record, mode="full", oracle_variant="canonical")
    assert _signature(default) == _signature(explicit)


def test_status_only_skips_schema_and_rules(tmp_path: Path) -> None:
    context = _context(tmp_path)
    canonical = _evaluate(context, body={})
    status_only = _evaluate(context, variant="status_only", body={})
    assert canonical.failure_kind == "schema"
    assert status_only.outcome is Outcome.PASS


def test_too_strong_disables_canonical_status_equivalence(tmp_path: Path) -> None:
    context = _context(tmp_path)
    canonical = _evaluate(
        context,
        technique=Technique.NEGATIVE,
        expected=400,
        status=422,
    )
    too_strong = _evaluate(
        context,
        variant="too_strong",
        technique=Technique.NEGATIVE,
        expected=400,
        status=422,
    )
    assert canonical.outcome is Outcome.PASS
    assert too_strong.failure_kind == "status"


def test_auth_blind_ignores_auth_status_failures(tmp_path: Path) -> None:
    context = _context(tmp_path)
    canonical = _evaluate(context, technique=Technique.AUTH, expected=401, status=200)
    auth_blind = _evaluate(
        context,
        variant="auth_blind",
        technique=Technique.AUTH,
        expected=401,
        status=200,
    )
    assert canonical.failure_kind == "status"
    assert auth_blind.outcome is Outcome.PASS


def test_state_blind_ignores_state_failures(tmp_path: Path) -> None:
    context = _context(tmp_path)
    canonical = _evaluate(context, technique=Technique.STATEFUL, expected=409, status=200)
    state_blind = _evaluate(
        context,
        variant="state_blind",
        technique=Technique.STATEFUL,
        expected=409,
        status=200,
    )
    assert canonical.failure_kind == "status"
    assert state_blind.outcome is Outcome.PASS


def test_false_positive_bias_flags_negative_cases(tmp_path: Path) -> None:
    context = _context(tmp_path)
    canonical = _evaluate(context, technique=Technique.NEGATIVE, expected=400, status=400)
    biased = _evaluate(
        context,
        variant="false_positive_bias",
        technique=Technique.NEGATIVE,
        expected=400,
        status=400,
    )
    assert canonical.outcome is Outcome.PASS
    assert biased.failure_kind == "oracle_bias"
    assert biased.outcome is Outcome.FAIL


def test_all_variants_are_deterministic(tmp_path: Path) -> None:
    context = _context(tmp_path)
    for variant_id in ORACLE_VARIANTS:
        first = _evaluate(context, variant=variant_id)
        second = _evaluate(context, variant=variant_id)
        assert _signature(first) == _signature(second)


def test_ground_truth_faults_are_unchanged() -> None:
    assert set(GROUND_TRUTH) == {f"F{index:02d}" for index in range(1, 13)}
    assert GROUND_TRUTH["F01"] == {"status": 500}
    assert GROUND_TRUTH["F12"] == {"status_200_instead_of_201": True}


def test_c6_c7_flags_are_unchanged() -> None:
    c6 = condition_by_id("C6_no_execution_feedback")
    c7 = condition_by_id("C7_no_repair")
    assert c6.use_repair is True
    assert c6.use_execution_feedback is False
    assert c7.use_repair is False
    assert c7.use_execution_feedback is True
    assert c6.oracle_variant == c7.oracle_variant == "canonical"
    assert c6.oracle_mode == c7.oracle_mode == "full"


def test_c9_to_c13_declare_oracle_variants() -> None:
    expected = {
        "C9_oracle_status_only": "status_only",
        "C10_oracle_too_strong": "too_strong",
        "C11_oracle_auth_blind": "auth_blind",
        "C12_oracle_state_blind": "state_blind",
        "C13_oracle_false_positive_bias": "false_positive_bias",
    }
    for condition_id, variant_id in expected.items():
        condition = condition_by_id(condition_id)
        assert condition.oracle_variant == variant_id
        assert condition.oracle_mode == "full"
        assert condition.max_cases_total == 80
        assert condition.max_cases_per_operation == 8
        assert condition.use_llm is False
        assert condition.audit_group == "oracle-defect"


def test_canonical_full_budget_and_measured_equal_budget(tmp_path: Path) -> None:
    settings = _settings(tmp_path)
    config = ExperimentConfig(spec_path="datasets/shop_openapi3.json", seeds=[1])
    summary = run_experiment(
        settings,
        config,
        condition_ids=["C1_full_budget", "C1_equal_budget"],
        seeds=[1],
        run_faults=True,
        label="oracle-variant-test",
    )
    conditions = summary["conditions"]
    assert conditions["C1_full_budget"]["faults_detected_mean"] == 10
    measured_equal_budget = conditions["C1_equal_budget"]["faults_detected_mean"]
    assert 0 <= measured_equal_budget <= 12
    assert conditions["C1_full_budget"]["oracle_variant"] == "canonical"
