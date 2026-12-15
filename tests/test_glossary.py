"""The glossary defines every table, column, seed field and message name, once."""

import json
import re
import sqlite3
from contextlib import closing
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GLOSSARY = ROOT / "contract" / "glossary.md"
MIGRATIONS = ROOT / "app" / "src" / "parcel_desk" / "migrations"
SCHEMAS = [
    ROOT / "contract" / "seed" / "seed.schema.json",
    *sorted((ROOT / "contract" / "messages").glob("*/v*/schema.json")),
]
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


def schema_terms(schema: object) -> set[str]:
    """Every property name and listed value a JSON Schema declares, at any depth."""
    if isinstance(schema, list):
        return set().union(*map(schema_terms, schema))
    if not isinstance(schema, dict):
        return set()
    names = set(schema.get("properties", {}))
    names.update(value for value in schema.get("enum", []) if isinstance(value, str))
    return names.union(*map(schema_terms, schema.values()))


def test_schema_terms_finds_nested_fields_and_listed_values() -> None:
    schema = {
        "properties": {"orders": {"items": {"$ref": "#/$defs/order"}}},
        "$defs": {
            "order": {"properties": {"order_id": {}, "status": {"enum": ["ready"]}}}
        },
    }

    assert schema_terms(schema) == {"orders", "order_id", "status", "ready"}


def test_defined_terms_reads_the_first_cell_of_each_row() -> None:
    markdown = (
        "| Term | Meaning |\n| :--- | :--- |\n"
        "| `orders` | The orders. |\n| Trace ID | For inspection. |\n"
        "Prose that mentions `returns` defines nothing.\n"
    )

    assert defined_terms(markdown) == ["orders", "trace id"]


def test_every_table_column_field_value_and_message_name_is_defined() -> None:
    terms = set(defined_terms(GLOSSARY.read_text(encoding="utf-8")))
    names = database_names()
    fields = set().union(*(schema_terms(json.loads(s.read_bytes())) for s in SCHEMAS))

    assert {"locations", "orders", "collections", "returns"} <= names
    assert {"collected_at", "verdict", "inconclusive", "decision"} <= fields
    assert sorted((names | fields | MESSAGES) - terms) == []


def test_each_term_is_defined_once() -> None:
    terms = defined_terms(GLOSSARY.read_text(encoding="utf-8"))

    assert sorted({term for term in terms if terms.count(term) > 1}) == []
