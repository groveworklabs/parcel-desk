"""Each check of the schema test, shown failing on a deliberately broken input."""

import json
from pathlib import Path
from typing import Any

from contract_checks import (
    CONTRACT,
    UNKNOWN_PROPERTY,
    accepted_problems,
    cases_problems,
    coverage_problems,
    deny_problems,
    load,
    pattern_problems,
    schema_problems,
    strict,
    unknown_property_problems,
)

DIGEST = "sha256:" + "0" * 64

# A small open schema in the contract's style, with an object nested in an
# array, a listed value, a digest and a time.
SCHEMA: dict[str, Any] = {
    "$schema": "https://json-schema.org/draft/2020-12/schema",
    "type": "object",
    "required": ["message", "verdict"],
    "properties": {
        "message": {"const": "sample/v1"},
        "verdict": {"enum": ["pass", "fail"]},
        "patch_digest": {"$ref": "#/$defs/digest"},
        "events": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {"at": {"$ref": "#/$defs/utc_time"}},
            },
        },
    },
    "$defs": {
        "digest": {"type": "string", "pattern": "^sha256:[0-9a-f]{64}$"},
        "utc_time": {
            "type": "string",
            "pattern": "^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z$",
        },
    },
}
PASS = {
    "message": "sample/v1",
    "verdict": "pass",
    "patch_digest": DIGEST,
    "events": [{"at": "2026-12-15T10:00:00Z"}],
}
FAIL = {**PASS, "verdict": "fail"}


def changed(document: Any, **values: Any) -> Any:
    return {**json.loads(json.dumps(document)), **values}


def test_the_sample_passes_every_check() -> None:
    assert schema_problems(SCHEMA) == []
    assert accepted_problems(SCHEMA, PASS) == []
    assert unknown_property_problems(SCHEMA, PASS) == []
    assert coverage_problems(SCHEMA, [PASS, FAIL]) == []
    assert pattern_problems(SCHEMA, [PASS, FAIL]) == []


def test_1_refuses_an_invalid_schema_and_a_listed_reserved_value() -> None:
    assert schema_problems({"type": "bogus"})
    listed = changed(SCHEMA)
    listed["properties"]["verdict"] = {"enum": ["pass", "x-unknown-verdict"]}

    assert schema_problems(listed) == ["lists the reserved value 'x-unknown-verdict'"]


def test_2_strict_reading_catches_a_renamed_field_that_open_reading_ignores() -> None:
    # An optional field renamed: an open reader just ignores the new name.
    renamed = changed(PASS, patch_hash=DIGEST)
    del renamed["patch_digest"]

    assert accepted_problems(SCHEMA, renamed) == [
        "read strictly, (top level): Unevaluated properties are not allowed"
        " ('patch_hash' was unexpected)"
    ]


def test_2_strict_reading_reaches_objects_inside_arrays_and_keeps_conditions() -> None:
    nested = changed(PASS, events=[{"at": "2026-12-15T10:00:00Z", "a_t": "x"}])
    assert any("events/0" in problem for problem in accepted_problems(SCHEMA, nested))

    conditional = {
        **SCHEMA,
        "if": {"properties": {"verdict": {"const": "pass"}}},
        "then": {"required": ["patch_digest"]},
    }
    strict_schema = strict(conditional)
    assert "unevaluatedProperties" not in strict_schema["if"]
    without_digest = changed(PASS)
    del without_digest["patch_digest"]
    assert accepted_problems(conditional, without_digest)
    assert accepted_problems(conditional, PASS) == []


def test_3_reports_a_closed_object_at_any_level() -> None:
    closed = changed(SCHEMA)
    closed["properties"]["events"]["items"]["additionalProperties"] = False

    assert unknown_property_problems(closed, PASS) == [
        "an unknown property at events/0 is refused"
    ]
    assert UNKNOWN_PROPERTY not in json.dumps(PASS)


def test_4_reports_a_declared_path_and_a_listed_value_no_example_has() -> None:
    without_events = changed(PASS)
    del without_events["events"]

    assert coverage_problems(SCHEMA, [without_events]) == [
        "no accepted example has verdict = 'fail'",
        "no accepted example has events",
        "no accepted example has events.[].at",
    ]


def test_5_reports_a_deny_example_that_validates_or_lacks_a_reserved_value() -> None:
    assert deny_problems(SCHEMA, changed(PASS, verdict="x-unknown-verdict")) == []
    hidden = changed(PASS, note="x-unknown-verdict")

    assert deny_problems(SCHEMA, hidden) == ["the deny example validates"]
    assert deny_problems(SCHEMA, changed(PASS, verdict="maybe")) == [
        "the deny example carries no reserved unknown value"
    ]


def test_6_reports_loose_patterns_format_and_badly_written_values() -> None:
    loose = changed(SCHEMA)
    loose["$defs"]["digest"] = {"type": "string", "format": "sha256"}
    upper = changed(PASS, patch_digest="sha256:" + "A" * 64)
    offset = changed(PASS, events=[{"at": "2026-12-15T10:00:00+00:00"}])
    stray = changed(PASS, note="sha256:abc")

    assert pattern_problems(loose, [PASS]) == [
        "uses format, which a validator may silently skip; use a pattern",
        "patch_digest is not checked by ^sha256:[0-9a-f]{64}$",
    ]
    problems = pattern_problems(SCHEMA, [upper, offset, stray])
    assert [problem.split(" = ")[0] for problem in problems] == [
        "patch_digest",
        "events.[].at",
        "note",
    ]


def test_7_reports_missing_repeated_unknown_and_misfiled_cases() -> None:
    cases = load(CONTRACT / "cases.json")
    first, second, *rest = cases["cases"]
    broken = {
        "cases": [
            first,
            first,
            {**second, "outcome": "deny"},
            {"example": "messages/none/v1/examples/accept/x.json", "outcome": "accept"},
            {"outcome": "accept"},
            *rest[1:],
        ]
    }

    problems = cases_problems(broken, CONTRACT)

    assert f"{first['example']} is listed more than once" in problems
    assert f"{second['example']}: outcome deny disagrees with its folder" in problems
    assert f"{rest[0]['example']} is not listed" in problems
    assert "messages/none/v1/examples/accept/x.json is listed but does not exist" in (
        problems
    )
    assert "{'outcome': 'accept'} names no example" in problems
    assert cases_problems([], CONTRACT) == [
        "cases.json is not an object with a list of cases"
    ]


def test_the_checks_read_this_copy_of_the_contract() -> None:
    assert CONTRACT == Path(__file__).resolve().parent.parent
