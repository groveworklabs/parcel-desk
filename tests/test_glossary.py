"""The glossary defines every table, column, seed field and message name, once."""

import json
import re
import sqlite3
from contextlib import closing
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GLOSSARY = ROOT / "contract" / "glossary.md"
MIGRATIONS = ROOT / "app" / "src" / "parcel_desk" / "migrations"
SEED_SCHEMA = ROOT / "contract" / "seed" / "seed.schema.json"
MESSAGES = {
    "checker response",
    "preview request",
    "preview listing",
    "attempt record",
    "governance case",
}


def defined_terms(markdown: str) -> list[str]:
    """The first cell of each table row, without backticks, in lower case."""
    cells = re.findall(r"^\| *([^|]+?) *\|", markdown, re.MULTILINE)
    return [
        cell.strip("`").lower()
        for cell in cells
        if cell != "Term" and not set(cell) <= set(":-")
    ]


def database_names() -> set[str]:
    """Every table and column the application's migrations create."""
    # The migrations run as plain SQL, so the application is never imported.
    with closing(sqlite3.connect(":memory:")) as db:
        for migration in sorted(MIGRATIONS.glob("*.sql")):
            db.executescript(migration.read_text(encoding="utf-8"))
        tables = [
            name
            for (name,) in db.execute(
                "SELECT name FROM sqlite_schema WHERE type = 'table'"
                " AND name NOT LIKE 'sqlite_%' ORDER BY name"
            )
        ]
        columns = {
            column
            for table in tables
            for (column,) in db.execute(
                "SELECT name FROM pragma_table_info(?)", (table,)
            )
        }
    return set(tables) | columns


def declared_properties(schema: object) -> set[str]:
    """Every property name a JSON Schema declares, at any depth."""
    if isinstance(schema, list):
        return set().union(*map(declared_properties, schema))
    if not isinstance(schema, dict):
        return set()
    names = set(schema.get("properties", {}))
    return names.union(*map(declared_properties, schema.values()))


def test_declared_properties_finds_nested_and_referenced_definitions() -> None:
    schema = {
        "properties": {"orders": {"items": {"$ref": "#/$defs/order"}}},
        "$defs": {"order": {"properties": {"order_id": {}, "ready_at": {}}}},
    }

    assert declared_properties(schema) == {"orders", "order_id", "ready_at"}


def test_defined_terms_reads_the_first_cell_of_each_row() -> None:
    markdown = (
        "| Term | Meaning |\n| :--- | :--- |\n"
        "| `orders` | The orders. |\n| Trace ID | For inspection. |\n"
        "Prose that mentions `returns` defines nothing.\n"
    )

    assert defined_terms(markdown) == ["orders", "trace id"]


def test_every_table_column_seed_field_and_message_name_is_defined() -> None:
    terms = set(defined_terms(GLOSSARY.read_text(encoding="utf-8")))
    names = database_names()
    seed_fields = declared_properties(json.loads(SEED_SCHEMA.read_text("utf-8")))

    assert {"locations", "orders", "collections", "returns"} <= names
    assert {"locations", "orders", "collected_at"} <= seed_fields
    assert sorted((names | seed_fields | MESSAGES) - terms) == []


def test_each_term_is_defined_once() -> None:
    terms = defined_terms(GLOSSARY.read_text(encoding="utf-8"))

    assert sorted({term for term in terms if terms.count(term) > 1}) == []
