"""The Parcel Desk command line: ``python -m parcel_desk``."""

import argparse
import json
import sqlite3
import sys

from parcel_desk import ParcelDeskError
from parcel_desk.db import open_database, require_sqlite
from parcel_desk.orders import get_order
from parcel_desk.receipts import render_receipt
from parcel_desk.seed import load_seed_file


def main(argv: list[str] | None = None) -> int:
    # prog is fixed because argparse's default differs between Python versions.
    parser = argparse.ArgumentParser(
        prog="parcel_desk",
        description="Parcel Desk, a small pickup shop on a single SQLite file."
        " The database is the file named by PARCEL_DESK_DB.",
    )
    commands = parser.add_subparsers(dest="command", metavar="COMMAND")
    order = commands.add_parser("order", help="read orders")
    order_commands = order.add_subparsers(dest="action", metavar="ACTION")
    order_commands.required = True
    show = order_commands.add_parser("show", help="print one order as JSON")
    show.add_argument("order_id", metavar="ID")
    receipt = commands.add_parser(
        "receipt", help="print a collected order's receipt as UTF-8 text"
    )
    receipt.add_argument("order_id", metavar="ID")
    seed = commands.add_parser("seed", help="load a seed file into an empty database")
    seed.add_argument("--from", dest="seed_file", metavar="FILE", required=True)

    try:
        require_sqlite()
        args = parser.parse_args(argv)
        if args.command is None:
            parser.print_help()
            return 0
        with open_database() as connection:
            if args.command == "seed":
                load_seed_file(connection, args.seed_file)
                output = ""
            elif args.command == "receipt":
                output = render_receipt(connection, args.order_id)
            else:
                output = json.dumps(get_order(connection, args.order_id), indent=2)
                output += "\n"
    except (ParcelDeskError, sqlite3.Error) as error:
        print(f"parcel_desk: {error}", file=sys.stderr)
        return 1
    # Bytes, so that neither the locale nor PYTHONIOENCODING changes them.
    sys.stdout.buffer.write(output.encode("utf-8"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
