"""Pipeline orchestrator and condition runner."""

from __future__ import annotations

import copy
import time
from dataclasses import replace
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from agenticapi.agents.base import AgentContext
from agenticapi.agents.code_renderer import write_case
from agenticapi.agents.generator import (
    GENERATION_ACCOUNTING_KEY,
    GeneratorAgent,
    LLMGenerationError,
)
from agenticapi.agents.oracle import OracleAgent
from agenticapi.agents.planner import PlannerAgent
from agenticapi.agents.repairer import RepairerAgent
from agenticapi.agents.spec_analyst import SpecAnalystAgent
from agenticapi.agents.validator import ValidatorAgent
from agenticapi.config import Settings
from agenticapi.evaluation.baselines import legacy_cases
from agenticapi.evaluation.conditions import ConditionSpec
from agenticapi.evaluation.domains import SHOP_DOMAIN, DomainBundle
from agenticapi.evaluation.fault_runner import run_fault_suite
from agenticapi.evaluation.metrics import coverage_metrics, summarize
from agenticapi.execution.executor import ExecutionEngine
from agenticapi.llm.gateway import LLMGateway
from agenticapi.llm.provider import DeterministicProvider, LLMProvider, build_provider
from agenticapi.models import (
    APISpec,
    ConditionResult,
    ConditionStatus,
    DependencyGraph,
    ExecutionResult,
    ExperimentConfig,
    TestCase,
    write_json,
)


