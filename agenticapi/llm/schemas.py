"""Draft-07 JSON schemas for the four structured LLM tasks.

The schemas leave optional detail permissive (agents may not have every field
available) while still enforcing the core identifiers, technique vocabulary,
and container types that downstream code depends on. Generation and repair
schemas additionally bound string lengths and nesting so a greedy local model
cannot fill the output until its token cap and produce truncated JSON.
"""

from __future__ import annotations

from typing import Any

from agenticapi.models import Technique

TECHNIQUES = [technique.value for technique in Technique]

_FLAT_VALUE: dict[str, Any] = {"type": ["string", "number", "boolean", "null"]}
_FLAT_OBJECT: dict[str, Any] = {
    "type": "object",
    "additionalProperties": {"type": ["string", "number", "boolean", "null"], "maxLength": 48},
}
_BOUNDED_BODY: dict[str, Any] = {
    "type": ["object", "null"],
    "properties": {
        "name": {"type": "string", "maxLength": 48},
        "email": {"type": "string", "maxLength": 48},
        "role": {"type": "string", "maxLength": 32},
        "price": {"type": "number"},
        "description": {"type": "string", "maxLength": 72},
        "user_id": {"type": "string", "maxLength": 48},
        "product_id": {"type": "string", "maxLength": 48},
        "quantity": {"type": "integer"},
        "status": {"type": "string", "maxLength": 32},
    },
    "additionalProperties": False,
}
_ID_TEXT: dict[str, Any] = {"type": "string", "minLength": 1, "maxLength": 48}
_SHORT_TEXT: dict[str, Any] = {"type": "string", "maxLength": 72}
_ORACLE_RULES: dict[str, Any] = {
    "type": "array",
    "items": {"type": "string", "maxLength": 72},
    "maxItems": 2,
}

REQUEST_STEP_SCHEMA: dict[str, Any] = {
    "type": "object",
    "properties": {
        "method": {"type": "string", "minLength": 1, "maxLength": 16},
        "path": {"type": "string", "minLength": 1, "maxLength": 64},
        "path_params": _FLAT_OBJECT,
        "query": _FLAT_OBJECT,
        "headers": _FLAT_OBJECT,
        "body": _BOUNDED_BODY,
        "media_type": {"type": "string", "maxLength": 32},
        "form": _FLAT_OBJECT,
        "files": _FLAT_OBJECT,
        "auth": {"type": ["string", "null"], "maxLength": 32},
        "capture": {
            "type": "object",
            "additionalProperties": {"type": "string", "maxLength": 48},
        },
        "expected_status": {"type": ["integer", "null"]},
        "label": {"type": "string", "maxLength": 48},
    },
    "required": ["method", "path"],
    "additionalProperties": False,
}

ASSERTION_KINDS = ["status", "schema", "json_path", "header", "same_as_step"]

ASSERTION_SCHEMA: dict[str, Any] = {
    "type": "object",
    "properties": {
        "kind": {"type": "string", "enum": ASSERTION_KINDS},
        "target": {"type": "string", "maxLength": 48},
        "expected": {"type": ["string", "number", "boolean", "integer", "null"]},
        "description": _SHORT_TEXT,
    },
    "required": ["kind"],
    "additionalProperties": False,
}

TEST_CASE_SCHEMA: dict[str, Any] = {
    "type": "object",
    "properties": {
        "case_id": _ID_TEXT,
        "operation_id": _ID_TEXT,
        "technique": {"type": "string", "enum": TECHNIQUES},
        "description": _SHORT_TEXT,
        "steps": {
            "type": "array",
            "items": REQUEST_STEP_SCHEMA,
            "minItems": 1,
            "maxItems": 2,
        },
        "assertions": {
            "type": "array",
            "items": ASSERTION_SCHEMA,
            "maxItems": 3,
        },
        "expected_status": {"type": ["integer", "null"]},
        "oracle_rules": _ORACLE_RULES,
        "metadata": _FLAT_OBJECT,
    },
    "required": ["case_id", "operation_id", "technique"],
    "additionalProperties": False,
}

SPEC_ANALYSIS_SCHEMA: dict[str, Any] = {
    "$schema": "http://json-schema.org/draft-07/schema#",
    "type": "object",
    "properties": {
        "summary": {"type": "string"},
        "operations": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "operation_id": {"type": "string", "minLength": 1},
                    "purpose": {"type": "string"},
                    "risk_notes": {"type": "array", "items": {"type": "string"}},
                    "test_angles": {"type": "array", "items": {"type": "string"}},
                    "auth_required": {"type": "boolean"},
                },
                "required": ["operation_id"],
                "additionalProperties": True,
            },
        },
        "risk_areas": {"type": "array", "items": {"type": "string"}},
        "auth_notes": {"type": "array", "items": {"type": "string"}},
        "notes": {"type": "array", "items": {"type": "string"}},
    },
    "required": ["summary"],
    "additionalProperties": True,
}

