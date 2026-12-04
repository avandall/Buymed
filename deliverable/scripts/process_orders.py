import csv
import json
from collections import defaultdict
from pathlib import Path

USD_TO_VND = 24_200
SUPPORTED_CURRENCIES = {"VND": 1, "USD": USD_TO_VND}


def process_orders(input_path: Path, out_dir: Path) -> dict:
    seen_order_ids = set()
    clean_rows = []
    excluded_rows = []
    revenue_by_customer = defaultdict(int)

    total_data_rows = 0
    raw_amount_sum = 0

    with input_path.open("r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        for row_num, row in enumerate(reader, start=2):
            total_data_rows += 1
            order_id = row["order_id"].strip()
            customer_id = row["customer_id"].strip()
            status = row["status"].strip()
            amount_str = row["amount"].strip()
            currency = row["currency"].strip()

            if amount_str != "":
                try:
                    raw_amount_sum += int(amount_str)
                except ValueError:
                    pass

            # Priority: DUPLICATE -> STATUS -> MISSING_AMOUNT -> NEGATIVE_AMOUNT -> CURRENCY
            if order_id in seen_order_ids:
                excluded_rows.append({"row": row_num, "order_id": order_id, "reason": "DUPLICATE"})
                continue

            seen_order_ids.add(order_id)

            if status != "COMPLETED":
                excluded_rows.append({"row": row_num, "order_id": order_id, "reason": "STATUS"})
                continue

            if amount_str == "":
                excluded_rows.append({"row": row_num, "order_id": order_id, "reason": "MISSING_AMOUNT"})
                continue

            try:
                amount = int(amount_str)
            except ValueError:
                excluded_rows.append({"row": row_num, "order_id": order_id, "reason": "MISSING_AMOUNT"})
                continue

            if amount < 0:
                excluded_rows.append({"row": row_num, "order_id": order_id, "reason": "NEGATIVE_AMOUNT"})
                continue

            if currency not in SUPPORTED_CURRENCIES:
                excluded_rows.append({"row": row_num, "order_id": order_id, "reason": "CURRENCY"})
                continue

            revenue_vnd = amount * SUPPORTED_CURRENCIES[currency]
            clean_rows.append(
                {
                    "order_id": order_id,
                    "customer_id": customer_id,
                    "revenue_vnd": revenue_vnd,
                }
            )
            revenue_by_customer[customer_id] += revenue_vnd

    # Write clean.csv
    with (out_dir / "clean.csv").open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["order_id", "customer_id", "revenue_vnd"])
        writer.writeheader()
        writer.writerows(clean_rows)

    # Write excluded.csv
    with (out_dir / "excluded.csv").open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["row", "order_id", "reason"])
        writer.writeheader()
        writer.writerows(excluded_rows)

    total_revenue = sum(r["revenue_vnd"] for r in clean_rows)
    sorted_customer_rev = dict(sorted(revenue_by_customer.items()))

    summary = {
        "valid_orders": len(clean_rows),
        "revenue_vnd": total_revenue,
        "revenue_by_customer": sorted_customer_rev,
    }

    with (out_dir / "summary.json").open("w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2, ensure_ascii=False)
        f.write("\n")

    return {
        "total_data_rows": total_data_rows,
        "raw_amount_sum": raw_amount_sum,
        "valid_orders": len(clean_rows),
        "excluded_orders": len(excluded_rows),
        "summary": summary,
        "excluded_rows": excluded_rows,
    }


if __name__ == "__main__":
    deliverable_dir = Path(__file__).resolve().parents[1]
    root_dir = deliverable_dir.parent
    out_dir = deliverable_dir / "ship" / "B01"
    out_dir.mkdir(parents=True, exist_ok=True)
    stats = process_orders(root_dir / "orders.csv", out_dir)
    print(json.dumps(stats, indent=2, ensure_ascii=False))
