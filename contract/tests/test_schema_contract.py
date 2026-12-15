"""The schema test: the seven checks of ADR-0001, run on this copy of the contract.

A consumer runs it against its pinned copy with only pytest and jsonschema
installed: `python -m pytest <pinned copy>/contract/tests`.
"""

import hashlib
import sys
from pathlib import Path
from typing import Any

import pytest
from contract_checks import (
    CONTRACT,
    accepted_problems,
    cases_problems,
    coverage_problems,
    deny_problems,
    entries,
    load,
    pattern_problems,
    schema_problems,
    unknown_property_problems,
)

VERSIONS = sorted(CONTRACT.glob("messages/*/v*"))
ACCEPTED = sorted(CONTRACT.glob("messages/*/v*/examples/accept/*.json"))
DENIED = sorted(CONTRACT.glob("messages/*/v*/examples/deny/*.json"))


def name(path: Path) -> str:
    return path.relative_to(CONTRACT / "messages").as_posix()


def schema_for(example: Path) -> Any:
    return load(example.parents[2] / "schema.json")


def test_every_message_has_its_examples() -> None:
    assert [name(version) for version in VERSIONS] == [
        "attempt_record/v1",
        "checker_response/v1",
        "governance_case/v1",
        "preview_listing/v1",
        "preview_request/v1",
    ]
    for version in VERSIONS:
        assert list(version.glob("examples/accept/*.json")), name(version)
        # The preview listing grants nothing, so it has no deny example.
        has_deny = version.parent.name != "preview_listing"
        assert bool(list(version.glob("examples/deny/*.json"))) == has_deny


@pytest.mark.parametrize("version", VERSIONS, ids=name)
def test_1_each_schema_is_valid_2020_12_and_lists_no_reserved_value(
    version: Path,
) -> None:
    schema = load(version / "schema.json")

    assert schema_problems(schema) == []
    assert "message" in schema["required"]
    assert schema["properties"]["message"]["const"] == name(version)


@pytest.mark.parametrize("example", ACCEPTED, ids=name)
def test_2_each_accepted_example_is_valid_as_published_and_strictly(
    example: Path,
) -> None:
    assert accepted_problems(schema_for(example), load(example)) == []


@pytest.mark.parametrize("example", ACCEPTED, ids=name)
def test_3_each_accepted_example_takes_an_unknown_property_at_every_level(
    example: Path,
) -> None:
    assert unknown_property_problems(schema_for(example), load(example)) == []


@pytest.mark.parametrize("version", VERSIONS, ids=name)
def test_4_every_declared_path_and_listed_value_has_an_accepted_example(
    version: Path,
) -> None:
    accepted = [load(path) for path in sorted(version.glob("examples/accept/*.json"))]

    assert coverage_problems(load(version / "schema.json"), accepted) == []


@pytest.mark.parametrize("example", DENIED, ids=name)
def test_5_each_deny_example_is_invalid(example: Path) -> None:
    assert deny_problems(schema_for(example), load(example)) == []


@pytest.mark.parametrize("version", VERSIONS, ids=name)
def test_6_digests_and_timestamps_follow_their_patterns(version: Path) -> None:
    examples = [load(path) for path in sorted(version.glob("examples/*/*.json"))]

    assert pattern_problems(load(version / "schema.json"), examples) == []


def test_7_the_cases_file_lists_every_example_once() -> None:
    assert cases_problems(load(CONTRACT / "cases.json"), CONTRACT) == []


@pytest.mark.parametrize(
    "example",
    sorted(CONTRACT.glob("messages/checker_response/v*/examples/*/*.json")),
    ids=name,
)
def test_each_checker_patch_digest_recomputes_from_its_patch(example: Path) -> None:
    document = load(example)
    digest = hashlib.sha256(document["patch"].encode("utf-8")).hexdigest()

    assert document["patch_digest"] == f"sha256:{digest}"


def test_every_patch_digest_is_the_digest_of_a_patch_held_here() -> None:
    held = {
        "sha256:" + hashlib.sha256(load(path)["patch"].encode("utf-8")).hexdigest()
        for path in CONTRACT.glob("messages/checker_response/v*/examples/*/*.json")
    }
    digests = {
        name(path): value
        for path in CONTRACT.glob("messages/*/v*/examples/*/*.json")
        for field, value in entries(load(path))
        if field[-1] == "patch_digest"
    }

    assert held
    assert {example: d for example, d in digests.items() if d not in held} == {}


def test_the_application_is_never_imported() -> None:
    assert "parcel_desk" not in sys.modules
