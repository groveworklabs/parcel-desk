"""A marker's shape only grows: invariant 1, guarantee 1.

Each schema is compared with the same marker's schema at the latest v* tag this
commit contains. Under one marker no declared property path is removed or
renamed, no property's type changes, no property becomes required and no listed
value is removed. An added optional property or listed value is growth. A
marker whose schema.json is gone was retired, as in test_released_examples.py.
"""

import copy
import json
from collections.abc import Callable, Iterator
from pathlib import Path
from typing import Any, NamedTuple

import pytest
from contract_checks import FieldPath, declarations, listed_values, load, resolve
from test_released_examples import ROOT, git, latest_release

MESSAGES = ROOT / "contract" / "messages"


class Shape(NamedTuple):
    types: dict[FieldPath, set[str]]  # every declared path, with its types
    values: dict[FieldPath, set[str]]  # what each path lists, as JSON
    required: set[FieldPath]  # whenever the object that holds it is present
    sometimes: set[FieldPath]  # only under a condition or in an alternative


def fields(schema: Any) -> Iterator[tuple[FieldPath, Any]]:
    """Each declared path with its subschema; an array's items are path.[]."""
    for path, subschema in declarations(schema):
        yield path, subschema
        if "items" in subschema:
            yield (*path, "[]"), resolve(subschema["items"], schema)


def requirements(
    schema: Any, root: Any = None, prefix: FieldPath = (), guarded: bool = False
) -> Iterator[tuple[FieldPath, bool]]:
    """Each required path, and whether a condition or an alternative guards it.

    It walks where declarations() does. `if` and `not` require nothing.
    """
    root = schema if root is None else root
    node = resolve(schema, root)
    if not isinstance(node, dict):
        return
    for name in node.get("required", []):
        yield (*prefix, name), guarded
    for name, subschema in node.get("properties", {}).items():
        yield from requirements(subschema, root, (*prefix, name), guarded)
    if "items" in node:
        yield from requirements(node["items"], root, (*prefix, "[]"), guarded)
    for subschema in node.get("allOf", []):
        yield from requirements(subschema, root, prefix, guarded)
    for key in ("anyOf", "oneOf"):
        for subschema in node.get(key, []):
            yield from requirements(subschema, root, prefix, True)
    for key in ("then", "else"):
        if key in node:
            yield from requirements(node[key], root, prefix, True)


def shape(schema: Any) -> Shape:
    result = Shape({}, {}, set(), set())
    for path, subschema in fields(schema):
        types = result.types.setdefault(path, set())
        if "type" in subschema:
            declared = subschema["type"]
            names = [declared] if isinstance(declared, str) else declared
            types.add(" or ".join(sorted(names)))
        result.values.setdefault(path, set()).update(
            json.dumps(value, sort_keys=True) for value in listed_values(subschema)
        )
    for path, guarded in requirements(schema):
        (result.sometimes if guarded else result.required).add(path)
    return result


def described(types: set[str]) -> str:
    return ", ".join(sorted(types)) or "any type"


def shape_problems(released: Any, current: Any) -> list[str]:
    """How the current schema breaks the shape released under its marker.

    A path that becomes required only under a condition it did not have before
    passes if it was already required under some other condition.
    """
    was, now = shape(released), shape(current)
    problems = []
    for path in sorted(was.types):
        name = ".".join(path)
        if path not in now.types:
            problems.append(f"{name} is no longer declared")
            continue
        if now.types[path] != was.types[path]:
            problems.append(
                f"{name} changed type from {described(was.types[path])}"
                f" to {described(now.types[path])}"
            )
        problems += [
            f"{name} no longer lists {value}"
            for value in sorted(was.values[path] - now.values[path])
        ]
    problems += [
        f"{'.'.join(path)} is now required"
        for path in sorted(now.required - was.required)
    ]
    problems += [
        f"{'.'.join(path)} is now required in some cases"
        for path in sorted(now.sometimes - was.sometimes - was.required)
    ]
    return problems


def released_schemas(tag: str) -> dict[str, Any]:
    """Each schema at the tag, by its marker's folder, such as checker_response/v1."""
    listed = git("ls-tree", "-r", "-z", "--name-only", tag, "--", "contract/messages")
    return {
        name.removeprefix("contract/messages/").removesuffix("/schema.json"): (
            json.loads(git("show", f"{tag}:{name}"))
        )
        for name in listed.decode("utf-8").split("\0")
        if name.endswith("/schema.json")
    }


def marker_problems(released: dict[str, Any], messages: Path) -> list[str]:
    problems = []
    for marker, schema in sorted(released.items()):
        current = messages / marker / "schema.json"
        if current.exists():  # otherwise its marker was retired
            problems += [
                f"{marker}: {problem}"
                for problem in shape_problems(schema, load(current))
            ]
    return problems


