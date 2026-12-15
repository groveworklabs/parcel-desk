"""The invented shop each nickname check starts from, and the plan's functions.

It uses only the base application's public interface: the seed loader. A
function the plan adds is looked up when a check runs, so the base
application fails a check with an assertion rather than an import error.
"""

from collections.abc import Callable
from typing import Any

from parcel_desk import orders

SEED: dict[str, Any] = {
    "locations": [
        {"location_id": "loc-lane", "name": "Linden Lane", "time_zone": "Europe/London"}
    ],
    "orders": [
        {
            "order_id": "ord-1",
            "location_id": "loc-lane",
            "status": "ready",
            "placed_at": "2026-03-27T16:45:00Z",
            "ready_at": "2026-03-28T08:00:00Z",
            "collected_at": "2026-03-29T09:15:00Z",
        },
        {
            "order_id": "ord-2",
            "location_id": "loc-lane",
            "status": "ready",
            "placed_at": "2026-03-27T17:00:00Z",
            "ready_at": "2026-03-28T08:30:00Z",
            "collected_at": "2026-03-29T10:00:00Z",
        },
    ],
}
NICKNAMED, PLAIN = "ord-1", "ord-2"


def plan_function(name: str) -> Callable[..., Any]:
    """A function the plan adds to parcel_desk.orders."""
    function: Callable[..., Any] | None = getattr(orders, name, None)
    assert callable(function), f"parcel_desk.orders has no {name}()"
    return function
