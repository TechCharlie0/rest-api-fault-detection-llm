"""Specification loading, reference resolution, and graph tests."""

from __future__ import annotations

from pathlib import Path

import pytest

from agenticapi.spec.graph import graph_metrics
from agenticapi.spec.loader import load_spec, normalize_spec
from agenticapi.spec.resolver import resolve_pointer
from agenticapi.spec.schema import validate_body

ROOT = Path(__file__).resolve().parents[1]


def test_load_shop_spec(shop_spec):
    assert shop_spec.title == "AgenticAPI Local Shop"
    assert shop_spec.openapi_version == "3.0.3"
    assert len(shop_spec.operations) == 15
    assert "create_order" in shop_spec.operation_map()
    assert shop_spec.operation("create_order").requires_auth
    assert shop_spec.operation("login").request_body is not None
    assert shop_spec.operation("upload_product_image").primary_media_type == "multipart/form-data"


def test_load_swagger2_petstore(petstore_spec):
    assert petstore_spec.openapi_version.startswith("2")
    assert len(petstore_spec.operations) == 20
    assert "addpet" in petstore_spec.operation_map()
    assert petstore_spec.operation("addpet").request_body is not None
    assert "Pet" in petstore_spec.raw_schemas


def test_load_v2_shop_spec():
    spec = load_spec(ROOT / "datasets" / "shop_openapi3_v2.json")
    assert spec.title == "Shop API v2"
    assert spec.openapi_version == "3.0.3"
    assert len(spec.operations) == 7
    assert set(spec.operation_map()) == {
        "health",
        "list_users",
        "create_user",
        "list_products",
        "create_product",
        "list_orders",
        "create_order",
    }


def test_v2_security_matches_mock_enforcement():
    """Day 4.1: bearer security only on operations the mock actually protects."""
    spec = load_spec(ROOT / "datasets" / "shop_openapi3_v2.json")
    protected = {op.operation_id for op in spec.operations if op.requires_auth}
    assert protected == {
        "list_users",
        "create_user",
        "create_product",
        "list_orders",
        "create_order",
    }
    assert not spec.operation("health").requires_auth
    assert not spec.operation("list_products").requires_auth


def test_v2_product_id_accepts_mock_string_ids():
    """Day 4.1: mock product ids are strings ("p1"), so Product.id must be a string."""
    spec = load_spec(ROOT / "datasets" / "shop_openapi3_v2.json")
    assert spec.schemas["Product"]["properties"]["id"]["type"] == "string"
    mock_list_response = [
        {"category": "electronics", "id": "p1", "name": "Laptop", "price": 999.99, "stock": 5},
        {"category": "books", "id": "p2", "name": "Novel", "price": 19.99, "stock": 10},
    ]
    errors = validate_body(
        mock_list_response,
        spec.operation("list_products").response_schema("200"),
        spec.raw_schemas,
    )
    assert errors == []


def test_v2_order_id_fields_accept_mock_string_ids():
    """Day 4.2: mock order ids are strings ("o1", "p2"), so Order.id and Order.product_id must be strings."""
    spec = load_spec(ROOT / "datasets" / "shop_openapi3_v2.json")
    assert spec.schemas["Order"]["properties"]["id"]["type"] == "string"
    assert spec.schemas["Order"]["properties"]["product_id"]["type"] == "string"
    schema = spec.operation("list_orders").response_schema("200")
    mock_orders = [
        {"id": "o1", "product_id": "p1", "quantity": 1},
        {"id": "o2", "product_id": "p2", "quantity": 2},
    ]
    assert validate_body(mock_orders, schema, spec.raw_schemas) == []
    integer_ids = [{"id": 2, "product_id": 2, "quantity": 1}]
    assert validate_body(integer_ids, schema, spec.raw_schemas) != []


def test_graph_metrics(shop_spec, shop_graph):
    metrics = graph_metrics(shop_spec, shop_graph)
    assert metrics["operation_nodes"] == 15
    assert metrics["schema_nodes"] == 12
    assert metrics["declared_workflows"] == 3
    assert metrics["auth_edges"] == 11
    assert metrics["operation_edges"] >= 20
    assert set(shop_graph.workflows[0]) >= {"login", "create_order", "get_order"}


def test_resolver_pointer_and_cycles():
    root = {"components": {"schemas": {"A": {"type": "string"}}}}
    assert resolve_pointer(root, "#/components/schemas/A") == {"type": "string"}
    with pytest.raises(ValueError):
        resolve_pointer(root, "#/components/schemas/Missing")


def test_normalize_minimal_spec():
    spec = normalize_spec(
        {
            "openapi": "3.0.0",
            "info": {"title": "Tiny", "version": "1"},
            "paths": {
                "/ping": {
                    "get": {
                        "operationId": "ping",
                        "responses": {"200": {"description": "ok"}},
                    }
                }
            },
        }
    )
    assert spec.title == "Tiny"
    assert [operation.operation_id for operation in spec.operations] == ["ping"]
    assert spec.operation("ping").success_status == "200"
