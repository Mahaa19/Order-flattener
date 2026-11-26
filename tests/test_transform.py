import copy
import json
from decimal import Decimal
from pathlib import Path

import pytest

from order_flattener.flatten import JsonValue
from order_flattener.transform import OrderError, order_to_rows

SAMPLE = Path(__file__).parent.parent / "data" / "order.json"


def load_sample() -> dict[str, JsonValue]:
    data: dict[str, JsonValue] = json.loads(SAMPLE.read_text(encoding="utf-8"))
    return data


def test_sample_order_becomes_two_rows() -> None:
    assert order_to_rows(load_sample()) == [
        {
            "order_id": "ORD-1001",
            "placed_at": "2026-11-02T09:30:00Z",
            "customer_id": "C-77",
            "customer_name": "Asha Rao",
            "city": "Pune",
            "sku": "A1",
            "item_name": "Keyboard",
            "qty": 2,
            "unit_price": Decimal("1500.00"),
            "discount_percent": 0,
            "line_total": Decimal("3000.00"),
        },
        {
            "order_id": "ORD-1001",
            "placed_at": "2026-11-02T09:30:00Z",
            "customer_id": "C-77",
            "customer_name": "Asha Rao",
            "city": "Pune",
            "sku": "B2",
            "item_name": "Mouse",
            "qty": 1,
            "unit_price": Decimal("700.50"),
            "discount_percent": 10,
            "line_total": Decimal("630.45"),
        },
    ]


def test_column_order() -> None:
    row = order_to_rows(load_sample())[0]
    assert list(row) == [
        "order_id", "placed_at", "customer_id", "customer_name", "city",
        "sku", "item_name", "qty", "unit_price", "discount_percent", "line_total",
    ]


def test_types() -> None:
    row = order_to_rows(load_sample())[1]
    assert isinstance(row["qty"], int)
    assert isinstance(row["discount_percent"], int)
    assert isinstance(row["unit_price"], Decimal)
    assert isinstance(row["line_total"], Decimal)


def test_line_total_rounds_half_up_to_two_places() -> None:
    order = load_sample()
    order["items"] = [{"sku": "X", "name": "Pen", "qty": 3, "price": "0.335"}]
    assert order_to_rows(order)[0]["line_total"] == Decimal("1.01")


def test_input_is_not_modified() -> None:
    order = load_sample()
    before = copy.deepcopy(order)
    order_to_rows(order)
    assert order == before


def test_missing_top_level_key_raises() -> None:
    order = load_sample()
    del order["customer"]
    with pytest.raises(OrderError, match="customer"):
        order_to_rows(order)


def test_missing_nested_key_raises() -> None:
    order = load_sample()
    customer = order["customer"]
    assert isinstance(customer, dict)
    del customer["name"]
    with pytest.raises(OrderError, match="name"):
        order_to_rows(order)


def test_empty_items_raises() -> None:
    order = load_sample()
    order["items"] = []
    with pytest.raises(OrderError, match="items"):
        order_to_rows(order)


@pytest.mark.parametrize("qty", [0, -1, "2", 1.5, True])
def test_bad_qty_raises(qty: JsonValue) -> None:
    order = load_sample()
    order["items"] = [{"sku": "A1", "name": "Keyboard", "qty": qty, "price": "10"}]
    with pytest.raises(OrderError, match="qty"):
        order_to_rows(order)


@pytest.mark.parametrize("price", ["abc", "", "-5", "0", "nan", None])
def test_bad_price_raises(price: JsonValue) -> None:
    order = load_sample()
    order["items"] = [{"sku": "A1", "name": "Keyboard", "qty": 1, "price": price}]
    with pytest.raises(OrderError, match="price"):
        order_to_rows(order)
