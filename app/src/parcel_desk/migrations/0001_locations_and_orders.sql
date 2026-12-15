-- Every time is UTC, RFC 3339 with Z, to the second: strftime rewrites any
-- other form, an offset or an impossible date, so the CHECKs refuse it.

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
        CHECK (strftime('%Y-%m-%dT%H:%M:%SZ', placed_at) = placed_at),
    ready_at TEXT
        CHECK (strftime('%Y-%m-%dT%H:%M:%SZ', ready_at) = ready_at),
    CHECK ((status = 'ready') = (ready_at IS NOT NULL)),
    CHECK (ready_at >= placed_at)
) STRICT;
