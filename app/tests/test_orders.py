import json
import sqlite3
from datetime import UTC, datetime, timedelta, timezone
from pathlib import Path

import pytest

from parcel_desk import ParcelDeskError
from parcel_desk.db import open_database
from parcel_desk.orders import collect_order, get_order, list_orders


def test_an_order_has_each_time_in_utc_and_on_the_locations_clock(
    shop: Path,
) -> None:
    with open_database(shop) as connection:
        order = get_order(connection, "ord-1003")

    assert order == {
        "order_id": "ord-1003",
        "location_id": "loc-harbour",
        "location_name": "Harbour Street",
        "time_zone": "Europe/London",
        "status": "ready",
        "placed_at": "2026-03-28T09:00:00Z",
        "placed_at_local": "2026-03-28T09:00:00+00:00",
        "ready_at": "2026-03-29T01:30:00Z",
        "ready_at_local": "2026-03-29T02:30:00+01:00",
        "collected_at": "2026-03-29T09:15:00Z",
        "collected_at_local": "2026-03-29T10:15:00+01:00",
    }
    assert json.loads(json.dumps(order)) == order


def test_an_order_not_yet_ready_has_no_ready_or_collected_time(shop: Path) -> None:
    with open_database(shop) as connection:
        order = get_order(connection, "ord-1001")

    assert order["status"] == "placed"
    for key in ("ready_at", "ready_at_local", "collected_at", "collected_at_local"):
        assert order[key] is None


def test_collecting_a_ready_order_records_the_time(shop: Path) -> None:
    # 13:00 in Toronto's summer time is 17:00 UTC.
    at = datetime(2026, 3, 28, 13, 0, tzinfo=timezone(timedelta(hours=-4)))

    with open_database(shop) as connection:
        returned = collect_order(connection, "ord-1002", at)
    with open_database(shop) as connection:
        stored = get_order(connection, "ord-1002")

    assert stored == returned
    assert stored["collected_at"] == "2026-03-28T17:00:00Z"
    assert stored["collected_at_local"] == "2026-03-28T17:00:00+00:00"


def test_collecting_without_a_time_records_now(shop: Path) -> None:
    before = datetime.now(UTC).replace(microsecond=0)
    with open_database(shop) as connection:
        collected_at = collect_order(connection, "ord-1002")["collected_at"]
    after = datetime.now(UTC)

    assert collected_at is not None
    assert before <= datetime.fromisoformat(collected_at) <= after


@pytest.mark.parametrize(
    ("order_id", "at", "reason"),
    [
        ("ord-1003", datetime(2026, 3, 30, tzinfo=UTC), "already collected"),
        ("ord-1001", datetime(2026, 3, 30, tzinfo=UTC), "is not ready"),
        ("ord-9999", datetime(2026, 3, 30, tzinfo=UTC), "no order"),
        ("ord-1002", datetime(2026, 3, 28, 7, 59, 59, tzinfo=UTC), "before it was"),
    ],
)
def test_a_refused_collection_records_nothing(
    shop: Path, order_id: str, at: datetime, reason: str
) -> None:
    def collections() -> list[tuple[str, str]]:
        return connection.execute(
            "SELECT order_id, collected_at FROM collections ORDER BY order_id"
        ).fetchall()

    with open_database(shop) as connection:
        before = collections()
        with pytest.raises(ParcelDeskError, match=reason):
            collect_order(connection, order_id, at)
        assert collections() == before


def test_the_database_refuses_a_second_collection(shop: Path) -> None:
    with open_database(shop) as connection:
        with pytest.raises(sqlite3.IntegrityError):
            connection.execute(
                "INSERT INTO collections (order_id, collected_at)"
                " VALUES ('ord-1003', '2026-03-30T00:00:00Z')"
            )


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
