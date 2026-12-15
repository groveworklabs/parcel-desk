"""The order API: orders as JSON-ready dictionaries, and their collection.

Each time appears twice: as stored, in UTC (``placed_at``), and on the
location's clock with its offset (``placed_at_local``). A time not yet
reached, such as an unready order's ``ready_at``, is ``None`` in both forms.
"""

import sqlite3
from datetime import UTC, datetime

from parcel_desk import ParcelDeskError
from parcel_desk.zones import local_time, utc_text

Order = dict[str, str | None]

SELECT_ORDERS = """
    SELECT o.order_id, o.location_id, l.name, l.time_zone, o.status,
        o.placed_at, o.ready_at, c.collected_at
    FROM orders AS o
    JOIN locations AS l USING (location_id)
    LEFT JOIN collections AS c USING (order_id)
"""


def get_order(connection: sqlite3.Connection, order_id: str) -> Order:
    row = connection.execute(
        f"{SELECT_ORDERS} WHERE o.order_id = ?", (order_id,)
    ).fetchone()
    if row is None:
        raise ParcelDeskError(f"no order {order_id!r}")
    return to_order(row)


def list_orders(connection: sqlite3.Connection, location_id: str) -> list[Order]:
    """A location's orders, oldest placed first, then by order ID."""
    known = connection.execute(
        "SELECT 1 FROM locations WHERE location_id = ?", (location_id,)
    ).fetchone()
    if known is None:
        raise ParcelDeskError(f"no location {location_id!r}")
    rows = connection.execute(
        f"{SELECT_ORDERS} WHERE o.location_id = ? ORDER BY o.placed_at, o.order_id",
        (location_id,),
    )
    return [to_order(row) for row in rows]


def collect_order(
    connection: sqlite3.Connection, order_id: str, at: datetime | None = None
) -> Order:
    """Record that a ready order was collected, at ``at`` or now, and return it.

    An unknown order, one not ready, one already collected, or a time before
    the order was ready is refused, and a refusal records nothing.
    """
    order = get_order(connection, order_id)
    collected_at = utc_text(datetime.now(UTC) if at is None else at)
    ready_at = order["ready_at"]
    if order["collected_at"] is not None:
        raise ParcelDeskError(
            f"order {order_id!r} was already collected at {order['collected_at']}"
        )
    if ready_at is None:
        raise ParcelDeskError(f"order {order_id!r} is not ready to collect")
    if collected_at < ready_at:
        raise ParcelDeskError(
            f"order {order_id!r} cannot be collected at {collected_at},"
            f" before it was ready at {ready_at}"
        )
    connection.execute(
        "INSERT INTO collections (order_id, collected_at) VALUES (?, ?)",
        (order_id, collected_at),
    )
    return get_order(connection, order_id)


def to_order(row: tuple[str, str, str, str, str, str, str | None, str | None]) -> Order:
    order_id, location_id, name, zone, status, placed, ready, collected = row

    def on_clock(utc: str | None) -> str | None:
        return None if utc is None else local_time(utc, zone).isoformat()

    return {
        "order_id": order_id,
        "location_id": location_id,
        "location_name": name,
        "time_zone": zone,
        "status": status,
        "placed_at": placed,
        "placed_at_local": on_clock(placed),
        "ready_at": ready,
        "ready_at_local": on_clock(ready),
        "collected_at": collected,
        "collected_at_local": on_clock(collected),
    }
