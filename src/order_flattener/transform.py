"""Part B and C: order-specific transformation and validation."""

from decimal import Decimal, ROUND_HALF_UP, InvalidOperation

from order_flattener.flatten import JsonValue


class OrderError(Exception):
    """Raised when an order payload is missing data or has invalid data."""


# One flat output row per line item.
Row = dict[str, str | int | Decimal]

def _get(data: dict[str, JsonValue], key: str, where: str) -> JsonValue:
    """Return data[key], or raise OrderError naming the missing key."""
    if key not in data:
        raise OrderError(f"missing key '{key}' in {where}")
    return data[key]


def _get_dict(data: dict[str, JsonValue], key: str, where: str) -> dict[str, JsonValue]:
    value = _get(data, key, where)
    if not isinstance(value, dict):
        raise OrderError(f"'{key}' in {where} must be an object")
    return value


def _get_str(data: dict[str, JsonValue], key: str, where: str) -> str:
    value = _get(data, key, where)
    if not isinstance(value, str):
        raise OrderError(f"'{key}' in {where} must be a string")
    return value


def _get_list(data: dict[str, JsonValue], key: str, where: str) -> list[JsonValue]:
    value = _get(data, key, where)
    if not isinstance(value, list):
        raise OrderError(f"'{key}' in {where} must be a list")
    return value

def _parse_qty(value: JsonValue, where: str) -> int:
    """Return value as a positive int, or raise OrderError."""
    if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
        raise OrderError(f"{where}: qty must be a positive integer")
    return value

def _parse_price(value: JsonValue, where: str) -> Decimal:
    """Return value as a positive, finite Decimal, or raise OrderError."""
    if not isinstance(value, str):
        raise OrderError(f"{where}: price must be a string such as '12.50'")
    try:
        price = Decimal(value)
    except InvalidOperation as exc:
        raise OrderError(f"{where}: price is not a number") from exc
    if not price.is_finite() or price <= 0:
        raise OrderError(f"{where}: price must be greater than zero")
    return price
def order_to_rows(order: dict[str, JsonValue]) -> list[Row]:
    """Turn one nested order into one flat row per line item.

    Output columns, in this order:
        order_id, placed_at, customer_id, customer_name, city,
        sku, item_name, qty, unit_price, discount_percent, line_total

    Types: qty and discount_percent are int; unit_price and line_total are Decimal.
    discount_percent is 0 when the item has no "discount" object.
    line_total = qty * unit_price * (100 - discount_percent) / 100, rounded to 2 decimals.

    Raise OrderError (with a clear message) when:
      - a required key is missing (orderId, placedAt, customer, items, and
        the fields you read from each of them)
      - items is not a non-empty list
      - qty is not a positive integer
      - price cannot be parsed as a positive Decimal
    """

    orderId = _get_str(order, "orderId", "order")
    placedAt = _get_str(order, "placedAt", "order")
    customer = _get_dict(order,"customer","order")
    customer_id = _get_str(customer, "id", "customer")
    customer_name = _get_str(customer, "name", "customer")
    address = _get_dict(customer, "address", "customer")
    city = _get_str(address, "city", "customer.address")
    items = _get_list(order, "items", "order")
    if not items:
        raise OrderError(f"'items' must not be empty")
    
    rows: list[Row] = []

    for n, item in enumerate(items):
      where = f"items[{n}]"
      if not isinstance(item, dict):
          raise OrderError(f"{where} must be an object")
        
      sku = _get_str(item, "sku", where)
      name = _get_str(item, "name", where)
      qty =  _parse_qty(_get(item, "qty", where), where)
      price = _parse_price(_get(item, "price", where), where)
      discount_percent = 0

      if "discount" in item:
            discount = _get_dict(item, "discount", where)
            percent = _get(discount, "percent", f"{where}.discount")
            if isinstance(percent, bool) or not isinstance(percent, int):
                raise OrderError(f"{where}.discount: percent must be an integer")
            discount_percent = percent
            
      line_total = qty * price * (100 - discount_percent) / 100
      line_total = line_total.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
      rows.append({
          "order_id": orderId,
          "placed_at": placedAt,
          "customer_id": customer_id,
          "customer_name" : customer_name,
          "city": city,
          "sku": sku,
          "item_name": name,
          "qty": qty,
          "unit_price": price,
          "discount_percent": discount_percent,
          "line_total": line_total
      })
    return rows
  

