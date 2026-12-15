"""The seed file validates against its schema.

Part of the schema test: it needs only pytest and jsonschema, and never
imports the application.
"""

import json
from pathlib import Path
from typing import Any

import pytest
from jsonschema import Draft202012Validator

SEED = Path(__file__).resolve().parent.parent / "seed"


def load(name: str) -> Any:
    return json.loads((SEED / name).read_text(encoding="utf-8"))


def test_the_seed_schema_is_valid_2020_12() -> None:
    Draft202012Validator.check_schema(load("seed.schema.json"))


def test_the_seed_file_validates_against_its_schema() -> None:
    Draft202012Validator(load("seed.schema.json")).validate(load("seed.json"))


@pytest.mark.parametrize(
    ("change", "value"),
    [
        ("placed_at", "2026-03-27T16:45:00+00:00"),
        ("placed_at", "2026-03-27 16:45:00Z"),
        ("status", "x-unknown-status"),
        ("ready_at", None),
    ],
)
def test_a_broken_seed_order_is_invalid(change: str, value: str | None) -> None:
    seed = load("seed.json")
    order = seed["orders"][0]
    if value is None:
        del order[change]
    else:
        order[change] = value

    assert not Draft202012Validator(load("seed.schema.json")).is_valid(seed)


def test_an_unready_order_with_a_ready_time_is_invalid() -> None:
    seed = load("seed.json")
    unready = next(order for order in seed["orders"] if order["status"] == "placed")
    unready["ready_at"] = "2026-03-28T11:00:00Z"

    assert not Draft202012Validator(load("seed.schema.json")).is_valid(seed)


def test_an_unknown_property_is_ignored() -> None:
    seed = load("seed.json")
    seed["x_added"] = 1
    seed["orders"][0]["x_added"] = 1

    assert Draft202012Validator(load("seed.schema.json")).is_valid(seed)
