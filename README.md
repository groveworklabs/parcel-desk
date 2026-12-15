# Parcel Desk

The shared sample shop and message contract for the Grovework Labs projects.

> **Status:** `v0.1.0`, the first release, for Latticevine, Briarhedge and Twinseed to pin. Everything below is available except the dated pricing table, which comes in `v0.2.0`. Messages may still be revised before `v1.0.0`; [the change log](CHANGELOG.md) names every change, and [the conformance instructions](docs/CONFORMANCE.md) say how to pin a release and check yourself against it.

## Why Parcel Desk?

Grovework Labs builds open-source harnesses for coding agents. Latticevine runs the agent's workflow, Briarhedge decides what the agent may do, and Twinseed grades what it did. All three work on the same fictional pickup shop, and they pass messages to each other about it: a checker's verdict, a request to preview a receipt, a listing of the previews written, a graded attempt.

If each project kept its own copy of the shop and of those messages, the copies would drift. A field renamed in one repository would become a silent mismatch in another, and a duplicate preview could mean one thing to the writer that refuses it and another to the grader that counts it. Parcel Desk is the one copy. Every project pins a tag of this repository and checks its own conformance against it in its own CI.

## Architecture

```mermaid
flowchart LR
    subgraph tag["parcel-desk at a tag"]
        App["app/<br>Parcel Desk application"]
        Contract["contract/<br>schemas, examples, cases file,<br>glossary, seed, schema test"]
        Fixture["fixtures/nickname/<br>plan, checks, reference patch"]
    end
    Fixture -- "runs its checks against" --> App
    App -- "git archive &lt;tag&gt;:app" --> Agent["An agent's checkout"]
    Contract -- "pinned tag" --> Trio["Latticevine, Briarhedge and Twinseed CI"]
```

The repository holds three parts side by side:

- **The application** is the only part an agent ever receives: a harness exports `app/` from a pinned tag.
- **The fixture's checks** run against that export from outside it, so an agent never sees what grades it.
- **The contract** is what the other projects pin and test their own readers against.

The data model and the six guarantees are in [the product specification](docs/PRODUCT.md).

## Core capabilities (`v1.0.0` scope)

`v0.1.0` provides all of these except the pricing table.

- **Sample application:** a small Python pickup shop with orders, pickup locations in their own time zones, collection, receipts and returns, on a single SQLite file. It runs from a clone with no service.
- **Nickname fixture:** a three-step plan to add a collection nickname, one check per step, and a reference patch. The checks fail on the base application and pass with the patch, as `make fixture-gate` shows.
- **Five shared messages:** a JSON Schema and examples for each of:
  - the checker response;
  - the preview request;
  - the preview listing;
  - the attempt record;
  - the governance case.

  Briarhedge and Twinseed decide their shapes; this repository records them.
- **Schema test and cases file:** consumers run one command against their pinned copy, and feed every example, with its expected accept or deny, to their own reader. A field renamed without a new version marker fails the test.
- **Glossary and seed file:** one description of the shop and one JSON file of locations and orders, for every sample application to check against.
- **Dated pricing table** (from `v0.2.0`), a change log naming each affected message, and conformance instructions.

## Tech stack

The stack is decided in [ADR-0001](docs/adr/0001-stdlib-python-sqlite-app-beside-json-schema-contract.md):

- Python 3.12 or later, with only the standard library and `tzdata`;
- SQLite through `sqlite3`, with numbered SQL migrations;
- pytest writing JUnit XML in the `xunit2` family;
- JSON Schema 2020-12, validated with `jsonschema`;
- uv for dependencies;
- distribution as git tags, with no package.

## Documentation

- [Product specification](docs/PRODUCT.md)
- [Roadmap to `v1.0.0`](docs/ROADMAP.md)
- [Stack decision (ADR-0001)](docs/adr/0001-stdlib-python-sqlite-app-beside-json-schema-contract.md)
- [Agent guide](AGENTS.md)
- [Conformance instructions](docs/CONFORMANCE.md) and [change log](CHANGELOG.md)
- [Contributing](CONTRIBUTING.md) and [security policy](SECURITY.md)

## License

MIT. See [LICENSE](LICENSE).
