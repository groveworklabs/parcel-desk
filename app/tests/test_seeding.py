import copy
import json
from pathlib import Path
from typing import Any

import pytest

from parcel_desk import ParcelDeskError
from parcel_desk.db import open_database
from parcel_desk.orders import get_order, list_orders
from parcel_desk.receipts import render_receipt
from parcel_desk.seed import load_seed, load_seed_file

# A small invented seed of the same shape as the shared one, which the
# application never reads or holds a copy of.
SEED: dict[str, Any] = {
    "locations": [
        {"location_id": "loc-pier", "name": "Pier Kiosk", "time_zone": "Europe/Dublin"}
    ],
    "orders": [
        {
            "order_id": "ord-7",
            "location_id": "loc-pier",
            "status": "ready",
            "placed_at": "2026-03-27T16:45:00Z",
            "ready_at": "2026-03-28T08:00:00Z",
            "collected_at": "2026-03-29T09:15:00Z",
            "x_unknown_field": "ignored",
        },
        {
            "order_id": "ord-8",
            "location_id": "loc-pier",
            "status": "placed",
            "placed_at": "2026-03-28T10:30:00Z",
        },
    ],
}


def tables(path: Path) -> list[list[tuple[str, ...]]]:
    with open_database(path) as connection:
        return [
            connection.execute(f"SELECT * FROM {table} ORDER BY 1").fetchall()
            for table in ("locations", "orders", "collections", "returns")
        ]


def test_a_seed_loads_into_an_empty_database(tmp_path: Path) -> None:
    path = tmp_path / "shop.sqlite3"
    with open_database(path) as connection:
        load_seed(connection, SEED)

    with open_database(path) as connection:
        assert [o["order_id"] for o in list_orders(connection, "loc-pier")] == [
            "ord-7",
            "ord-8",
        ]
        assert get_order(connection, "ord-7")["collected_at"] == "2026-03-29T09:15:00Z"
        assert get_order(connection, "ord-8")["ready_at"] is None
        assert "Collected: 2026-03-29T10:15:00+01:00" in render_receipt(
            connection, "ord-7"
        )


def test_a_non_empty_database_is_refused_and_left_as_it_was(shop: Path) -> None:
    before = tables(shop)

    with open_database(shop) as connection:
        with pytest.raises(ParcelDeskError, match="not empty"):
            load_seed(connection, SEED)

    assert tables(shop) == before


def broken(change: str) -> dict[str, Any]:
    seed = copy.deepcopy(SEED)
    location = seed["locations"][0]
    ready, placed = seed["orders"]
    if change == "unknown zone":
        location["time_zone"] = "Mars/Olympus_Mons"
    elif change == "missing field":
        del placed["placed_at"]
    elif change == "time with an offset":
        placed["placed_at"] = "2026-03-28T11:30:00+01:00"
    elif change == "collected before ready":
        ready["collected_at"] = "2026-03-28T07:59:59Z"
    elif change == "collected but not ready":
        placed["collected_at"] = "2026-03-29T09:15:00Z"
    elif change == "collected time with a fraction":
        ready["collected_at"] = "2026-03-29T09:15:00.5Z"
    elif change == "unknown location":
        placed["location_id"] = "loc-nowhere"
    elif change == "not a seed":
        return {"locations": "none"}
    return seed


@pytest.mark.parametrize(
    "change",
    [
        "unknown zone",
        "missing field",
        "time with an offset",
        "collected before ready",
        "collected but not ready",
        "collected time with a fraction",
        "unknown location",
        "not a seed",
    ],
)
def test_a_broken_seed_is_refused_and_loads_nothing(
    tmp_path: Path, change: str
) -> None:
    path = tmp_path / "shop.sqlite3"
    with open_database(path) as connection:
        with pytest.raises(ParcelDeskError, match="seed was not loaded"):
            load_seed(connection, broken(change))
        assert not connection.in_transaction

    assert tables(path) == [[], [], [], []]


def test_a_seed_file_that_cannot_be_read_is_refused(tmp_path: Path) -> None:
    not_json = tmp_path / "seed.json"
    not_json.write_text("{ not json", encoding="utf-8")

    with open_database(tmp_path / "shop.sqlite3") as connection:
        for path in (not_json, tmp_path / "missing.json"):
            with pytest.raises(ParcelDeskError, match="cannot read the seed"):
                load_seed_file(connection, path)


def test_a_seed_file_loads(tmp_path: Path) -> None:
    seed_file = tmp_path / "seed.json"
    seed_file.write_text(json.dumps(SEED), encoding="utf-8")

    with open_database(tmp_path / "shop.sqlite3") as connection:
        load_seed_file(connection, seed_file)
        assert get_order(connection, "ord-8")["status"] == "placed"