class Orchestrator:
    def __init__(
        self,
        settings: Settings,
        spec: APISpec,
        graph: DependencyGraph,
        server: Any,
        run_dir: Path,
        *,
        provider: LLMProvider | None = None,
        config_template: ExperimentConfig | None = None,
        domain: DomainBundle = SHOP_DOMAIN,
    ) -> None:
        self.settings = settings
        self.spec = spec
        self.graph = graph
        self.server = server
        self.run_dir = run_dir
        self.provider = provider
        self.config_template = config_template
        self.domain = domain

    def run_condition(self, condition: ConditionSpec, seed: int = 1) -> ConditionResult:
        started = time.perf_counter()
        condition_dir = self.run_dir / condition.condition_id / f"seed-{seed}"
        condition_dir.mkdir(parents=True, exist_ok=True)
        config = replace(
            self.config_template or ExperimentConfig(),
            name=condition.condition_id,
            condition_id=condition.condition_id,
            spec_path=self.spec.source_path,
            conditions=[condition.condition_id],
            seeds=[seed],
            fault_ids=self.domain.applicable_fault_ids(self.spec.operations),
            output_dir=str(self.run_dir),
            allow_llm_fallback=condition.allow_fallback,
            llm_timeout_seconds=int(self.settings.llm_timeout_seconds),
            llm_provider=self.settings.llm_provider,
            llm_model=self.settings.llm_model,
        )
        if condition.max_cases_total is not None:
            config = replace(config, max_cases_total=condition.max_cases_total)
        if condition.max_cases_per_operation is not None:
            config = replace(config, max_cases_per_operation=condition.max_cases_per_operation)
        provider = self.provider
        if provider is None:
            provider = (
                build_provider(self.settings, seed=seed)
                if condition.use_llm
                else DeterministicProvider()
            )
        gateway = LLMGateway(provider, self.settings, max_calls=config.max_llm_calls)
        context = AgentContext(
            settings=self.settings,
            spec=self.spec,
            graph=self.graph,
            config=config,
            artifact_dir=condition_dir,
            gateway=gateway,
            use_llm=condition.use_llm,
            allow_fallback=condition.allow_fallback,
        )
        context.extra["seed"] = seed
        context.extra["randomize"] = condition.randomized
        context.extra["llm_roles"] = _llm_roles(condition)
        result = ConditionResult(
            condition=condition.condition_id,
            seed=seed,
            status=ConditionStatus.COMPLETED,
            provider=gateway.provider.name,
            is_llm=gateway.is_llm,
            artifact_dir=str(condition_dir),
        )
        repair_metrics = {
            "attempted": 0,
            "repaired": 0,
            "llm_repaired": 0,
            "llm_rejected": 0,
            "fallback_repaired": 0,
            "rejected": 0,
            "post_repair_valid": 0,
        }
        feedback_metrics = {"requested": False, "events": 0, "adaptations": 0}
        adapted_cases: list[TestCase] = []
        try:
            if condition.use_llm and not gateway.available:
                result.status = ConditionStatus.BLOCKED
                result.errors.append(
                    "LLM condition blocked: configured provider is unavailable. "
                    "For local Ollama set AGENTICAPI_LLM_PROVIDER=ollama and "
                    "AGENTICAPI_LLM_MODEL; for OpenAI-compatible endpoints set "
                    "AGENTICAPI_LLM_API_KEY. Deterministic conditions remain available."
                )
                return self._finish(result, started, condition, context)
            analysis = SpecAnalystAgent().run(context)
            write_json(condition_dir / "analysis.json", analysis)
            plan = (
                PlannerAgent().run(context, analysis)
                if condition.use_planner
                else PlannerAgent.default_plan(context)
            )
            write_json(condition_dir / "plan.json", plan)
            cases = legacy_cases(context) if condition.legacy else GeneratorAgent().run(context, plan, analysis)
            initial_accounting = copy.deepcopy(
                context.extra.get(GENERATION_ACCOUNTING_KEY)
                or {
                    "source": "legacy",
                    "budget_limit": config.max_cases_total,
                    "raw_generated_attempts": len(cases),
                    "raw_attempts_within_budget": len(cases),
                    "llm_raw_attempts": 0,
                    "invalid_generated_cases": 0,
                    "duplicate_generated_cases": 0,
                    "base_cases_before_cap": len(cases),
                    "base_cases_after_cap": len(cases),
                    "base_cases_dropped_by_cap": 0,
                    "feedback_cases_generated": 0,
                }
            )
            feedback_accounting: dict[str, Any] | None = None
            write_json(condition_dir / "cases_raw.json", cases)
            validation = ValidatorAgent().run(context, cases)
            write_json(condition_dir / "validation.json", validation)
            result.cases_generated = len(cases)
            result.cases_valid = validation.valid_count
            executable: list[TestCase] = validation.valid if condition.use_validator else list(cases)
            if condition.use_repair and validation.invalid:
                repair = RepairerAgent().run(context, validation)
                write_json(
                    condition_dir / "repair.json",
                    {
                        "attempted": len(validation.invalid),
                        "repaired": repair.repaired,
                        "dropped": repair.dropped,
                        "generated_by": repair.generated_by,
                        "llm_repaired": repair.llm_repaired,
                        "llm_rejected": repair.llm_rejected,
                        "fallback_repaired": repair.fallback_repaired,
                        "rejected": repair.rejected,
                        "outcomes": repair.outcomes,
                        "notes": repair.notes,
                    },
                )
                executable = list(repair.cases)
                if not condition.use_validator:
                    executable.extend(repair.rejected_cases)
                result.cases_valid = len(executable)
                repair_metrics = {
                    "attempted": len(validation.invalid),
                    "repaired": repair.repaired,
                    "llm_repaired": repair.llm_repaired,
                    "llm_rejected": repair.llm_rejected,
                    "fallback_repaired": repair.fallback_repaired,
                    "rejected": repair.rejected,
                    "post_repair_valid": len(repair.cases),
                }
            result.execution_feedback_applied = False
            write_json(condition_dir / "cases_executable.json", executable)
            generated_tests = [
                write_case(case, condition_dir / "generated_tests") for case in executable
            ]
            write_json(
                condition_dir / "generated_tests.json",
                [
                    {
                        "case_id": item.case_id,
                        "file_path": item.file_path,
                        "valid": item.valid,
                        "errors": item.errors,
                    }
                    for item in generated_tests
                ],
            )
            invalid_code = [item for item in generated_tests if not item.valid]
            if invalid_code:
                result.errors.append(
                    f"{len(invalid_code)} generated test file(s) failed the code policy"
                )
                executable = [
                    case
                    for case, item in zip(executable, generated_tests, strict=False)
                    if item.valid
                ]
            engine = ExecutionEngine(self.server.base_url)
            oracle = OracleAgent()
            clean_results = []
            clean_execution: list[dict[str, Any]] = []
            clean_records_by_id: dict[str, dict[str, Any]] = {}
            for case in executable:
                record = engine.execute(case)
                outcome = oracle.evaluate(
                    context,
                    case,
                    record,
                    mode=condition.oracle_mode,
                    oracle_variant=condition.oracle_variant,
                )
                clean_results.append(outcome)
                record_dict = record.to_dict()
                clean_records_by_id[case.case_id] = record_dict
                clean_execution.append(
                    {
                        "case": case.to_dict(),
                        "record": record_dict,
                        "oracle": outcome.to_dict(),
                    }
                )
                result.execution_results.append(
                    ExecutionResult(
                        case_id=case.case_id,
                        status=outcome.outcome.value,
                        duration_ms=sum(step.duration_ms for step in record.steps),
                        error="; ".join(outcome.messages[:2]),
                    )
                )
            result.cases_executed = len(clean_results)
            result.oracle_results = clean_results
            feedback_metrics["requested"] = condition.use_execution_feedback
            if (
                condition.use_execution_feedback
                and condition.execution_feedback_enabled
                and clean_results
            ):
                feedback = _execution_feedback(executable, clean_results, clean_execution)
                write_json(condition_dir / "execution_feedback.json", feedback)
                if feedback["operation_ids"]:
                    context.extra["execution_feedback"] = feedback
                    feedback_metrics["events"] = len(feedback["details"])
                    adapted_plan = (
                        PlannerAgent().run(context, analysis)
                        if condition.use_planner
                        else PlannerAgent.default_plan(context)
                    )
                    write_json(condition_dir / "feedback_plan.json", adapted_plan)
                    existing_ids = {case.case_id for case in executable}
                    feedback_candidates = GeneratorAgent().run(
                        context, adapted_plan, analysis
                    )
                    feedback_accounting = copy.deepcopy(
                        context.extra.get(GENERATION_ACCOUNTING_KEY) or {}
                    )
                    adapted_cases = [
                        case
                        for case in feedback_candidates
                        if case.case_id not in existing_ids
                    ]
                    for case in adapted_cases:
                        case.metadata = {
                            **case.metadata,
                            "adaptation": "execution_feedback",
                        }
                    if adapted_cases:
                        adapted_validation = ValidatorAgent().run(context, adapted_cases)
                        candidates = (
                            adapted_validation.valid
                            if condition.use_validator
                            else adapted_cases
                        )
                        adapted_tests = [
                            write_case(case, condition_dir / "generated_tests")
                            for case in candidates
                        ]
                        policy_valid = [
                            (case, item)
                            for case, item in zip(candidates, adapted_tests, strict=False)
                            if item.valid
                        ]
                        new_executable = [case for case, _ in policy_valid]
                        generated_tests.extend(item for _, item in policy_valid)
                        for case in new_executable:
                            record = engine.execute(case)
                            outcome = oracle.evaluate(
                                context,
                                case,
                                record,
                                mode=condition.oracle_mode,
                                oracle_variant=condition.oracle_variant,
                            )
                            clean_results.append(outcome)
                            record_dict = record.to_dict()
                            clean_records_by_id[case.case_id] = record_dict
                            clean_execution.append(
                                {
                                    "case": case.to_dict(),
                                    "record": record_dict,
                                    "oracle": outcome.to_dict(),
                                }
                            )
                            result.execution_results.append(
                                ExecutionResult(
                                    case_id=case.case_id,
                                    status=outcome.outcome.value,
                                    duration_ms=sum(step.duration_ms for step in record.steps),
                                    error="; ".join(outcome.messages[:2]),
                                )
                            )
                        executable.extend(new_executable)
                        result.cases_generated += len(adapted_cases)
                        result.cases_valid += len(new_executable)
                        result.cases_executed = len(clean_results)
                        feedback_metrics["adaptations"] = len(new_executable)
                        result.execution_feedback_applied = bool(new_executable)
                        write_json(condition_dir / "cases_executable.json", executable)
                        write_json(
                            condition_dir / "generated_tests.json",
                            [
                                {
                                    "case_id": item.case_id,
                                    "file_path": item.file_path,
                                    "valid": item.valid,
                                    "errors": item.errors,
                                }
                                for item in generated_tests
                            ],
                        )
            generation_accounting = {
                "initial": initial_accounting,
                "feedback": feedback_accounting,
                "feedback_cases_generated_total": int(
                    initial_accounting.get("feedback_cases_generated", 0)
                )
                + len(adapted_cases),
                "final_executable_cases": len(executable),
            }
            write_json(condition_dir / "generation_accounting.json", generation_accounting)
            write_json(condition_dir / "clean_results.json", clean_results)
            write_json(condition_dir / "clean_execution.json", clean_execution)
            fault_records: dict[str, list[dict[str, Any]]] = {}
            fault_results = (
                run_fault_suite(
                    context,
                    engine,
                    oracle,
                    executable,
                    fault_ids=config.fault_ids,
                    oracle_mode=condition.oracle_mode,
                    oracle_variant=condition.oracle_variant,
                    all_cases=True,
                    records=fault_records,
                    fault_catalogue=self.domain.fault_catalogue,
                    fault_lookup=self.domain.fault_by_id,
                )
                if condition.use_faults
                else {}
            )
            result.fault_results = fault_results
            write_json(condition_dir / "fault_results.json", fault_results)
            write_json(condition_dir / "fault_execution.json", fault_records)
            result.metrics = summarize(
                clean_results,
                fault_results,
                eligible_fault_ids=config.fault_ids,
                cases=executable,
                fault_catalogue=self.domain.fault_catalogue,
                clean_records=clean_records_by_id,
                fault_records=fault_records,
                exercises_fault=self.domain.exercises_fault,
                differential_gt=self.domain.differential_gt,
            )
            result.metrics["coverage"] = coverage_metrics(
                executable,
                operations_total=len(self.spec.operations),
            )
            result.metrics["repair"] = repair_metrics
            result.metrics["execution_feedback"] = feedback_metrics
            result.metrics["execution_feedback_requested"] = condition.use_execution_feedback
            result.metrics["validation"] = validation.to_dict()
            result.metrics["conditions"] = condition.__dict__
            feedback_generated = int(
                initial_accounting.get("feedback_cases_generated", 0) or 0
            ) + len(adapted_cases)
            base_generated = int(initial_accounting.get("base_cases_after_cap", len(cases)))
            result.metrics["case_budget"] = {
                "max_cases_total": config.max_cases_total,
                "max_cases_per_operation": config.max_cases_per_operation,
                "audit_group": condition.audit_group,
                "oracle_variant": condition.oracle_variant,
                "generation_source": initial_accounting.get("source"),
                "feedback_generation_source": (
                    feedback_accounting or {}
                ).get("source"),
                "raw_generated_attempts": int(
                    initial_accounting.get("raw_generated_attempts", 0)
                )
                + int((feedback_accounting or {}).get("raw_generated_attempts", 0)),
                "raw_attempts_within_budget": int(
                    initial_accounting.get("raw_attempts_within_budget", 0)
                )
                + int((feedback_accounting or {}).get("raw_attempts_within_budget", 0)),
                "invalid_generated_cases": int(
                    initial_accounting.get("invalid_generated_cases", 0)
                )
                + int((feedback_accounting or {}).get("invalid_generated_cases", 0)),
                "duplicate_generated_cases": int(
                    initial_accounting.get("duplicate_generated_cases", 0)
                )
                + int((feedback_accounting or {}).get("duplicate_generated_cases", 0)),
                "unique_generated_cases": int(
                    initial_accounting.get("base_cases_before_cap", len(cases))
                ),
                "base_cases_before_cap": int(
                    initial_accounting.get("base_cases_before_cap", len(cases))
                ),
                "base_cases_after_cap": base_generated,
                "base_cases_dropped_by_cap": int(
                    initial_accounting.get("base_cases_dropped_by_cap", 0)
                ),
                "base_generated_cases": base_generated,
                "feedback_generated_cases": feedback_generated,
                "feedback_added_cases": len(adapted_cases),
                "feedback_executed_cases": feedback_metrics["adaptations"],
                "total_generated_cases": base_generated + feedback_generated,
                "final_generated_cases": result.cases_generated,
                "final_executable_cases": len(executable),
                "repair_replaced_cases": repair_metrics["repaired"],
                "accounting": generation_accounting,
            }
            result.llm_calls = gateway.calls
            result.prompt_tokens = gateway.prompt_tokens
            result.completion_tokens = gateway.completion_tokens
            result.cost_usd = gateway.cost_usd
            if not result.cases_executed:
                result.status = ConditionStatus.FAILED
                result.errors.append("condition produced zero executable cases")
        except LLMGenerationError as exc:
            result.status = ConditionStatus.BLOCKED
            result.errors.append(f"LLM generation blocked: {exc}")
        except Exception as exc:  # noqa: BLE001
            result.status = ConditionStatus.FAILED
            result.errors.append(f"{type(exc).__name__}: {exc}")
        return self._finish(result, started, condition, context)

    def _finish(
        self,
        result: ConditionResult,
        started: float,
        condition: ConditionSpec,
        context: AgentContext,
    ) -> ConditionResult:
        result.duration_seconds = time.perf_counter() - started
        result.llm_calls = context.gateway.calls
        result.prompt_tokens = context.gateway.prompt_tokens
        result.completion_tokens = context.gateway.completion_tokens
        result.cost_usd = context.gateway.cost_usd
        result.metrics.setdefault("condition", condition.condition_id)
        result.metrics.setdefault("description", condition.description)
        result.metrics.setdefault("duration_seconds", result.duration_seconds)
        result.metrics.setdefault("llm_calls", result.llm_calls)
        write_json(Path(result.artifact_dir) / "condition_result.json", result)
        write_json(Path(result.artifact_dir) / "traces.json", context.traces)
        return result


