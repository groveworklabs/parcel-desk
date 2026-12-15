import sqlite3
from datetime import UTC, datetime
from pathlib import Path

import pytest

from parcel_desk import ParcelDeskError
from parcel_desk.db import open_database
from parcel_desk.orders import collect_order
from parcel_desk.returns import record_return

RETURNS = "SELECT order_id, returned_at, reason, part FROM returns ORDER BY order_id"


def test_a_return_inside_the_window_is_recorded_with_reason_and_time(
    shop: Path,
) -> None:
    at = datetime(2026, 4, 1, 10, 0, tzinfo=UTC)

    with open_database(shop) as connection:
        recorded = record_return(
            connection, "ord-1003", "Wrong size", part="1 of 2 parcels", at=at
        )
    with open_database(shop) as connection:
        stored = connection.execute(RETURNS).fetchall()

    assert recorded == {
        "order_id": "ord-1003",
        "returned_at": "2026-04-01T10:00:00Z",
        "returned_at_local": "2026-04-01T11:00:00+01:00",
        "reason": "Wrong size",
        "part": "1 of 2 parcels",
    }
    assert stored == [
        ("ord-1003", "2026-04-01T10:00:00Z", "Wrong size", "1 of 2 parcels")
    ]


def test_a_return_of_the_whole_order_has_no_part(shop: Path) -> None:
    with open_database(shop) as connection:
        recorded = record_return(
            connection, "ord-1003", "Not needed", at=datetime(2026, 4, 1, tzinfo=UTC)
        )

    assert recorded["part"] is None


def test_a_return_without_a_time_is_recorded_now(shop: Path) -> None:
    with open_database(shop) as connection:
        collect_order(connection, "ord-1002")
        before = datetime.now(UTC).replace(microsecond=0)
        returned_at = record_return(connection, "ord-1002", "Damaged")["returned_at"]
    after = datetime.now(UTC)

    assert returned_at is not None
    assert before <= datetime.fromisoformat(returned_at) <= after


@pytest.mark.parametrize(
    ("order_id", "collected_at", "last_accepted", "first_refused"),
    [
        # Collected on 28 March in London, still on GMT. The window closes at
        # midnight on 12 April, by then BST: 23:00 UTC on 11 April. Using UTC,
        # or the offset in force at collection, would close it at 00:00 UTC.
        (
            "ord-1002",
            datetime(2026, 3, 28, 12, 0, tzinfo=UTC),
            "2026-04-11T22:59:59Z",
            "2026-04-11T23:00:00Z",
        ),
        # Collected on 28 March in Toronto (EDT, UTC-4). The window closes at
        # midnight on 12 April there: 04:00 UTC, four hours after UTC midnight.
        ("ord-2001", None, "2026-04-12T03:59:59Z", "2026-04-12T04:00:00Z"),
    ],
)
def test_the_return_window_closes_at_midnight_on_the_locations_clock(
    shop: Path,
    order_id: str,
    collected_at: datetime | None,
    last_accepted: str,
    first_refused: str,
) -> None:
    with open_database(shop) as connection:
        if collected_at is not None:
            collect_order(connection, order_id, collected_at)

        with pytest.raises(ParcelDeskError, match="return window closed"):
            record_return(
                connection, order_id, "Late", at=datetime.fromisoformat(first_refused)
            )
        assert connection.execute(RETURNS).fetchall() == []

        recorded = record_return(
            connection,
            order_id,
            "Just in time",
            at=datetime.fromisoformat(last_accepted),
        )
        assert recorded["returned_at"] == last_accepted


@pytest.mark.parametrize(
    ("order_id", "reason", "part", "at", "refusal"),
    [
        ("ord-1002", "Damaged", None, "2026-04-01T10:00:00Z", "never collected"),
        ("ord-1001", "Damaged", None, "2026-04-01T10:00:00Z", "never collected"),
        ("ord-9999", "Damaged", None, "2026-04-01T10:00:00Z", "no order"),
        ("ord-1003", "Damaged", None, "2026-03-29T09:14:59Z", "before it was"),
        ("ord-2001", "Damaged", None, "2026-04-01T10:00:00Z", "already returned"),
        ("ord-1003", "  ", None, "2026-04-01T10:00:00Z", "needs a reason"),
        ("ord-1003", "Damaged", "", "2026-04-01T10:00:00Z", "part"),
    ],
)
def test_a_refused_return_records_nothing(
    shop: Path,
    order_id: str,
    reason: str,
    part: str | None,
    at: str,
    refusal: str,
) -> None:
    with open_database(shop) as connection:
        record_return(
            connection, "ord-2001", "Too big", at=datetime(2026, 3, 30, tzinfo=UTC)
        )
        before = connection.execute(RETURNS).fetchall()

        with pytest.raises(ParcelDeskError, match=refusal):
            record_return(
                connection, order_id, reason, part=part, at=datetime.fromisoformat(at)
            )

        assert connection.execute(RETURNS).fetchall() == before


def test_the_database_refuses_a_return_of_an_order_never_collected(
    shop: Path,
) -> None:
    with open_database(shop) as connection:
        with pytest.raises(sqlite3.IntegrityError):
            connection.execute(
                "INSERT INTO returns (order_id, returned_at, reason)"
                " VALUES ('ord-1002', '2026-04-01T10:00:00Z', 'Damaged')"
            )
