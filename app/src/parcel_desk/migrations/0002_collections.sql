-- An order is collected at most once: its ID is the key. The time is UTC,
-- checked as in 0001.
CREATE TABLE collections (
    order_id TEXT NOT NULL PRIMARY KEY REFERENCES orders (order_id),
    collected_at TEXT NOT NULL
        CHECK (strftime('%Y-%m-%dT%H:%M:%SZ', julianday(collected_at)) = collected_at)
) STRICT;
