import json
import re

SAFE_FIELDS = {
    "order_id","membership_tier","items","placed_at","status",
    "status_updated_at","shipped_at","delivered_at","carrier",
    "tracking_number","estimated_delivery","customer_safe_message"
}

def normalize_order_id(value):
    return re.sub(r"[^A-Z0-9-]", "", value.strip().upper())

class OrderTool:
    def __init__(self, path):
        self.orders = json.loads(path.read_text(encoding="utf-8"))["orders"]

    def lookup(self, order_id):
        oid = normalize_order_id(order_id)
        for order in self.orders:
            if order["order_id"] == oid:
                result = {k: order[k] for k in SAFE_FIELDS if k in order}
                if "items" in result:
                    result["items"] = [
                        {k: item[k] for k in ("name","quantity","final_sale") if k in item}
                        for item in result["items"]
                    ]
                return {"found": True, **result}
        return {"found": False, "order_id": oid}

def customer_text(result):
    if not result["found"]:
        return f"Order {result['order_id']} was not found. Please check the order ID or contact support."

    status = result["status"]
    if status in {"cancelled","returned"}:
        return result.get("customer_safe_message") or f"The order is {status}."

    parts = [f"Order {result['order_id']} is {status}."]
    if result.get("carrier"):
        parts.append(f"Carrier: {result['carrier']}.")
    if result.get("tracking_number"):
        parts.append(f"Tracking number: {result['tracking_number']}.")
    if result.get("estimated_delivery"):
        parts.append(f"Estimated delivery: {result['estimated_delivery']}.")
    elif status in {"shipped","delayed","exception"}:
        parts.append("A delivery estimate is currently unavailable.")
    if result.get("customer_safe_message"):
        parts.append(result["customer_safe_message"])
    return " ".join(parts)
