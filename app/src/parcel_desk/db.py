"""The Parcel Desk database: one SQLite file, changed only by numbered migrations.

A migration is a file ``migrations/NNNN_<summary>.sql``, numbered from 0001 with
no gaps. It holds no transaction control: the runner applies it in one explicit
transaction together with its ``PRAGMA user_version`` update, so a migration
that fails leaves the database and its version as they were. A merged
migration is never edited, only followed by a new one. Every table is STRICT.

Connections are in autocommit mode: a write of more than one statement wraps
itself in ``BEGIN`` and ``COMMIT``.
"""

import os
import sqlite3
from collections.abc import Iterator
from contextlib import contextmanager
from importlib import resources
from importlib.resources.abc import Traversable

from parcel_desk import ParcelDeskError

MIGRATIONS = resources.files(__package__).joinpath("migrations")
MIN_SQLITE_VERSION = (3, 37, 0)  # the first release with STRICT tables
DEFAULT_PATH = "parcel-desk.sqlite3"


def require_sqlite() -> None:
    found = sqlite3.sqlite_version
    if tuple(int(part) for part in found.split(".")) < MIN_SQLITE_VERSION:
        raise ParcelDeskError(
            "Parcel Desk needs SQLite 3.37.0 or later for STRICT tables;"
            f" this Python has SQLite {found}"
        )


@contextmanager
def open_database(
    path: str | os.PathLike[str] | None = None,
) -> Iterator[sqlite3.Connection]:
    """Open the database, at ``PARCEL_DESK_DB`` if no path is given, and migrate it.

    The connection is closed on every path out, errors included.
    """
    require_sqlite()
    if path is None:
        path = os.environ.get("PARCEL_DESK_DB") or DEFAULT_PATH
    connection = sqlite3.connect(path, autocommit=True)
    try:
        connection.execute("PRAGMA foreign_keys = ON")
        migrate(connection)
        yield connection
    finally:
        connection.close()


def migrate(
    connection: sqlite3.Connection, directory: Traversable = MIGRATIONS
) -> None:
    """Apply, in order, each migration the database has not had yet."""
    migrations = sorted(
        (entry for entry in directory.iterdir() if entry.name.endswith(".sql")),
        key=lambda entry: entry.name,
    )
    for number, entry in enumerate(migrations, start=1):
        if not entry.name.startswith(f"{number:04d}_"):
            raise ParcelDeskError(
                f"migration {entry.name} is out of sequence:"
                f" expected {number:04d}_<summary>.sql"
            )

    applied: int = connection.execute("PRAGMA user_version").fetchone()[0]
    if applied > len(migrations):
        raise ParcelDeskError(
            f"the database is at migration {applied}, but this version of"
            f" Parcel Desk knows only {len(migrations)}"
        )

    for number, entry in enumerate(migrations[applied:], start=applied + 1):
        script = entry.read_text(encoding="utf-8")
        try:
            connection.executescript(
                f"BEGIN;\n{script}\nPRAGMA user_version = {number};\nCOMMIT;"
            )
        except sqlite3.Error as error:
            if connection.in_transaction:
                connection.execute("ROLLBACK")
            raise ParcelDeskError(f"migration {entry.name} failed: {error}") from error
