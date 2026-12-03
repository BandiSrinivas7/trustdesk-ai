import re

from sqlalchemy.orm import Session

from app.models.entities import Order

_ORDER_RE = re.compile(r"\bORD[-\s]?(\d{4,})\b")


def extract_order_id(text: str) -> str | None:
    """Return the canonical id (ORD-1234) for 'ORD-1234', 'ord 1234' or 'ORD1234'."""
    m = _ORDER_RE.search(text.upper())
    return f"ORD-{m.group(1)}" if m else None


def get_order_status(db: Session, order_id: str):
    order = db.get(Order, order_id)
    if not order:
        return None
    return {
        "order_id": order.id,
        "product": order.product,
        "status": order.status,
        "expected_delivery": order.expected_delivery,
        "last_updated": order.last_updated,
        "total": order.total,
    }
