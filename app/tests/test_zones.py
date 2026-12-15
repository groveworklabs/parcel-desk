import re
import tomllib
import zoneinfo
from collections.abc import Iterator
from datetime import datetime
from importlib import resources
from pathlib import Path

import pytest

from parcel_desk.db import open_database
from parcel_desk.zones import load_zone, local_time, utc_text

APP = Path(__file__).resolve().parent.parent


def test_tzdata_is_the_only_runtime_dependency_and_is_pinned_exactly() -> None:
    project = tomllib.loads((APP / "pyproject.toml").read_text(encoding="utf-8"))

    [dependency] = project["project"]["dependencies"]
    assert re.fullmatch(r"tzdata==\d{4}\.\d+", dependency)


@pytest.fixture
def machine_only_zone(tmp_path: Path) -> Iterator[str]:
    """A zone that a machine search path holds and the tzdata package does not."""
    utc = resources.files("tzdata").joinpath("zoneinfo", "UTC").read_bytes()
    (tmp_path / "Parcel").mkdir()
    (tmp_path / "Parcel" / "Machine").write_bytes(utc)
    zoneinfo.reset_tzpath(to=[str(tmp_path)])
    try:
        yield "Parcel/Machine"
    finally:
        zoneinfo.reset_tzpath()


def test_zones_load_only_from_tzdata(machine_only_zone: str) -> None:
    zoneinfo.ZoneInfo.no_cache(machine_only_zone)  # the machine path really has it

    with pytest.raises(zoneinfo.ZoneInfoNotFoundError):
        load_zone(machine_only_zone)

    assert zoneinfo.TZPATH == ()
    assert str(load_zone("Europe/London")) == "Europe/London"


@pytest.mark.parametrize(
    ("ready_at", "shown"),
    [
        # Clocks go forward at 01:00 UTC on 29 March 2026: one hour apart in
        # UTC, two hours apart on the location's clock.
        ("2026-03-29T00:30:00Z", "2026-03-29T00:30:00+00:00"),
        ("2026-03-29T01:30:00Z", "2026-03-29T02:30:00+01:00"),
        # Clocks go back at 01:00 UTC on 25 October 2026: the location's
        # clock shows 01:30 twice, and only the UTC time tells them apart.
        ("2026-10-25T00:30:00Z", "2026-10-25T01:30:00+01:00"),
        ("2026-10-25T01:30:00Z", "2026-10-25T01:30:00+00:00"),
    ],
)
def test_ready_time_in_the_locations_zone_across_daylight_saving(
    tmp_path: Path, ready_at: str, shown: str
) -> None:
    with open_database(tmp_path / "shop.sqlite3") as connection:
        connection.execute(
            "INSERT INTO locations (location_id, name, time_zone)"
            " VALUES ('loc-harbour', 'Harbour Street', 'Europe/London')"
        )
        connection.execute(
            "INSERT INTO orders (order_id, location_id, status, placed_at, ready_at)"
            " VALUES ('ord-1', 'loc-harbour', 'ready', '2026-03-28T09:00:00Z', ?)",
            (ready_at,),
        )
        [(stored, zone)] = connection.execute(
            "SELECT o.ready_at, l.time_zone"
            " FROM orders AS o JOIN locations AS l USING (location_id)"
            " WHERE o.order_id = 'ord-1'"
        ).fetchall()

    assert stored == ready_at
    assert local_time(stored, zone).isoformat() == shown


def test_a_time_that_is_not_utc_is_refused() -> None:
    with pytest.raises(ValueError, match="not a UTC time"):
        local_time("2026-03-29T01:30:00", "Europe/London")


def test_an_aware_time_is_stored_in_utc_to_the_second() -> None:
    at = datetime(2026, 3, 29, 2, 30, 15, 900, tzinfo=load_zone("Europe/London"))

    assert utc_text(at) == "2026-03-29T01:30:15Z"


def test_a_time_without_a_zone_is_refused_for_storage() -> None:
    with pytest.raises(ValueError, match="no time zone"):
        utc_text(datetime(2026, 3, 29, 1, 30))  # noqa: DTZ001
