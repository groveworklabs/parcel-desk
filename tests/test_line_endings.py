"""Every contract and fixture file is kept, and checked out, with LF endings."""

import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def git(*args: str, stdin: bytes = b"") -> list[str]:
    output = subprocess.run(
        ["git", *args], cwd=ROOT, input=stdin, capture_output=True, check=True
    ).stdout
    return [field for field in output.decode("utf-8").split("\0") if field]


def test_contract_and_fixture_files_are_kept_at_lf() -> None:
    files = git("ls-files", "-z", "--", "contract", "fixtures")
    assert "contract/messages/preview_request/v1/examples/receipt-ord-1001.txt" in files

    # check-attr prints each file as three fields: path, attribute, value.
    attributes = git(
        "check-attr", "-z", "--stdin", "eol", stdin="\0".join(files).encode()
    )
    eol = dict(zip(attributes[0::3], attributes[2::3], strict=True))

    assert [name for name in files if eol[name] != "lf"] == []
    assert [name for name in files if b"\r" in (ROOT / name).read_bytes()] == []
