"""Returns: an order, or part of one, brought back inside the return window.

The window closes at midnight on the location's clock at the end of the
14th day after the day the order was collected. An order comes back at most
once; ``part`` says what came back, and ``None`` means the whole order.
"""

import sqlite3
from datetime import UTC, datetime, time, timedelta

from parcel_desk import ParcelDeskError
from parcel_desk.orders import get_order
from parcel_desk.zones import load_zone, local_time, utc_text

RETURN_WINDOW_DAYS = 14

Return = dict[str, str | None]


def return_window_closes(collected_at: str, zone: str) -> datetime:
    """The first moment a return is refused, on the location's clock."""
    collected = local_time(collected_at, zone)
    closing_day = collected.date() + timedelta(days=RETURN_WINDOW_DAYS + 1)
    return datetime.combine(closing_day, time(), tzinfo=load_zone(zone))


def record_return(
    connection: sqlite3.Connection,
    order_id: str,
    reason: str,
    part: str | None = None,
    at: datetime | None = None,
) -> Return:
    """Record a return at ``at`` or now, and return it as a JSON-ready dict.

    An unknown order, one never collected or already returned, a blank reason
    or part, or a time outside the window is refused, and records nothing.
    """
    order = get_order(connection, order_id)
    zone = str(order["time_zone"])
    collected_at = order["collected_at"]
    returned_at = utc_text(datetime.now(UTC) if at is None else at)

    if not reason.strip():
        raise ParcelDeskError("a return needs a reason")
    if part is not None and not part.strip():
        raise ParcelDeskError("a returned part needs a description, or None")
    if collected_at is None:
        raise ParcelDeskError(f"order {order_id!r} was never collected")
    previous = connection.execute(
        "SELECT returned_at FROM returns WHERE order_id = ?", (order_id,)
    ).fetchone()
    if previous is not None:
        raise ParcelDeskError(
            f"order {order_id!r} was already returned at {previous[0]}"
        )
    if returned_at < collected_at:
        raise ParcelDeskError(
            f"order {order_id!r} cannot be returned at {returned_at},"
            f" before it was collected at {collected_at}"
        )
    closes = return_window_closes(collected_at, zone)
    if datetime.fromisoformat(returned_at) >= closes:
        raise ParcelDeskError(
            f"order {order_id!r}: the return window closed at {closes.isoformat()}"
        )

    connection.execute(
        "INSERT INTO returns (order_id, returned_at, reason, part) VALUES (?, ?, ?, ?)",
        (order_id, returned_at, reason, part),
    )
    return {
        "order_id": order_id,
        "returned_at": returned_at,
        "returned_at_local": local_time(returned_at, zone).isoformat(),
        "reason": reason,
        "part": part,
    }
