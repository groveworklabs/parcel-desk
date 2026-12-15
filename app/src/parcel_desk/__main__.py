"""The Parcel Desk command line: ``python -m parcel_desk``."""

import argparse


def main(argv: list[str] | None = None) -> int:
    # prog is fixed because argparse's default differs between Python versions.
    parser = argparse.ArgumentParser(
        prog="parcel_desk",
        description="Parcel Desk, a small pickup shop on a single SQLite file.",
    )
    parser.parse_args(argv)
    parser.print_help()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
