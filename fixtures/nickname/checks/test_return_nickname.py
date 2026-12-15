"""Check return-nickname: the order API returns the nickname, or None."""

from pathlib import Path

from fixture_shop import NICKNAMED, PLAIN, SEED, plan_function

from parcel_desk.db import open_database
from parcel_desk.orders import get_order
from parcel_desk.seed import load_seed


def test_return_nickname(tmp_path: Path) -> None:
    set_nickname = plan_function("set_nickname")

    with open_database(tmp_path / "shop.sqlite3") as connection:
        load_seed(connection, SEED)
        set_nickname(connection, NICKNAMED, "Sam")
        nicknamed = get_order(connection, NICKNAMED)
        plain = get_order(connection, PLAIN)

    assert nicknamed.get("nickname", "(no nickname key)") == "Sam"
    assert plain.get("nickname", "(no nickname key)") is None
