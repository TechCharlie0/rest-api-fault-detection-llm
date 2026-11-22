"""Experimental conditions and ablation definitions."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class ConditionSpec:
    condition_id: str
    description: str
    use_llm: bool = False
    use_planner: bool = True
    use_validator: bool = True
    use_repair: bool = False
    use_execution_feedback: bool = True
    execution_feedback_enabled: bool = False
    use_faults: bool = True
    oracle_mode: str = "full"
    oracle_variant: str = "canonical"
    legacy: bool = False
    randomized: bool = False
    allow_fallback: bool = False
    max_cases_total: int | None = None
    max_cases_per_operation: int | None = None
    audit_group: str = "core"


CONDITIONS: dict[str, ConditionSpec] = {
    "C0_legacy": ConditionSpec(
        condition_id="C0_legacy",
        description="Legacy-style single functional template per operation with a status<500 oracle.",
        use_planner=False,
        use_validator=False,
        use_repair=False,
        oracle_mode="legacy",
        legacy=True,
    ),
    "C0_full_oracle": ConditionSpec(
        condition_id="C0_full_oracle",
        description="Legacy-style single functional template with the full spec oracle.",
        use_planner=False,
        use_validator=False,
        use_repair=False,
        oracle_mode="full",
        legacy=True,
        max_cases_total=15,
        max_cases_per_operation=1,
        audit_group="oracle-control",
    ),
    "C1_schema": ConditionSpec(
        condition_id="C1_schema",
        description="Deterministic schema-aware planner, generator, validator, and spec oracle.",
        use_planner=True,
        use_validator=True,
        use_repair=False,
        oracle_mode="full",
    ),
    "C1_equal_budget": ConditionSpec(
        condition_id="C1_equal_budget",
        description="Deterministic schema pipeline capped at the legacy case budget with the full oracle.",
        use_planner=True,
        use_validator=True,
        use_repair=False,
        oracle_mode="full",
        max_cases_total=15,
        max_cases_per_operation=1,
        audit_group="equal-budget",
    ),
    "C1_full_budget": ConditionSpec(
        condition_id="C1_full_budget",
        description="Deterministic schema pipeline with the explicit full case budget.",
        use_planner=True,
        use_validator=True,
        use_repair=False,
        oracle_mode="full",
        max_cases_total=80,
        max_cases_per_operation=8,
        audit_group="full-budget",
    ),
    "C1R_randomized": ConditionSpec(
        condition_id="C1R_randomized",
        description="Deterministic schema-aware pipeline with seeded randomized values.",
        use_planner=True,
        use_validator=True,
        use_repair=False,
        oracle_mode="full",
        randomized=True,
    ),
    "C2_single_llm": ConditionSpec(
        condition_id="C2_single_llm",
        description="One LLM generation call with the default plan; deterministic validation and oracle.",
        use_llm=True,
        use_planner=False,
        use_validator=True,
        use_repair=False,
        oracle_mode="full",
    ),
    "C3_multi_llm": ConditionSpec(
        condition_id="C3_multi_llm",
        description="Mixed LLM/deterministic multi-agent pipeline with planning, validation, and repair.",
        use_llm=True,
        use_planner=True,
        use_validator=True,
        use_repair=True,
        oracle_mode="full",
    ),
    "C2_equal_budget": ConditionSpec(
        condition_id="C2_equal_budget",
        description="Single-agent LLM generation capped at the legacy case budget with full oracle.",
        use_llm=True,
        use_planner=False,
        use_validator=True,
        use_repair=False,
        oracle_mode="full",
        max_cases_total=15,
        max_cases_per_operation=1,
        audit_group="equal-budget",
    ),
    "C3_equal_budget": ConditionSpec(
        condition_id="C3_equal_budget",
        description="Multi-agent LLM pipeline capped at the legacy case budget with full oracle.",
        use_llm=True,
        use_planner=True,
        use_validator=True,
        use_repair=True,
        oracle_mode="full",
        max_cases_total=15,
        max_cases_per_operation=1,
        audit_group="equal-budget",
    ),
    "C4_no_planner": ConditionSpec(
        condition_id="C4_no_planner",
        description="Multi-agent LLM ablation without a Planner agent.",
        use_llm=True,
        use_planner=False,
        use_validator=True,
        use_repair=True,
        oracle_mode="full",
    ),
    "C5_no_validator": ConditionSpec(
        condition_id="C5_no_validator",
        description="Multi-agent LLM ablation without the Validator gate; invalid cases are not dropped by validation or repair.",
        use_llm=True,
        use_planner=True,
        use_validator=False,
        use_repair=True,
        oracle_mode="full",
    ),
    "C6_no_execution_feedback": ConditionSpec(
        condition_id="C6_no_execution_feedback",
        description="Execution-feedback ablation: repair is enabled but execution‑feedback‑driven replanning is disabled.",
        use_llm=True,
        use_planner=True,
        use_validator=True,
        use_repair=True,
        use_execution_feedback=False,
        oracle_mode="full",
    ),
    "C7_no_repair": ConditionSpec(
        condition_id="C7_no_repair",
        description="Repair ablation: execution‑feedback‑driven replanning is kept but repair is disabled.",
        use_llm=True,
        use_planner=True,
        use_validator=True,
        use_repair=False,
        use_execution_feedback=True,
        execution_feedback_enabled=True,
        oracle_mode="full",
    ),
    "C8_status_oracle": ConditionSpec(
        condition_id="C8_status_oracle",
        description="Multi-agent LLM ablation with a status-only oracle (no schema checks).",
        use_llm=True,
        use_planner=True,
        use_validator=True,
        use_repair=True,
        oracle_mode="status",
    ),
    "D7_execution_feedback": ConditionSpec(
        condition_id="D7_execution_feedback",
        description="Day 7 ablation with execution-feedback replanning enabled; otherwise identical to C3.",
        use_llm=True,
        use_planner=True,
        use_validator=True,
        use_repair=True,
        use_execution_feedback=True,
        execution_feedback_enabled=True,
        oracle_mode="full",
        audit_group="day7-ablation",
    ),
    "D7_no_repair": ConditionSpec(
        condition_id="D7_no_repair",
        description="Day 7 single-variable repair ablation; execution feedback remains disabled as in C3.",
        use_llm=True,
        use_planner=True,
        use_validator=True,
        use_repair=False,
        use_execution_feedback=True,
        execution_feedback_enabled=False,
        oracle_mode="full",
        audit_group="day7-ablation",
    ),
    "C9_oracle_status_only": ConditionSpec(
        condition_id="C9_oracle_status_only",
        description="Full-budget deterministic pipeline judged with status-only oracle.",
        use_planner=True,
        use_validator=True,
        use_repair=False,
        oracle_mode="full",
        oracle_variant="status_only",
        max_cases_total=80,
        max_cases_per_operation=8,
        audit_group="oracle-defect",
    ),
    "C10_oracle_too_strong": ConditionSpec(
        condition_id="C10_oracle_too_strong",
        description="Full-budget deterministic pipeline judged with too-strong oracle.",
        use_planner=True,
        use_validator=True,
        use_repair=False,
        oracle_mode="full",
        oracle_variant="too_strong",
        max_cases_total=80,
        max_cases_per_operation=8,
        audit_group="oracle-defect",
    ),
    "C11_oracle_auth_blind": ConditionSpec(
        condition_id="C11_oracle_auth_blind",
        description="Full-budget deterministic pipeline judged with auth-blind oracle.",
        use_planner=True,
        use_validator=True,
        use_repair=False,
        oracle_mode="full",
        oracle_variant="auth_blind",
        max_cases_total=80,
        max_cases_per_operation=8,
        audit_group="oracle-defect",
    ),
    "C12_oracle_state_blind": ConditionSpec(
        condition_id="C12_oracle_state_blind",
        description="Full-budget deterministic pipeline judged with state-blind oracle.",
        use_planner=True,
        use_validator=True,
        use_repair=False,
        oracle_mode="full",
        oracle_variant="state_blind",
        max_cases_total=80,
        max_cases_per_operation=8,
        audit_group="oracle-defect",
    ),
    "C13_oracle_false_positive_bias": ConditionSpec(
        condition_id="C13_oracle_false_positive_bias",
        description="Full-budget deterministic pipeline judged with false-positive-biased oracle.",
        use_planner=True,
        use_validator=True,
        use_repair=False,
        oracle_mode="full",
        oracle_variant="false_positive_bias",
        max_cases_total=80,
        max_cases_per_operation=8,
        audit_group="oracle-defect",
    ),
}

DEFAULT_CONDITIONS = list(CONDITIONS)


def condition_by_id(condition_id: str) -> ConditionSpec:
    try:
        return CONDITIONS[condition_id]
    except KeyError as exc:
        known = ", ".join(CONDITIONS)
        raise KeyError(f"unknown condition {condition_id!r}; expected one of: {known}") from exc
