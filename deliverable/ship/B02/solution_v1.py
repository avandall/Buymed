import json
import sys
from pathlib import Path
from typing import Any

MAX_AMOUNT = 1_000_000_000
AUTO_THRESHOLD = 440_000
AUTO_RATE_NUM = 10
AUTO_CAP = 75_000
FREE_SHIPPING_THRESHOLD = 960_000
VOUCHER_THRESHOLD = 680_000
VOUCHER_CAP = 71_000
COMBINED_RATE_NUM = 17


def is_valid_amount(value: Any) -> bool:
    """Return True iff value is an int (not bool) in [0, 1_000_000_000]."""
    return type(value) is int and 0 <= value <= MAX_AMOUNT


def calculate_order(item: Any) -> dict[str, Any]:
    """Validate and calculate payment breakdown for a single order."""
    if not isinstance(item, dict):
        return {"id": None, "error": "INVALID_INPUT"}

    order_id = item.get("id")
    if type(order_id) is not str or order_id == "":
        return {"id": order_id, "error": "INVALID_INPUT"}

    subtotal = item.get("subtotal")
    shipping = item.get("shipping")
    voucher = item.get("voucher")

    if not is_valid_amount(subtotal) or not is_valid_amount(shipping) or type(voucher) is not bool:
        return {"id": order_id, "error": "INVALID_INPUT"}

    automatic_discount = 0
    if subtotal > AUTO_THRESHOLD:
        automatic_discount = min((subtotal * AUTO_RATE_NUM) // 100, AUTO_CAP)

    final_shipping = 0 if subtotal >= FREE_SHIPPING_THRESHOLD else shipping

    voucher_discount = 0
    if voucher and subtotal >= VOUCHER_THRESHOLD:
        combined_cap = (subtotal * COMBINED_RATE_NUM) // 100
        remaining_cap = max(0, combined_cap - automatic_discount)
        voucher_discount = min(VOUCHER_CAP, remaining_cap)

    total = subtotal - automatic_discount - voucher_discount + final_shipping

    return {
        "id": order_id,
        "automatic_discount": automatic_discount,
        "voucher_discount": voucher_discount,
        "shipping": final_shipping,
        "total": total,
    }


def process_orders(rows: list[Any]) -> list[dict[str, Any]]:
    """Process a list of order objects without aborting on invalid entries."""
    return [calculate_order(row) for row in rows]


def main() -> None:
    if len(sys.argv) > 1:
        with Path(sys.argv[1]).open("r", encoding="utf-8") as f:
            rows = json.load(f)
    else:
        rows = json.load(sys.stdin)

    results = process_orders(rows)
    print(json.dumps(results, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
