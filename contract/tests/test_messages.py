"""Each message's schema and examples agree.

Part of the schema test: it needs only pytest and jsonschema, and never
imports the application. #11 adds strict reading, unknown properties at every
level, field coverage and the cases file.
"""

import hashlib
import json
from pathlib import Path
from typing import Any

import pytest
from jsonschema import Draft202012Validator

MESSAGES = Path(__file__).resolve().parent.parent / "messages"
VERSIONS = sorted(MESSAGES.glob("*/v*"))
ACCEPTED = sorted(MESSAGES.glob("*/v*/examples/accept/*.json"))
DENIED = sorted(MESSAGES.glob("*/v*/examples/deny/*.json"))


def load(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def example_id(example: Path) -> str:
    return example.relative_to(MESSAGES).as_posix()


def validator(example: Path) -> Draft202012Validator:
    return Draft202012Validator(load(example.parents[2] / "schema.json"))


def strings(document: Any) -> list[str]:
    """Every string in a JSON document, keys included, at any depth."""
    if isinstance(document, dict):
        return [s for k, v in document.items() for s in (k, *strings(v))]
    if isinstance(document, list):
        return [s for item in document for s in strings(item)]
    return [document] if isinstance(document, str) else []


def test_every_message_has_its_examples() -> None:
    assert [version.relative_to(MESSAGES).as_posix() for version in VERSIONS] == [
        "attempt_record/v1",
        "checker_response/v1",
        "governance_case/v1",
        "preview_listing/v1",
        "preview_request/v1",
    ]
    for version in VERSIONS:
        assert list(version.glob("examples/accept/*.json")), version
        # The preview listing grants nothing, so it has no deny example.
        has_deny = version.parent.name != "preview_listing"
        assert bool(list(version.glob("examples/deny/*.json"))) == has_deny, version


@pytest.mark.parametrize("version", VERSIONS, ids=lambda path: path.parent.name)
def test_each_schema_is_2020_12_and_requires_its_marker(version: Path) -> None:
    schema = load(version / "schema.json")
    Draft202012Validator.check_schema(schema)

    assert "message" in schema["required"]
    assert schema["properties"]["message"]["const"] == (
        f"{version.parent.name}/{version.name}"
    )
    assert [s for s in strings(schema) if s.startswith("x-unknown-")] == []


@pytest.mark.parametrize("example", ACCEPTED, ids=example_id)
def test_each_accepted_example_is_valid(example: Path) -> None:
    validator(example).validate(load(example))


@pytest.mark.parametrize("example", DENIED, ids=example_id)
def test_each_deny_example_is_invalid_and_carries_a_reserved_value(
    example: Path,
) -> None:
    document = load(example)

    assert not validator(example).is_valid(document)
    assert any(s.startswith("x-unknown-") for s in strings(document))


@pytest.mark.parametrize(
    "example",
    sorted(MESSAGES.glob("checker_response/v*/examples/*/*.json")),
    ids=example_id,
)
def test_each_checker_patch_digest_recomputes(example: Path) -> None:
    document = load(example)
    digest = hashlib.sha256(document["patch"].encode("utf-8")).hexdigest()

    assert document["patch_digest"] == f"sha256:{digest}"
