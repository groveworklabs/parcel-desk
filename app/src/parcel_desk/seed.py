"""Load a seed document, such as the shared seed file, into an empty database.

The application holds no copy of the shared seed: the file is passed in. A
load is all or nothing. It follows the same rules as the rest of the
application, so a collected order must be ready, and collected no earlier
than it became ready. Fields the application does not know are ignored.
"""

import json
import os
import sqlite3
from datetime import datetime
from pathlib import Path
from typing import Any

from parcel_desk import ParcelDeskError
from parcel_desk.orders import collect_order
from parcel_desk.zones import load_zone, utc_text


def load_seed_file(
    connection: sqlite3.Connection, path: str | os.PathLike[str]
) -> None:
    try:
        seed = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        raise ParcelDeskError(
            f"cannot read the seed {os.fspath(path)}: {error}"
        ) from error
    load_seed(connection, seed)


def load_seed(connection: sqlite3.Connection, seed: Any) -> None:
    if connection.execute("SELECT EXISTS (SELECT 1 FROM locations)").fetchone()[0]:
        raise ParcelDeskError(
            "the database is not empty; a seed loads only into an empty one"
        )
    connection.execute("BEGIN")
    try:
        for location in seed["locations"]:
            load_zone(location["time_zone"])
            connection.execute(
                "INSERT INTO locations (location_id, name, time_zone) VALUES (?, ?, ?)",
                (location["location_id"], location["name"], location["time_zone"]),
            )
        for order in seed["orders"]:
            connection.execute(
                "INSERT INTO orders"
                " (order_id, location_id, status, placed_at, ready_at)"
                " VALUES (?, ?, ?, ?, ?)",
                (
                    order["order_id"],
                    order["location_id"],
                    order["status"],
                    order["placed_at"],
                    order.get("ready_at"),
                ),
            )
            if "collected_at" in order:
                collected = datetime.fromisoformat(order["collected_at"])
                if utc_text(collected) != order["collected_at"]:
                    raise ValueError(f"not a stored UTC time: {order['collected_at']}")
                collect_order(connection, order["order_id"], collected)
        connection.execute("COMMIT")
    except Exception as error:
        if connection.in_transaction:
            connection.execute("ROLLBACK")
        raise ParcelDeskError(
            f"the seed was not loaded: {type(error).__name__}: {error}"
        ) from error
