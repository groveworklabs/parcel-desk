"""The Parcel Desk command line: ``python -m parcel_desk``."""

import argparse
import sys

from parcel_desk import ParcelDeskError
from parcel_desk.db import require_sqlite


def main(argv: list[str] | None = None) -> int:
    # prog is fixed because argparse's default differs between Python versions.
    parser = argparse.ArgumentParser(
        prog="parcel_desk",
        description="Parcel Desk, a small pickup shop on a single SQLite file.",
    )
    try:
        require_sqlite()
        parser.parse_args(argv)
    except ParcelDeskError as error:
        print(f"parcel_desk: {error}", file=sys.stderr)
        return 1
    parser.print_help()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
