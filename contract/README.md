# Contract

The five message schemas with their accepted and deny examples, `cases.json`, the glossary, the seed file and the schema test, as [`docs/PRODUCT.md`](../docs/PRODUCT.md) describes. The `v0.1.0` sub-issues #7 to #12 write them, by hand; nothing here is generated.

Consumers will run the schema test against their pinned copy, with only pytest and `jsonschema` installed: `python -m pytest <pinned copy>/contract/tests`.
