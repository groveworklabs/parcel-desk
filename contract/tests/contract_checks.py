"""The seven checks of the schema test, as ADR-0001 lists them.

Each check returns a list of problems, empty when its input passes, so that a
test can run it both on the real contract and on a deliberately broken input.
This module needs only the standard library and jsonschema. It never imports
the application.
"""

import copy
import json
import re
from collections.abc import Iterator
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator
from jsonschema.exceptions import SchemaError

CONTRACT = Path(__file__).resolve().parent.parent
RESERVED = "x-unknown-"
DIGEST = "^sha256:[0-9a-f]{64}$"
UTC_TIME = "^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z$"
UNKNOWN_PROPERTY = "x_unknown_property_added_by_the_schema_test"
# Applicators whose result is negated or only selects a branch: a property
# they mention is not read, so strict reading leaves them alone.
CONDITIONS = {"if", "not"}

Location = tuple[str | int, ...]
FieldPath = tuple[str, ...]


def load(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def where(location: Location) -> str:
    return "/".join(map(str, location)) or "(top level)"


def walk(document: Any) -> Iterator[Any]:
    """Every value in a JSON document, the document included, at any depth."""
    yield document
    if isinstance(document, dict):
        document = list(document.values())
    if isinstance(document, list):
        for child in document:
            yield from walk(child)


def listed_values(node: dict[str, Any]) -> list[Any]:
    """The values a subschema lists, through enum or const."""
    return [*node.get("enum", []), *([node["const"]] if "const" in node else [])]


def resolve(schema: Any, root: Any) -> Any:
    """Follow a local reference such as {"$ref": "#/$defs/digest"}."""
    while isinstance(schema, dict) and str(schema.get("$ref", "")).startswith("#/"):
        target = root
        for part in schema["$ref"][2:].split("/"):
            target = target[part]
        schema = target
    return schema


def declarations(
    schema: Any, root: Any = None, prefix: FieldPath = ()
) -> Iterator[tuple[FieldPath, Any]]:
    """Each declared property path, at every depth, with its subschema.

    An array's items add "[]" to the path, so `previews[].preview_id` is
    ("previews", "[]", "preview_id").
    """
    root = schema if root is None else root
    node = resolve(schema, root)
    if not isinstance(node, dict):
        return
    for name, subschema in node.get("properties", {}).items():
        path = (*prefix, name)
        yield path, resolve(subschema, root)
        yield from declarations(subschema, root, path)
    if "items" in node:
        yield from declarations(node["items"], root, (*prefix, "[]"))
    for key in ("allOf", "anyOf", "oneOf"):
        for subschema in node.get(key, []):
            yield from declarations(subschema, root, prefix)
    for key in ("then", "else"):
        if key in node:
            yield from declarations(node[key], root, prefix)


def entries(document: Any, prefix: FieldPath = ()) -> Iterator[tuple[FieldPath, Any]]:
    """Each property in a document with its value, on the same paths."""
    if isinstance(document, dict):
        for name, value in document.items():
            yield (*prefix, name), value
            yield from entries(value, (*prefix, name))
    elif isinstance(document, list):
        for item in document:
            yield from entries(item, (*prefix, "[]"))


def strict(schema: Any) -> Any:
    """The schema with unevaluatedProperties false on every object subschema."""
    if isinstance(schema, list):
        return [strict(item) for item in schema]
    if not isinstance(schema, dict):
        return schema
    result = {
        key: value if key in CONDITIONS else strict(value)
        for key, value in schema.items()
    }
    if "properties" in schema:
        result["unevaluatedProperties"] = False
    return result


def errors(schema: Any, document: Any) -> list[str]:
    return [
        f"{where(tuple(error.absolute_path))}: {error.message}"
        for error in Draft202012Validator(schema).iter_errors(document)
    ]


def schema_problems(schema: Any) -> list[str]:
    """Check 1: valid against the 2020-12 metaschema, listing no reserved value."""
    try:
        Draft202012Validator.check_schema(schema)
        problems = []
    except SchemaError as error:
        problems = [f"not a valid 2020-12 schema: {error.message}"]
    return problems + [
        f"lists the reserved value {value!r}"
        for node in walk(schema)
        if isinstance(node, dict)
        for value in listed_values(node)
        if isinstance(value, str) and value.startswith(RESERVED)
    ]


def accepted_problems(schema: Any, example: Any) -> list[str]:
    """Check 2: valid as published, and when read strictly."""
    return [f"as published, {problem}" for problem in errors(schema, example)] + [
        f"read strictly, {problem}" for problem in errors(strict(schema), example)
    ]


def objects(document: Any, location: Location = ()) -> Iterator[Location]:
    """The location of every object in a document, the document included."""
    if isinstance(document, dict):
        yield location
        for name, value in document.items():
            yield from objects(value, (*location, name))
    elif isinstance(document, list):
        for index, item in enumerate(document):
            yield from objects(item, (*location, index))


def unknown_property_problems(schema: Any, example: Any) -> list[str]:
    """Check 3: still valid with an unknown property added at each object level."""
    problems = []
    for location in objects(example):
        variant = copy.deepcopy(example)
        target = variant
        for step in location:
            target = target[step]
        target[UNKNOWN_PROPERTY] = True
        if not Draft202012Validator(schema).is_valid(variant):
            problems.append(f"an unknown property at {where(location)} is refused")
    return problems


def coverage_problems(schema: Any, accepted: list[Any]) -> list[str]:
    """Check 4: every declared path and listed value is in an accepted example."""
    present = {
        (path, json.dumps(value)) for e in accepted for path, value in entries(e)
    }
    paths = {path for path, _ in present}
    problems = []
    for path, subschema in declarations(schema):
        if path not in paths:
            problems.append(f"no accepted example has {'.'.join(path)}")
        problems += [
            f"no accepted example has {'.'.join(path)} = {value!r}"
            for value in listed_values(subschema)
            if (path, json.dumps(value)) not in present
        ]
    return problems


def deny_problems(schema: Any, example: Any) -> list[str]:
    """Check 5: a deny example is invalid and carries a reserved unknown value."""
    problems = []
    if Draft202012Validator(schema).is_valid(example):
        problems.append("the deny example validates")
    if not any(
        isinstance(value, str) and value.startswith(RESERVED) for value in walk(example)
    ):
        problems.append("the deny example carries no reserved unknown value")
    return problems


def expected_pattern(name: str) -> str | None:
    """The pattern a field's name commits it to: a digest or a UTC time."""
    if name.endswith("_digest"):
        return DIGEST
    if name == "at" or name.endswith("_at"):
        return UTC_TIME
    return None


def pattern_problems(schema: Any, examples: list[Any]) -> list[str]:
    """Check 6: digests and timestamps declared and written in their one form."""
    problems = [
        "uses format, which a validator may silently skip; use a pattern"
        for node in walk(schema)
        if isinstance(node, dict) and "format" in node
    ]
    for path, subschema in declarations(schema):
        expected = expected_pattern(path[-1])
        if expected and subschema.get("pattern") != expected:
            problems.append(f"{'.'.join(path)} is not checked by {expected}")
    for example in examples:
        for path, value in entries(example):
            # Any value written as a digest is held to the digest pattern too.
            looks_like_digest = isinstance(value, str) and value.startswith("sha256:")
            expected = DIGEST if looks_like_digest else expected_pattern(path[-1])
            if expected and not (isinstance(value, str) and re.search(expected, value)):
                problems.append(
                    f"{'.'.join(path)} = {value!r} does not match {expected}"
                )
    return problems


def cases_problems(cases: Any, contract: Path) -> list[str]:
    """Check 7: cases.json lists every example exactly once, with its outcome."""
    if not isinstance(cases, dict) or not isinstance(cases.get("cases"), list):
        return ["cases.json is not an object with a list of cases"]
    on_disk = {
        path.relative_to(contract).as_posix()
        for path in contract.glob("messages/*/v*/examples/*/*.json")
    }
    problems = []
    listed: list[str] = []
    for case in cases["cases"]:
        example = case.get("example") if isinstance(case, dict) else None
        if not isinstance(example, str):
            problems.append(f"{case!r} names no example")
            continue
        outcome = case.get("outcome")
        listed.append(example)
        if outcome not in ("accept", "deny"):
            problems.append(f"{example}: outcome {outcome!r} is not accept or deny")
        elif example in on_disk and Path(example).parent.name != outcome:
            problems.append(f"{example}: outcome {outcome} disagrees with its folder")
    problems += [
        f"{e} is listed more than once"
        for e in sorted(set(listed))
        if listed.count(e) > 1
    ]
    problems += [f"{e} is not listed" for e in sorted(on_disk - set(listed))]
    problems += [
        f"{e} is listed but does not exist" for e in sorted(set(listed) - on_disk)
    ]
    return problems
