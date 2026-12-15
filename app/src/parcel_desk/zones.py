"""Time zones, read only from the pinned tzdata package, never the machine's files."""

import zoneinfo
from datetime import UTC, datetime


def load_zone(name: str) -> zoneinfo.ZoneInfo:
    # An empty search path leaves the tzdata package as the only source of zone
    # rules; no_cache skips any instance loaded earlier from the machine's files.
    zoneinfo.reset_tzpath(to=[])
    return zoneinfo.ZoneInfo.no_cache(name)


def local_time(utc: str, zone: str) -> datetime:
    """A stored UTC time, ``YYYY-MM-DDTHH:MM:SSZ``, on the clock of ``zone``."""
    # Without Z, astimezone would read the time in the machine's own zone.
    if not utc.endswith("Z"):
        raise ValueError(f"not a UTC time: {utc!r}")
    return datetime.fromisoformat(utc).astimezone(load_zone(zone))


def utc_text(moment: datetime) -> str:
    """An aware time as the database stores it: UTC, ``YYYY-MM-DDTHH:MM:SSZ``."""
    # Without a zone, astimezone would read the time in the machine's own zone.
    if moment.tzinfo is None:
        raise ValueError(f"no time zone on {moment.isoformat()}")
    return moment.astimezone(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")
