"""The order API: orders as JSON-ready dictionaries.

Each time appears twice: as stored, in UTC (``placed_at``), and on the
location's clock with its offset (``placed_at_local``). A time not yet
reached, such as an unready order's ``ready_at``, is ``None`` in both forms.
"""

import sqlite3

from parcel_desk import ParcelDeskError
from parcel_desk.zones import local_time

Order = dict[str, str | None]

SELECT_ORDERS = """
    SELECT o.order_id, o.location_id, l.time_zone, o.status, o.placed_at, o.ready_at
    FROM orders AS o JOIN locations AS l USING (location_id)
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


def to_order(row: tuple[str, str, str, str, str, str | None]) -> Order:
    order_id, location_id, zone, status, placed_at, ready_at = row
    return {
        "order_id": order_id,
        "location_id": location_id,
        "time_zone": zone,
        "status": status,
        "placed_at": placed_at,
        "placed_at_local": local_time(placed_at, zone).isoformat(),
        "ready_at": ready_at,
        "ready_at_local": (
            None if ready_at is None else local_time(ready_at, zone).isoformat()
        ),
    }
