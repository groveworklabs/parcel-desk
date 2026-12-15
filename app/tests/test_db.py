import sqlite3
from contextlib import closing
from pathlib import Path

import pytest

from parcel_desk import ParcelDeskError
from parcel_desk.db import MIGRATIONS, migrate, open_database


def user_version(connection: sqlite3.Connection) -> int:
    version: int = connection.execute("PRAGMA user_version").fetchone()[0]
    return version


def write_migrations(directory: Path, scripts: dict[str, str]) -> Path:
    directory.mkdir()
    for name, sql in scripts.items():
        (directory / name).write_text(sql, encoding="utf-8")
    return directory


def test_opening_applies_every_migration_once(tmp_path: Path) -> None:
    count = sum(1 for entry in MIGRATIONS.iterdir() if entry.name.endswith(".sql"))
    assert count > 0

    for _ in range(2):
        with open_database(tmp_path / "shop.sqlite3") as connection:
            assert user_version(connection) == count


def test_every_table_is_strict(tmp_path: Path) -> None:
    with open_database(tmp_path / "shop.sqlite3") as connection:
        tables = connection.execute(
            "SELECT name, strict FROM pragma_table_list"
            " WHERE schema = 'main' AND type = 'table' AND name NOT LIKE 'sqlite_%'"
            " ORDER BY name"
        ).fetchall()

    assert tables, "no table was created"
    assert [name for name, strict in tables if not strict] == []


def test_a_failing_migration_leaves_the_database_and_its_version_unchanged(
    tmp_path: Path,
) -> None:
    migrations = write_migrations(
        tmp_path / "migrations",
        {
            "0001_first.sql": "CREATE TABLE first (id INTEGER PRIMARY KEY) STRICT;",
            "0002_breaks.sql": (
                "CREATE TABLE second (id INTEGER PRIMARY KEY) STRICT;\n"
                "INSERT INTO missing VALUES (1);"
            ),
        },
    )

    with closing(sqlite3.connect(tmp_path / "shop.sqlite3", autocommit=True)) as db:
        with pytest.raises(ParcelDeskError, match="0002_breaks.sql"):
            migrate(db, migrations)

        assert user_version(db) == 1
        assert not db.in_transaction
        tables = db.execute(
            "SELECT name FROM sqlite_schema WHERE type = 'table' ORDER BY name"
        ).fetchall()
        assert tables == [("first",)]


@pytest.mark.parametrize(
    "names",
    [
        ["0001_first.sql", "0003_third.sql"],
        ["0001_first.sql", "2_second.sql"],
        ["0002_second.sql"],
    ],
)
def test_migrations_out_of_sequence_are_refused_before_any_runs(
    tmp_path: Path, names: list[str]
) -> None:
    sql = "CREATE TABLE t{} (id INTEGER PRIMARY KEY) STRICT;"
    migrations = write_migrations(
        tmp_path / "migrations",
        {name: sql.format(index) for index, name in enumerate(names)},
    )

    with closing(sqlite3.connect(tmp_path / "shop.sqlite3", autocommit=True)) as db:
        with pytest.raises(ParcelDeskError, match="out of sequence"):
            migrate(db, migrations)

        assert user_version(db) == 0


def test_a_database_newer_than_the_application_is_refused(tmp_path: Path) -> None:
    path = tmp_path / "shop.sqlite3"
    with closing(sqlite3.connect(path, autocommit=True)) as db:
        db.execute("PRAGMA user_version = 999")

    with pytest.raises(ParcelDeskError, match="999"):
        with open_database(path):
            pass


def test_sqlite_older_than_3_37_is_refused_before_the_file_is_made(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(sqlite3, "sqlite_version", "3.36.0")

    with pytest.raises(ParcelDeskError, match=r"SQLite 3\.37\.0 or later.*3\.36\.0"):
        with open_database(tmp_path / "shop.sqlite3"):
            pass

    assert not (tmp_path / "shop.sqlite3").exists()


def test_the_database_path_comes_from_parcel_desk_db(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    path = tmp_path / "from-environment.sqlite3"
    monkeypatch.setenv("PARCEL_DESK_DB", str(path))

    with open_database():
        pass

    assert path.exists()


@pytest.mark.parametrize(
    ("location_id", "status", "placed_at", "ready_at"),
    [
        # Times are UTC, RFC 3339 with Z, to the second, and real dates.
        ("loc-harbour", "placed", "2026-03-29T02:30:00+01:00", None),
        ("loc-harbour", "placed", "2026-03-29 01:30:00", None),
        ("loc-harbour", "placed", "2026-03-29T01:30:00.5Z", None),
        ("loc-harbour", "placed", "2026-02-30T09:00:00Z", None),
        ("loc-harbour", "ready", "2026-03-29T09:00:00Z", "2026-03-29T10:00:00+00:00"),
        # A status is placed or ready, and only a ready order has a ready time.
        ("loc-harbour", "shipped", "2026-03-29T09:00:00Z", None),
        ("loc-harbour", "ready", "2026-03-29T09:00:00Z", None),
        ("loc-harbour", "placed", "2026-03-29T09:00:00Z", "2026-03-29T10:00:00Z"),
        # An order is ready no earlier than it was placed, at a known location.
        ("loc-harbour", "ready", "2026-03-29T09:00:00Z", "2026-03-29T08:59:59Z"),
        ("loc-nowhere", "placed", "2026-03-29T09:00:00Z", None),
    ],
)
def test_an_invalid_order_is_refused(
    tmp_path: Path,
    location_id: str,
    status: str,
    placed_at: str,
    ready_at: str | None,
) -> None:
    with open_database(tmp_path / "shop.sqlite3") as connection:
        connection.execute(
            "INSERT INTO locations (location_id, name, time_zone)"
            " VALUES ('loc-harbour', 'Harbour Street', 'Europe/London')"
        )
        with pytest.raises(sqlite3.IntegrityError):
            connection.execute(
                "INSERT INTO orders"
                " (order_id, location_id, status, placed_at, ready_at)"
                " VALUES ('ord-1', ?, ?, ?, ?)",
                (location_id, status, placed_at, ready_at),
            )
