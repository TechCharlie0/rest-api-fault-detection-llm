"""Runner aggregation, charts, and CLI smoke tests."""

from __future__ import annotations

import json
from pathlib import Path

from agenticapi.agents.orchestrator import new_run_dir
from agenticapi.cli import main
from agenticapi.config import Settings
from agenticapi.evaluation.charts import bar_chart
from agenticapi.evaluation.conditions import condition_by_id
from agenticapi.evaluation.runner import aggregate, load_experiment_config, run_experiment
from agenticapi.models import (
    ConditionResult,
    ConditionStatus,
    ExperimentConfig,
    OracleResult,
    Outcome,
)


def test_aggregate_and_chart(tmp_path: Path):
    results = [
        ConditionResult(
            condition="C1_schema",
            seed=1,
            status=ConditionStatus.COMPLETED,
            cases_generated=2,
            cases_valid=2,
            cases_executed=2,
            oracle_results=[
                OracleResult(case_id="a", outcome=Outcome.PASS),
                OracleResult(case_id="b", outcome=Outcome.FAIL, failure_kind="status"),
            ],
            metrics={"pass_rate": 0.5, "fault_detection_rate": 1.0, "faults_detected": 12},
            duration_seconds=0.1,
        )
    ]
    summary = aggregate(results, ["C1_schema"], [1])
    assert summary["conditions"]["C1_schema"]["pass_rate_mean"] == 0.5
    assert summary["conditions"]["C1_schema"]["fault_detection_rate_mean"] == 1.0
    artifact = tmp_path / "summary.json"
    artifact.write_text(json.dumps(summary), encoding="utf-8")
    assert json.loads(artifact.read_text())["totals"]["completed"] == 1
    svg = bar_chart({"C1": 1.0}, title="Fault detection", max_value=1.0)
    assert svg.startswith("<svg")
    assert "C1" in svg


def test_cli_check_and_conditions(capsys):
    assert main(["check"]) == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["operation_nodes"] == 15
    assert main(["conditions"]) == 0
    listing = capsys.readouterr().out
    assert "C1_schema" in listing
    assert "C8_status_oracle" in listing


def test_audit_conditions_declare_budgets_and_oracle() -> None:
    assert condition_by_id("C0_legacy").oracle_mode == "legacy"
    assert condition_by_id("C0_full_oracle").oracle_mode == "full"
    for condition_id in ("C1_equal_budget", "C2_equal_budget", "C3_equal_budget"):
        condition = condition_by_id(condition_id)
        assert condition.max_cases_total == 15
        assert condition.max_cases_per_operation == 1
        assert condition.oracle_mode == "full"
        assert condition.audit_group == "equal-budget"
    full_budget = condition_by_id("C1_full_budget")
    assert full_budget.max_cases_total == 80
    assert full_budget.max_cases_per_operation == 8


def test_equal_budget_conditions_generate_same_case_count(tmp_path: Path) -> None:
    settings = Settings(
        root=Path(__file__).resolve().parent.parent,
        artifacts_dir=tmp_path / "artifacts",
        datasets_dir=Path(__file__).resolve().parent.parent / "datasets",
        configs_dir=Path(__file__).resolve().parent.parent / "configs",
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
    config = ExperimentConfig(spec_path="datasets/shop_openapi3.json", seeds=[1])
    summary = run_experiment(
        settings,
        config,
        condition_ids=["C0_full_oracle", "C1_equal_budget"],
        seeds=[1],
        run_faults=False,
        label="equal-budget-test",
    )
    conditions = summary["conditions"]
    assert conditions["C0_full_oracle"]["cases_generated_mean"] == 15
    assert conditions["C1_equal_budget"]["cases_generated_mean"] == 15
    assert conditions["C0_full_oracle"]["max_cases_total_mean"] == 15
    assert conditions["C1_equal_budget"]["audit_group"] == "equal-budget"


def test_new_run_dir_never_overwrites_an_existing_run(tmp_path: Path) -> None:
    settings = Settings.from_env(Path(__file__).resolve().parent.parent)
    settings.artifacts_dir = tmp_path
    first = new_run_dir(settings, "seed-study")
    first.mkdir(parents=True)
    second = new_run_dir(settings, "seed-study")
    second.mkdir(parents=True)
    third = new_run_dir(settings, "seed-study")
    assert len({first, second, third}) == 3
    assert all(path.parent == first.parent for path in (first, second, third))
    assert first.name.startswith(second.name.split("-seed-study")[0])
    assert second.name.endswith("-2")
    assert third.name.endswith("-3")


def test_day6_equal_budget_config_declares_common_budget() -> None:
    root = Path(__file__).resolve().parent.parent
    config = load_experiment_config(root / "configs" / "day6_equal_budget.json")
    assert config.spec_path == "datasets/shop_openapi3_v2.json"
    assert config.conditions == [
        "C0_legacy",
        "C1_schema",
        "C1R_randomized",
        "C2_single_llm",
        "C3_multi_llm",
    ]
    assert config.seeds == list(range(1, 11))
    assert config.max_cases_total == 7
    assert config.max_cases_per_operation == 1
    assert config.max_cost_usd == 0.0
    assert config.allow_llm_fallback is False
    assert config.llm_provider == "ollama"
    assert config.llm_model == "qwen2.5:1.5b"


def test_day6_equal_budget_deterministic_conditions_hit_common_ceiling(
    tmp_path: Path,
) -> None:
    root = Path(__file__).resolve().parent.parent
    settings = Settings(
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
    config = load_experiment_config(root / "configs" / "day6_equal_budget.json")
    summary = run_experiment(
        settings,
        config,
        condition_ids=["C0_legacy", "C1_schema", "C1R_randomized"],
        seeds=[1],
        run_faults=False,
        label="day6-budget-test",
    )
    for condition_id in ("C0_legacy", "C1_schema", "C1R_randomized"):
        condition = summary["conditions"][condition_id]
        assert condition["cases_generated_mean"] == 7, condition_id
        assert condition["cases_executed_mean"] == 7, condition_id
        assert condition["max_cases_total_mean"] == 7, condition_id
        assert condition["max_cases_per_operation_mean"] == 1, condition_id
        assert condition["coverage_operation_mean"] == 1.0, condition_id
