# Contract

The five message schemas with their accepted and deny examples, `cases.json`, the glossary, the seed file and the schema test, as [`docs/PRODUCT.md`](../docs/PRODUCT.md) describes. Everything here is written by hand; nothing is generated.

- `messages/<message>/v<major>/`: each message's `schema.json`, with examples under `examples/accept/` and `examples/deny/`.
- `cases.json`: every example with the outcome a reader must give it, accept or deny. Feed it to your own reader, adding an unknown property at each object level of every accept case.
- `glossary.md` and `seed/`: the one description of the shop, and the seed file with its schema.
- `tests/`: the schema test. Run it against your pinned copy with only pytest and `jsonschema` installed; [`docs/CONFORMANCE.md`](../docs/CONFORMANCE.md) gives the versions and the whole procedure:

  ```bash
  python -m pytest <pinned copy>/contract/tests
  ```
