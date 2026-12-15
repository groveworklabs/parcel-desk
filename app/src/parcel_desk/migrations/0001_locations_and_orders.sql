-- Every time is UTC, RFC 3339 with Z, to the second. Each CHECK rebuilds the
-- time from its Julian day and compares: an offset, a fraction or another
-- layout comes back different, and so does an impossible date such as 30
-- February, which strftime alone echoes back unchanged on SQLite 3.37.

CREATE TABLE locations (
    location_id TEXT NOT NULL PRIMARY KEY,
    name TEXT NOT NULL,
    -- An IANA time zone name, read from the pinned tzdata package.
    time_zone TEXT NOT NULL
) STRICT;

CREATE TABLE orders (
    order_id TEXT NOT NULL PRIMARY KEY,
    location_id TEXT NOT NULL REFERENCES locations (location_id),
    status TEXT NOT NULL CHECK (status IN ('placed', 'ready')),
    placed_at TEXT NOT NULL
        CHECK (strftime('%Y-%m-%dT%H:%M:%SZ', julianday(placed_at)) = placed_at),
    ready_at TEXT
        CHECK (strftime('%Y-%m-%dT%H:%M:%SZ', julianday(ready_at)) = ready_at),
    CHECK ((status = 'ready') = (ready_at IS NOT NULL)),
    CHECK (ready_at >= placed_at)
) STRICT;
