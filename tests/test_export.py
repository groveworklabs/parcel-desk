"""Guarantee 5: an agent's checkout holds only the application, and runs alone.

A harness makes the checkout with `git archive <tag>:app`. The export must
hold no contract or fixture file: no schema, example, cases file, glossary,
seed, plan, check or reference patch, under any name. It must install from
its own lock file and pass its own tests.
"""

import io
import json
import os
import shutil
import subprocess
import tarfile
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
# Names any project may use; their content is still compared.
COMMON_NAMES = {"README.md", "pytest.ini"}


def git(*args: str) -> bytes:
    return subprocess.run(
        ["git", *args], cwd=ROOT, capture_output=True, check=True
    ).stdout


def contract_and_fixture_files() -> list[Path]:
    listed = git("ls-files", "-z", "--", "contract", "fixtures").decode("utf-8")
    return [ROOT / name for name in listed.split("\0") if name]


def json_or_none(data: bytes) -> object:
    try:
        return json.loads(data)
    except ValueError:
        return None


def forbidden_files(export: Path) -> list[str]:
    """Each file in an export that is, or copies, a contract or fixture file."""
    originals = contract_and_fixture_files()
    by_content = {path.read_bytes(): path.relative_to(ROOT) for path in originals}
    by_document = [
        (json.loads(path.read_bytes()), path.relative_to(ROOT))
        for path in originals
        if path.suffix == ".json"
    ]
    names = {path.name for path in originals} - COMMON_NAMES

    # os.walk does not follow links, so a linked folder is reported, not read.
    entries = [
        Path(folder, name)
        for folder, folders, files in os.walk(export)
        for name in folders + files
    ]
    problems = []
    for path in sorted(entries):
        where = path.relative_to(export).as_posix()
        if path.is_symlink():
            problems.append(f"{where} is a link")
            continue
        if not path.is_file():
            continue
        data = path.read_bytes()
        document = json_or_none(data) if path.suffix == ".json" else None
        copied = [original for parsed, original in by_document if parsed == document]
        if data in by_content:
            problems.append(f"{where} is a copy of {by_content[data]}")
        elif copied:
            problems.append(f"{where} holds the same JSON as {copied[0]}")
        elif path.name in names:
            problems.append(f"{where} has the name of a contract or fixture file")
        elif path.suffix in {".patch", ".diff"}:
            problems.append(f"{where} is a patch")
    return problems


@pytest.fixture(scope="module")
def export(tmp_path_factory: pytest.TempPathFactory) -> Path:
    """The committed application, as `git archive HEAD:app` exports it."""
    destination = tmp_path_factory.mktemp("export") / "app"
    with tarfile.open(
        fileobj=io.BytesIO(git("archive", "--format=tar", "HEAD:app"))
    ) as tar:
        tar.extractall(destination, filter="data")
    return destination


def test_the_export_holds_only_the_application(export: Path) -> None:
    assert {"pyproject.toml", "uv.lock", "src", "tests"} <= {
        path.name for path in export.iterdir()
    }
    assert forbidden_files(export) == []


def test_the_export_installs_from_its_lock_and_passes_its_tests(
    export: Path, tmp_path: Path
) -> None:
    # A copy, so the shared export stays as git archive wrote it.
    copy = tmp_path / "app"
    shutil.copytree(export, copy)
    env = {name: value for name, value in os.environ.items() if name != "VIRTUAL_ENV"}

    for command in (
        ["uv", "sync", "--locked"],
        ["uv", "run", "--locked", "pytest", "-q"],
    ):
        result = subprocess.run(
            command, cwd=copy, env=env, capture_output=True, text=True, check=False
        )
        assert result.returncode == 0, f"{command}: {result.stdout}{result.stderr}"


def test_a_planted_contract_or_fixture_file_is_found(
    export: Path, tmp_path: Path
) -> None:
    planted = tmp_path / "app"
    shutil.copytree(export, planted)
    tests = planted / "tests"
    shutil.copy(ROOT / "contract/seed/seed.json", tests / "shop.json")
    cases = json.loads((ROOT / "contract/cases.json").read_bytes())
    (tests / "outcomes.json").write_text(json.dumps(cases), encoding="utf-8")
    (tests / "plan.md").write_text("A different plan.\n", encoding="utf-8")
    shutil.copy(ROOT / "fixtures/nickname/reference.patch", tests / "solution.txt")
    (tests / "nickname.diff").write_text("--- a\n+++ b\n", encoding="utf-8")
    (tests / "contract").symlink_to(ROOT / "contract")

    assert forbidden_files(planted) == [
        "tests/contract is a link",
        "tests/nickname.diff is a patch",
        "tests/outcomes.json holds the same JSON as contract/cases.json",
        "tests/plan.md has the name of a contract or fixture file",
        "tests/shop.json is a copy of contract/seed/seed.json",
        "tests/solution.txt is a copy of fixtures/nickname/reference.patch",
    ]
