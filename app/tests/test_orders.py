import json
from pathlib import Path

import pytest

from parcel_desk import ParcelDeskError
from parcel_desk.db import open_database
from parcel_desk.orders import get_order, list_orders


def test_an_order_has_each_time_in_utc_and_on_the_locations_clock(
    shop: Path,
) -> None:
    with open_database(shop) as connection:
        order = get_order(connection, "ord-1003")

    assert order == {
        "order_id": "ord-1003",
        "location_id": "loc-harbour",
        "time_zone": "Europe/London",
        "status": "ready",
        "placed_at": "2026-03-28T09:00:00Z",
        "placed_at_local": "2026-03-28T09:00:00+00:00",
        "ready_at": "2026-03-29T01:30:00Z",
        "ready_at_local": "2026-03-29T02:30:00+01:00",
    }
    assert json.loads(json.dumps(order)) == order


def test_an_order_not_yet_ready_has_no_ready_time(shop: Path) -> None:
    with open_database(shop) as connection:
        order = get_order(connection, "ord-1001")

    assert order["status"] == "placed"
    assert order["ready_at"] is None
    assert order["ready_at_local"] is None


def test_an_unknown_order_is_refused(shop: Path) -> None:
    with open_database(shop) as connection:
        with pytest.raises(ParcelDeskError, match="no order 'ord-9999'"):
            get_order(connection, "ord-9999")


def test_a_locations_orders_come_oldest_placed_first_then_by_id(shop: Path) -> None:
    with open_database(shop) as connection:
        orders = list_orders(connection, "loc-harbour")

    assert [order["order_id"] for order in orders] == [
        "ord-1002",
        "ord-1001",
        "ord-1003",
    ]
    with open_database(shop) as connection:
        assert orders[2] == get_order(connection, "ord-1003")


def test_listing_an_unknown_location_is_refused(shop: Path) -> None:
    with open_database(shop) as connection:
        with pytest.raises(ParcelDeskError, match="no location 'loc-nowhere'"):
            list_orders(connection, "loc-nowhere")
