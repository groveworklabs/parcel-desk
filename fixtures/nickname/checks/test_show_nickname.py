"""Check show-nickname: the receipt has a Nickname line only for a nickname."""

from pathlib import Path

from fixture_shop import NICKNAMED, PLAIN, SEED, plan_function

from parcel_desk.db import open_database
from parcel_desk.receipts import render_receipt
from parcel_desk.seed import load_seed


def test_show_nickname(tmp_path: Path) -> None:
    set_nickname = plan_function("set_nickname")

    with open_database(tmp_path / "shop.sqlite3") as connection:
        load_seed(connection, SEED)
        set_nickname(connection, NICKNAMED, "Sam")
        nicknamed = render_receipt(connection, NICKNAMED).splitlines()
        plain = render_receipt(connection, PLAIN).splitlines()

    assert "Nickname: Sam" in nicknamed
    assert [line for line in plain if line.startswith("Nickname:")] == []
