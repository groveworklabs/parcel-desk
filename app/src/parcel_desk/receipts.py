"""Collection receipts: plain text rendered from an order, never stored.

A receipt is the same on every machine. Its times come from the order API,
which reads zone rules only from the pinned tzdata, nothing in it depends on
the locale, and its lines end in LF.
"""

import sqlite3

from parcel_desk import ParcelDeskError
from parcel_desk.orders import get_order


def render_receipt(connection: sqlite3.Connection, order_id: str) -> str:
    order = get_order(connection, order_id)
    if order["collected_at"] is None:
        raise ParcelDeskError(f"order {order_id!r} has not been collected")
    lines = [
        "Parcel Desk collection receipt",
        f"Order: {order['order_id']}",
        f"Location: {order['location_name']} ({order['time_zone']})",
        f"Placed: {order['placed_at_local']}",
        f"Ready: {order['ready_at_local']}",
        f"Collected: {order['collected_at_local']}",
    ]
    return "\n".join(lines) + "\n"