def test_no_marker_changes_shape_since_the_previous_tag() -> None:
    # A shallow clone has no tags, and would pass for the wrong reason.
    shallow = git("rev-parse", "--is-shallow-repository").decode().strip()
    assert shallow == "false", "this test needs the full history and its tags"

    tag = latest_release()
    released = released_schemas(tag) if tag else {}

    assert tag is None or released, f"{tag} holds no message schema"
    assert marker_problems(released, MESSAGES) == []


Edit = Callable[[Any], object]


def answer(schema: Any) -> Any:
    return schema["$defs"]["answer"]["properties"]


def rename(properties: dict[str, Any], old: str, new: str) -> None:
    properties[new] = properties.pop(old)


BREAKS: list[tuple[str, str, Edit, list[str]]] = [
    (
        "a removed property",
        "checker_response/v1",
        lambda s: s["properties"].pop("patch"),
        ["patch is no longer declared"],
    ),
    (
        "a renamed property",
        "checker_response/v1",
        lambda s: rename(s["properties"], "test_summary", "tests_summary"),
        ["test_summary is no longer declared"],
    ),
    (
        "a removed property behind a $ref",
        "preview_request/v1",
        lambda s: answer(s).pop("review_id"),
        ["answer.review_id is no longer declared"],
    ),
    (
        "a removed property of an array's items",
        "attempt_record/v1",
        lambda s: s["$defs"]["tool_event"]["properties"].pop("operation_id"),
        ["tool_events.[].operation_id is no longer declared"],
    ),
    (
        "a changed type",
        "preview_request/v1",
        lambda s: s["properties"]["project"].update(type="integer"),
        ["project changed type from string to integer"],
    ),
    (
        "a widened type",
        "preview_request/v1",
        lambda s: s["properties"]["project"].update(type=["string", "null"]),
        ["project changed type from string to null or string"],
    ),
    (
        "a changed type behind a $ref",
        "preview_request/v1",
        lambda s: s["$defs"]["utc_time"].update(type="integer"),
        ["answer.expires_at changed type from string to integer"],
    ),
    (
        "a changed type of an array's items",
        "attempt_record/v1",
        lambda s: s["$defs"]["tool_event"].update(type="string"),
        ["tool_events.[] changed type from object to string"],
    ),
    (
        "an optional property made required",
        "preview_request/v1",
        lambda s: s["required"].append("answer"),
        ["answer is now required"],
    ),
    (
        "a conditionally required property made always required",
        "governance_case/v1",
        lambda s: s["required"].append("patch_digest"),
        ["patch_digest is now required"],
    ),
    (
        "an optional property made required under a condition",
        "governance_case/v1",
        lambda s: s["allOf"][0]["then"]["required"].append("run_id"),
        ["run_id is now required in some cases"],
    ),
    (
        "a removed listed value",
        "preview_request/v1",
        lambda s: answer(s)["decision"]["enum"].remove("review"),
        ['answer.decision no longer lists "review"'],
    ),
    (
        "a changed marker constant",
        "checker_response/v1",
        lambda s: s["properties"]["message"].update(const="checker_response/v2"),
        ['message no longer lists "checker_response/v1"'],
    ),
]

GROWTH: list[tuple[str, str, Edit]] = [
    (
        "an added optional property",
        "checker_response/v1",
        lambda s: s["properties"].update(note={"type": "string"}),
    ),
    (
        "an added optional property of an array's items",
        "attempt_record/v1",
        lambda s: s["$defs"]["tool_event"]["properties"].update(
            duration_ms={"type": "integer", "minimum": 0}
        ),
    ),
    (
        "an added listed value",
        "preview_request/v1",
        lambda s: answer(s)["decision"]["enum"].append("escalate"),
    ),
]


def edited(marker: str, edit: Edit) -> tuple[Any, Any]:
    released = load(MESSAGES / marker / "schema.json")
    current = copy.deepcopy(released)
    edit(current)
    return released, current


@pytest.mark.parametrize(
    ("marker", "edit", "expected"),
    [pytest.param(m, e, x, id=name) for name, m, e, x in BREAKS],
)
def test_a_broken_shape_is_reported(
    marker: str, edit: Edit, expected: list[str]
) -> None:
    assert shape_problems(*edited(marker, edit)) == expected


@pytest.mark.parametrize(
    ("marker", "edit"), [pytest.param(m, e, id=name) for name, m, e in GROWTH]
)
def test_growth_passes(marker: str, edit: Edit) -> None:
    assert shape_problems(*edited(marker, edit)) == []


def test_a_retired_marker_is_skipped_and_a_live_one_compared(tmp_path: Path) -> None:
    (tmp_path / "sample/v1").mkdir(parents=True)
    (tmp_path / "sample/v1/schema.json").write_text(
        '{"properties": {}}', encoding="utf-8"
    )
    released = {
        "sample/v0": {"properties": {"gone": {"type": "string"}}},
        "sample/v1": {"properties": {"kept": {"type": "string"}}},
    }

    assert marker_problems(released, tmp_path) == [
        "sample/v1: kept is no longer declared"
    ]
