-- At most one return per order, of the whole order (part is NULL) or of
-- part of it. Only a collected order can come back: the key references
-- collections. The time is UTC, checked as in 0001; the application checks
-- the return window, which depends on the location's zone.
CREATE TABLE returns (
    order_id TEXT NOT NULL PRIMARY KEY REFERENCES collections (order_id),
    returned_at TEXT NOT NULL
        CHECK (strftime('%Y-%m-%dT%H:%M:%SZ', julianday(returned_at)) = returned_at),
    reason TEXT NOT NULL CHECK (trim(reason) <> ''),
    part TEXT CHECK (trim(part) <> '')
) STRICT;
