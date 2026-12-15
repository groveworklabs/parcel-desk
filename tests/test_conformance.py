"""The conformance instructions stay true to the repository they describe."""

import json
import re
import tomllib
from pathlib import Path
from typing import Any

import pytest
from jsonschema import Draft202012Validator
from run_check import PYTEST

ROOT = Path(__file__).resolve().parent.parent
CONFORMANCE = (ROOT / "docs" / "CONFORMANCE.md").read_text(encoding="utf-8")


def locked(package: str) -> str:
    lock = tomllib.loads((ROOT / "uv.lock").read_text(encoding="utf-8"))
    [version] = [p["version"] for p in lock["package"] if p["name"] == package]
    return str(version)


@pytest.mark.parametrize("package", ["pytest", "jsonschema"])
def test_the_pinned_versions_are_the_ones_the_repository_locks(package: str) -> None:
    version = locked(package)

    assert f"| {package} | {version} |" in CONFORMANCE
    assert f"{package}=={version}" in CONFORMANCE
    if package == "pytest":
        assert f"pytest=={version}" == PYTEST


def test_the_reader_sketch_runs_against_the_cases_file(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    [sketch] = re.findall(r"```python\n(.*?)```", CONFORMANCE, re.DOTALL)
    (tmp_path / ".parcel-desk").symlink_to(ROOT)
    monkeypatch.chdir(tmp_path)

    def accepts(document: Any) -> bool:
        """A reader that follows each message's schema, as published."""
        message = document.get("message", "") if isinstance(document, dict) else ""
        name, _, version = str(message).partition("/")
        schema = ROOT / "contract/messages" / name / version / "schema.json"
        return schema.is_file() and Draft202012Validator(
            json.loads(schema.read_bytes())
        ).is_valid(document)

    exec(sketch, {"accepts": accepts})  # noqa: S102


def test_the_example_rename_is_a_real_field() -> None:
    schema = ROOT / "contract/messages/checker_response/v1/schema.json"

    assert "test_summary" in json.loads(schema.read_bytes())["required"]
    assert "rename `test_summary` to `tests_summary`" in CONFORMANCE
