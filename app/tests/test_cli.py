import sqlite3
import subprocess
import sys

import pytest

from parcel_desk.__main__ import main


def test_help_runs_from_the_module_entry_point() -> None:
    result = subprocess.run(
        [sys.executable, "-m", "parcel_desk", "--help"],
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0
    assert result.stdout.startswith("usage: parcel_desk")
    assert result.stderr == ""


def test_old_sqlite_stops_the_command_line_with_one_line(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr(sqlite3, "sqlite_version", "3.36.0")

    assert main([]) == 1

    captured = capsys.readouterr()
    assert captured.out == ""
    assert captured.err.count("\n") == 1
    assert "SQLite 3.37.0 or later" in captured.err
