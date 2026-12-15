from pathlib import Path

import pytest

from parcel_desk.db import open_database

# Invented locations and orders. Rows go in out of order, so a query that
# relied on insertion or key order instead of its ORDER BY would show it.
SHOP = """
BEGIN;
INSERT INTO locations (location_id, name, time_zone) VALUES
    ('loc-orchard', 'Orchard Lane Café', 'America/Toronto'),
    ('loc-harbour', 'Harbour Street', 'Europe/London');
INSERT INTO orders (order_id, location_id, status, placed_at, ready_at) VALUES
    ('ord-1003', 'loc-harbour', 'ready', '2026-03-28T09:00:00Z',
        '2026-03-29T01:30:00Z'),
    ('ord-2001', 'loc-orchard', 'ready', '2026-03-27T14:00:00Z',
        '2026-03-27T18:15:00Z'),
    ('ord-1001', 'loc-harbour', 'placed', '2026-03-28T09:00:00Z', NULL),
    ('ord-1002', 'loc-harbour', 'ready', '2026-03-27T16:45:00Z',
        '2026-03-28T08:00:00Z');
INSERT INTO collections (order_id, collected_at) VALUES
    ('ord-2001', '2026-03-28T13:05:00Z'),
    ('ord-1003', '2026-03-29T09:15:00Z');
COMMIT;
"""


@pytest.fixture
def shop(tmp_path: Path) -> Path:
    """A database file holding two locations and four orders, two collected."""
    path = tmp_path / "shop.sqlite3"
    with open_database(path) as connection:
        connection.executescript(SHOP)
    return path
