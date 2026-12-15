"""Guarantee 6: the seeded receipt matches the receipt example, byte for byte.

The test exports the committed application with `git archive HEAD:app`,
installs it on its own from its lock file, seeds it from the shared seed file
and renders the seeded order's receipt. Commit a change to the application
before relying on this test: it reads HEAD, as a harness does.
"""

import io
import json
import os
import subprocess
import tarfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SEED = ROOT / "contract" / "seed" / "seed.json"
EXAMPLE = ROOT / "contract/messages/preview_request/v1/examples/receipt-ord-1001.txt"
SEEDED_ORDER = "ord-1001"


def test_the_seeded_order_is_the_seeds_only_collected_order() -> None:
    orders = json.loads(SEED.read_bytes())["orders"]

    collected = [order["order_id"] for order in orders if "collected_at" in order]
    assert collected == [SEEDED_ORDER]


def test_the_seeded_receipt_matches_the_example_byte_for_byte(tmp_path: Path) -> None:
    export = tmp_path / "app"
    archive = subprocess.run(
        ["git", "archive", "--format=tar", "HEAD:app"],
        cwd=ROOT,
        capture_output=True,
        check=True,
    ).stdout
    with tarfile.open(fileobj=io.BytesIO(archive)) as tar:
        tar.extractall(export, filter="data")
    # The export gets its own environment, not the one running this test.
    env = {name: value for name, value in os.environ.items() if name != "VIRTUAL_ENV"}
    env["PARCEL_DESK_DB"] = str(tmp_path / "shop.sqlite3")

    def parcel_desk(*args: str) -> bytes:
        result = subprocess.run(
            ["uv", "run", "--quiet", "--locked", "--no-dev"]
            + ["python", "-m", "parcel_desk", *args],
            cwd=export,
            env=env,
            capture_output=True,
            check=False,
        )
        assert result.returncode == 0, result.stderr.decode("utf-8", "replace")
        return result.stdout

    assert parcel_desk("seed", "--from", str(SEED)) == b""
    assert parcel_desk("receipt", SEEDED_ORDER) == EXAMPLE.read_bytes()
