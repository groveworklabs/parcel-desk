import json
import os
import sqlite3
import subprocess
import sys
from pathlib import Path

import pytest
from test_seeding import SEED

from parcel_desk.__main__ import main
from parcel_desk.db import open_database
from parcel_desk.orders import get_order
from parcel_desk.receipts import render_receipt


def run(*args: str, database: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, "-m", "parcel_desk", *args],
        capture_output=True,
        text=True,
        check=False,
        env={**os.environ, "PARCEL_DESK_DB": str(database)},
    )


def assert_one_line_error(result: subprocess.CompletedProcess[str]) -> None:
    assert result.returncode == 1
    assert result.stdout == ""
    assert result.stderr.startswith("parcel_desk: ")
    assert result.stderr.count("\n") == 1


def test_help_runs_from_the_module_entry_point(tmp_path: Path) -> None:
    result = run("--help", database=tmp_path / "unused.sqlite3")

    assert result.returncode == 0
    assert result.stdout.startswith("usage: parcel_desk")
    assert result.stderr == ""


def test_order_show_prints_one_order_as_json(shop: Path) -> None:
    result = run("order", "show", "ord-1003", database=shop)

    assert result.returncode == 0
    assert result.stderr == ""
    with open_database(shop) as connection:
        assert json.loads(result.stdout) == get_order(connection, "ord-1003")
    assert '"ready_at": "2026-03-29T01:30:00Z"' in result.stdout
    assert '"ready_at_local": "2026-03-29T02:30:00+01:00"' in result.stdout


def test_order_show_refuses_an_unknown_order_in_one_line(shop: Path) -> None:
    result = run("order", "show", "ord-9999", database=shop)

    assert_one_line_error(result)
    assert "no order 'ord-9999'" in result.stderr


def test_receipt_prints_utf8_with_lf_whatever_the_stdout_encoding(
    shop: Path,
) -> None:
    with open_database(shop) as connection:
        expected = render_receipt(connection, "ord-2001").encode("utf-8")
    assert "Café".encode() in expected
    assert b"\r" not in expected
    assert expected.endswith(b"\n")

    for encoding in ("utf-8", "latin-1", "ascii"):
        result = subprocess.run(
            [sys.executable, "-m", "parcel_desk", "receipt", "ord-2001"],
            capture_output=True,
            check=False,
            env={
                **os.environ,
                "PARCEL_DESK_DB": str(shop),
                "PYTHONIOENCODING": encoding,
            },
        )
        assert result.returncode == 0, result.stderr
        assert result.stdout == expected, encoding


@pytest.mark.parametrize(
    ("order_id", "reason"),
    [("ord-9999", "no order 'ord-9999'"), ("ord-1002", "has not been collected")],
)
def test_receipt_refuses_in_one_line(shop: Path, order_id: str, reason: str) -> None:
    result = run("receipt", order_id, database=shop)

    assert_one_line_error(result)
    assert reason in result.stderr


def test_seed_loads_an_empty_database_once(tmp_path: Path) -> None:
    seed_file = tmp_path / "seed.json"
    seed_file.write_text(json.dumps(SEED), encoding="utf-8")
    database = tmp_path / "shop.sqlite3"

    first = run("seed", "--from", str(seed_file), database=database)
    assert (first.returncode, first.stdout, first.stderr) == (0, "", "")
    assert run("receipt", "ord-7", database=database).returncode == 0

    again = run("seed", "--from", str(seed_file), database=database)
    assert_one_line_error(again)
    assert "not empty" in again.stderr


def test_seed_refuses_a_missing_file_in_one_line(tmp_path: Path) -> None:
    result = run(
        "seed", "--from", str(tmp_path / "missing.json"), database=tmp_path / "db"
    )

    assert_one_line_error(result)
    assert "cannot read the seed" in result.stderr


def test_a_database_that_cannot_be_opened_is_reported_in_one_line(
    tmp_path: Path,
) -> None:
    not_a_database = tmp_path / "notes.sqlite3"
    not_a_database.write_text("not a database\n" * 100, encoding="utf-8")

    assert_one_line_error(run("order", "show", "ord-1003", database=tmp_path))
    assert_one_line_error(run("order", "show", "ord-1003", database=not_a_database))


def test_old_sqlite_stops_the_command_line_with_one_line(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr(sqlite3, "sqlite_version", "3.36.0")

    assert main([]) == 1

    captured = capsys.readouterr()
    assert captured.out == ""
    assert captured.err.count("\n") == 1
    assert "SQLite 3.37.0 or later" in captured.err
