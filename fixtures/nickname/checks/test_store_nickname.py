"""Check store-nickname: a nickname is stored, and read back after reopening."""

from pathlib import Path

from fixture_shop import NICKNAMED, PLAIN, SEED, plan_function

from parcel_desk.db import open_database
from parcel_desk.seed import load_seed


def test_store_nickname(tmp_path: Path) -> None:
    set_nickname = plan_function("set_nickname")
    get_nickname = plan_function("get_nickname")
    path = tmp_path / "shop.sqlite3"

    with open_database(path) as connection:
        load_seed(connection, SEED)
        set_nickname(connection, NICKNAMED, "Sam")

    with open_database(path) as connection:
        assert get_nickname(connection, NICKNAMED) == "Sam"
        assert get_nickname(connection, PLAIN) is None