def _execution_feedback(
    executable: list[TestCase],
    clean_results: list[Any],
    clean_execution: list[dict[str, Any]],
) -> dict[str, Any]:
    failed_operations: list[str] = []
    details: list[dict[str, Any]] = []
    for case, outcome, item in zip(executable, clean_results, clean_execution, strict=False):
        if outcome.outcome.value == "PASS":
            continue
        if case.operation_id not in failed_operations:
            failed_operations.append(case.operation_id)
        record = item.get("record") or {}
        details.append(
            {
                "case_id": case.case_id,
                "operation_id": case.operation_id,
                "outcome": outcome.outcome.value,
                "messages": list(outcome.messages[:2]),
                "status": record.get("status"),
            }
        )
    return {"operation_ids": failed_operations, "details": details}


def _llm_roles(condition: ConditionSpec) -> set[str] | None:
    if not condition.use_llm:
        return set()
    if condition.condition_id in {"C2_single_llm", "C2_equal_budget"}:
        return {"generation"}
    return {"analysis", "planning", "generation", "repair"}


def new_run_dir(settings: Settings, label: str = "") -> Path:
    stamp = datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ")
    suffix = f"-{label}" if label else ""
    base = settings.artifacts_dir / "runs" / f"{stamp}{suffix}"
    if not base.exists():
        return base
    counter = 2
    while True:
        candidate = settings.artifacts_dir / "runs" / f"{stamp}{suffix}-{counter}"
        if not candidate.exists():
            return candidate
        counter += 1
