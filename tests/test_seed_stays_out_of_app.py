"""The application directory holds no copy of the shared seed or its schema."""

import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SEED = ROOT / "contract" / "seed"


def test_no_tracked_file_in_app_is_a_copy_of_the_seed() -> None:
    listed = subprocess.run(
        ["git", "ls-files", "-z", "--", "app"],
        cwd=ROOT,
        capture_output=True,
        check=True,
    ).stdout.decode("utf-8")
    tracked = [ROOT / name for name in listed.split("\0") if name]
    assert tracked, "git listed nothing under app/, so nothing was checked"

    originals = [SEED / "seed.json", SEED / "seed.schema.json"]
    names = {original.name for original in originals}
    contents = {original.read_bytes() for original in originals}
    documents = [json.loads(original.read_bytes()) for original in originals]

    copies = [
        path.relative_to(ROOT).as_posix()
        for path in tracked
        if path.name in names
        or path.read_bytes() in contents
        or (path.suffix == ".json" and json.loads(path.read_bytes()) in documents)
    ]
    assert copies == []