PLANNING_SCHEMA: dict[str, Any] = {
    "$schema": "http://json-schema.org/draft-07/schema#",
    "type": "object",
    "properties": {
        "items": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "operation_id": {"type": "string", "minLength": 1},
                    "techniques": {
                        "type": "array",
                        "items": {"type": "string", "enum": TECHNIQUES},
                        "minItems": 1,
                    },
                    "priority": {"type": "integer", "minimum": 0},
                    "max_cases": {"type": "integer", "minimum": 1},
                    "rationale": {"type": "string"},
                },
                "required": ["operation_id", "techniques"],
                "additionalProperties": True,
            },
        }
    },
    "required": ["items"],
    "additionalProperties": True,
}


GENERATION_STEP_SCHEMA: dict[str, Any] = {
    "type": "object",
    "properties": {
        "method": {"type": "string", "enum": ["GET", "POST", "PUT", "PATCH", "DELETE", "HEAD"]},
        "path": {"type": "string", "minLength": 1, "maxLength": 64},
        "path_params": _FLAT_OBJECT,
        "headers": _FLAT_OBJECT,
        "body": _BOUNDED_BODY,
        "auth": {"type": ["string", "null"], "maxLength": 32},
        "expected_status": {"type": ["integer", "null"]},
    },
    "required": ["method", "path"],
    "additionalProperties": False,
}

GENERATION_TEST_CASE_SCHEMA: dict[str, Any] = {
    "type": "object",
    "properties": {
        "case_id": _ID_TEXT,
        "operation_id": _ID_TEXT,
        "technique": {"type": "string", "enum": TECHNIQUES},
        "description": _SHORT_TEXT,
        "steps": {
            "type": "array",
            "items": GENERATION_STEP_SCHEMA,
            "minItems": 1,
            "maxItems": 2,
        },
        "assertions": {
            "type": "array",
            "items": ASSERTION_SCHEMA,
            "maxItems": 3,
        },
        "expected_status": {"type": ["integer", "null"]},
        "oracle_rules": _ORACLE_RULES,
    },
    "required": ["case_id", "operation_id", "technique", "steps", "expected_status"],
    "additionalProperties": False,
}

GENERATION_SCHEMA: dict[str, Any] = {
    "$schema": "http://json-schema.org/draft-07/schema#",
    "type": "object",
    "properties": {
        "cases": {
            "type": "array",
            "items": GENERATION_TEST_CASE_SCHEMA,
            "maxItems": 12,
        },
    },
    "required": ["cases"],
    "additionalProperties": False,
}

REPAIR_TEST_CASE_SCHEMA: dict[str, Any] = {
    **TEST_CASE_SCHEMA,
    "properties": {
        **TEST_CASE_SCHEMA["properties"],
        "steps": {
            "type": "array",
            "items": REQUEST_STEP_SCHEMA,
            "minItems": 1,
            "maxItems": 2,
        },
        "assertions": {
            "type": "array",
            "items": ASSERTION_SCHEMA,
            "minItems": 1,
            "maxItems": 3,
        },
        "expected_status": {"type": "integer", "minimum": 100, "maximum": 599},
    },
    "required": [
        "case_id",
        "operation_id",
        "technique",
        "steps",
        "assertions",
        "expected_status",
    ],
}

REPAIR_SCHEMA: dict[str, Any] = {
    "$schema": "http://json-schema.org/draft-07/schema#",
    "type": "object",
    "properties": {
        "cases": {"type": "array", "items": REPAIR_TEST_CASE_SCHEMA, "maxItems": 12},
        "notes": {"type": "array", "items": {"type": "string", "maxLength": 72}, "maxItems": 4},
    },
    "required": ["cases"],
    "additionalProperties": False,
}

SCHEMAS: dict[str, dict[str, Any]] = {
    "spec_analysis": SPEC_ANALYSIS_SCHEMA,
    "planning": PLANNING_SCHEMA,
    "generation": GENERATION_SCHEMA,
    "repair": REPAIR_SCHEMA,
}


def schema_for(task: str) -> dict[str, Any] | None:
    """Return the schema for ``task`` or ``None`` when no schema is registered."""
    return SCHEMAS.get(task)
