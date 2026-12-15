# ADR-0001: A standard-library Python application on SQLite, beside a JSON Schema contract

- **Status:** Proposed
- **Date:** 2026-12-14
- **Decision makers:** `edward-sf` (owner)

## Context

Parcel Desk holds everything the Grovework Labs projects must share:

- the Python sample application that coding agents edit, with the nickname fixture;
- the JSON Schemas and examples for the five messages that cross project boundaries;
- the glossary and the seed file.

Every other project pins a tag of it and checks itself against it.

### What the brief proposed

The brief's stack table proposed:

| Layer | Proposal |
| :--- | :--- |
| Application | Python and pytest, "fixed by the trio" |
| Check reports | "JUnit XML from each named check, in one pinned flavor", because Latticevine's verifier reads it |
| Storage | "A file-based SQL database with one migration", because the nickname plan needs a storage step and the fixture must run with no service; "open for the first session" |
| Messages | JSON Schema 2020-12 with example files |
| Seed and glossary | Plain JSON and Markdown |
| Distribution | Git tags, pinned by tag or commit; no registry and no package |
| Verification | One schema test and the fixture's own checks in CI |

It also asked that the application be kept apart from the contract files, "so that the checkout an agent edits contains only the application", and left the layout to this session.

### Constraints

**Fixed by the owner:**

- The repository `groveworklabs/parcel-desk` is public, MIT-licensed, and holds both the application and the contract.
- The application is Python, checked with pytest.
- Five messages:
  - Briarhedge decides the checker response and the preview request with its answers;
  - Twinseed decides the preview listing, the attempt record and the governance case.
- Readers ignore unknown fields and never treat an unknown value as permission.
- Each message carries a version marker that changes only on an incompatible change, and digests are written `sha256:<hex>`.
- Every other project pins a tag; this repository depends on none of them.
- Twinseed's task patches, acceptance tests and reference solutions never live here.
- Everything runs from a clone with no service, account or model, on synthetic data.
- The owner's open-items list left JSON Schema 2020-12, a JSON seed, a Markdown glossary and distribution by git tag out, so they are treated as fixed. The owner confirmed this assumption in the Stage 1 playback.

**Open, settled here:**

- the storage engine;
- the repository layout;
- the JUnit XML flavor;
- how a consumer runs the schema test, and the validator and Python version behind it.

Week estimates are settled in the roadmap.

### Peers reviewed

Each peer holds a shared contract or fixture set that other people's code is checked against.

| Peer | Link | Stack | What it tells us |
| :--- | :--- | :--- | :--- |
| JSON Schema Test Suite | [json-schema-org/JSON-Schema-Test-Suite](https://github.com/json-schema-org/JSON-Schema-Test-Suite/blob/main/README.md) | Plain JSON test files; a Python sanity check run with tox and `jsonschema`; no package | Fixtures that "should require only a JSON parser", pinned by consumers as a git submodule or subtree, with stated invariants. |
| in-toto Attestation Framework | [in-toto/attestation spec v1](https://github.com/in-toto/attestation/blob/main/spec/v1/README.md) | Markdown spec, protobuf definitions, bindings for Go, Python, Rust and Java | Must-ignore bounded by the monotonic principle; the major version in the type; "Your predicate is yours" for ownership; bindings cost a weekly regeneration job. |
| OCI Distribution Spec | [conformance README](https://github.com/opencontainers/distribution-spec/blob/main/conformance/README.md) | Go conformance test run with `go run`, Docker or a GitHub Action; writes `junit.xml` | Consumers run one conformance test in their own CI; extra fields are pushed on purpose; digests are `algorithm:encoded`, with `sha256` as 64 lowercase hex characters. |
| SWE-bench | [datasets guide](https://github.com/SWE-bench/SWE-bench/blob/main/docs/guides/datasets.md) | Python harness, layered Docker images, uv and pytest in CI | Base commit, gold patch and test patch are kept apart; "The tests are not shown to the agent"; the gold patch is run through the same harness; 61.1% of sampled tests could reject valid solutions. |
| RealWorld | [specs/api README](https://github.com/realworld-apps/realworld/blob/main/specs/api/README.md) | OpenAPI file, Hurl tests as the source of truth, a generated Bruno collection checked in CI | One app across 150+ implementations; three hand-kept copies of the spec drifted (#626); consumers could not tell when the spec changed (#905); a shared test rejected valid timestamps (#832). |

### Problems found in the brief's proposal

1. **Validating every example does not catch a renamed field.**
   - The must-ignore rule needs open schemas, and in an open schema a renamed optional field just becomes an ignored unknown property.
   - So "one schema test validates every example" passes a rename unless the test also validates the examples released under the same marker with undeclared properties rejected.
   - in-toto states the rule this enforces: an older message stays correct under any newer minor version.
2. **"Keep the application apart" needs a mechanism.** A subdirectory alone does not do it, because a clone carries the whole repository. `git archive` exports one directory of a tag ([git-archive](https://git-scm.com/docs/git-archive)), which gives an agent the application and nothing else.
3. **The fixture's checks cannot sit in the agent's checkout.** SWE-bench keeps tests away from the agent and runs the gold patch through the same harness. If the nickname checks lived inside the application, an agent could read or edit what grades it.
4. **`format` is not a check in 2020-12.**
   - Format is annotation-only by default in 2020-12, as the [test suite](https://github.com/json-schema-org/JSON-Schema-Test-Suite/blob/main/validation/README.md) and [python-jsonschema](https://python-jsonschema.readthedocs.io/en/stable/validate/) both say.
   - So the `sha256:<hex>` rule must be a `pattern`, not a `format`.
   - Timestamps need a format checker switched on in the schema test.

No problem was found with Python and pytest, JSON Schema 2020-12, or distribution by git tag. The peers support each.

## Decision

The stack by component:

- **Python 3.12 or later, tested on 3.12 and 3.15.** The owner fixed Python. 3.12 is the oldest version still supported through the trio's `v1.0.0` horizon (security fixes until 2028-10), and 3.15 is the newest ([Python versions](https://devguide.python.org/versions/)).
- **The application uses the standard library, plus `tzdata` as its only runtime dependency.**
  - `zoneinfo` handles each location's time zone. It recommends declaring `tzdata` "for projects targeting cross-platform compatibility" ([zoneinfo](https://docs.python.org/3/library/zoneinfo.html)).
  - No web framework, ORM or other runtime dependency: an agent's checkout stays small, and RealWorld asks that a newcomer grasp an implementation's architecture in about ten minutes.
- **The order API is the application's Python interface, plus a command line that prints JSON and receipts.**
  - No consumer named in the briefs needs HTTP for `v1.0.0`. Briarhedge's checker runs the receipt test, Latticevine runs named commands, and Twinseed runs pytest.
  - A server would add a framework and a running process to every check.
- **SQLite through the standard `sqlite3` module, one database file, numbered SQL migration files, the applied number kept in `PRAGMA user_version`.**
  - SQLite "competes with fopen()" and lists demos and testing among its uses ([Appropriate Uses](https://www.sqlite.org/whentouse.html)).
  - `user_version` is an integer SQLite leaves to the application ([PRAGMA user_version](https://www.sqlite.org/pragma.html#pragma_user_version)).
  - The nickname plan's storage step is one new migration file, the brief's "one migration".
  - Nothing to run but Python (guarantee 4 runs with no service).
- **pytest in strict mode, writing JUnit XML in pytest's `xunit2` family, one report file per named check, with no `record_property` or `record_xml_attribute`.**
  - JUnit XML has no specification ([testmoapp/junitxml](https://github.com/testmoapp/junitxml)), so one producer's output is pinned.
  - `xunit2` is pytest's default since 6.1 ([pytest reference](https://docs.pytest.org/en/stable/reference/reference.html)).
  - pytest warns that the two `record_` fixtures break schema validation ([pytest output](https://docs.pytest.org/en/stable/how-to/output.html)).
  - Latticevine's Rust reader then reads one known shape instead of scraping console output, as SWE-bench's log parsers do.
- **Messages in JSON Schema 2020-12, validated with `jsonschema`'s `Draft202012Validator`.**
  - Schemas are open: no published schema sets `additionalProperties` or `unevaluatedProperties` to `false` (guarantee 2).
  - Digests are a `pattern` of `^sha256:[0-9a-f]{64}$` (guarantee 3, OCI's rule).
  - Field names are snake_case, matching the Python and Rust readers. Each message's version marker is a required string of the form `<message>/v<major>`, fixed by `const` in its schema.
- **The schema test is one pytest suite in `contract/`, which any repository runs against its pinned copy with one documented command.** It checks:
  1. every schema against the 2020-12 metaschema;
  2. every accepted example against its schema, as published and read strictly (guarantee 1);
  3. every deny example as invalid;
  4. every digest's form;
  5. the seeded receipt against the example (guarantee 6).

  All three trio repositories already run Python and pytest, so this adds no tooling there. The examples stay plain JSON, so other readers can load them with only a parser, as the JSON Schema Test Suite intends.
- **Released examples are append-only.** This repository's CI compares each pull request with the previous tag and fails if an example released under a marker was changed or removed. A schema-only rename then fails in every consumer (guarantee 1), and a rename that also edits old examples fails here.
- **Layout: `app/`, `contract/` and `fixtures/nickname/` at the top level.**
  - An agent's checkout is `git archive <tag>:app`.
  - A layout check fails if `app/` holds any schema, example, glossary, seed, fixture plan, check or reference patch (guarantee 5).
  - `app/` has its own project file, so the export is complete on its own.
- **The fixture keeps its plan, three checks and reference patch outside `app/`.**
  - The plan is prose naming each step's check command; Latticevine converts it to its own plan format.
  - The fixture gate exports the application, runs each check expecting a failure, applies the reference patch, and runs each again expecting a pass (guarantee 4), as SWE-bench runs its gold patches.
- **uv manages dependencies with one lock file for the repository.** The CI gates are ruff (format and lint), mypy in strict mode, pytest strict, `uv lock --check` and `pip-audit`, as in-toto's and SWE-bench's CI do. The tools arrive with the scaffold sub-issue of `v0.1.0`, not before.
- **Releases are annotated git tags, `vMAJOR.MINOR.PATCH`, with a change log entry naming each affected message.** There is no package and no publish step.

**This decision rules out:**

- any runtime dependency in the application besides `tzdata`;
- a web framework, an HTTP server, an ORM or a migration framework;
- any service, container, network access or model needed to run the application or its tests;
- any dependency on a Grovework Labs project;
- a package, registry or publish step for any language;
- a published message schema that rejects unknown properties;
- any contract or fixture file under `app/`;
- Twinseed's task material;
- real personal data.

## Alternatives considered

- **The brief's proposal as written:** adopted, with the open parts settled.
  - The "file-based SQL database" is SQLite, the only SQL engine in Python's standard library.
  - The "one pinned flavor" of JUnit XML is pytest's `xunit2`.
  - JSON Schema 2020-12 is still the current version ([JSON Schema](https://json-schema.org/specification)).
  - Distribution by git tag is how the JSON Schema Test Suite is consumed.
  - The one change is to "one schema test validates every example": validation alone misses a rename, so the test also reads released examples strictly.
- **DuckDB as the file-based SQL database:** not chosen. It is a third-party dependency in every agent's checkout, and it is built for analytical queries, not a shop's transactions.
- **SQLAlchemy and Alembic** (Briarhedge's own stack): not chosen. They add two dependencies, and they hide the plain SQL migration that the nickname plan's storage step is meant to exercise.
- **JSON files as storage:** not chosen. The brief asks for SQL with a migration, and Twinseed's tasks need a realistic storage step.
- **An HTTP API with a web framework:** not chosen for `v1.0.0`. No consumer needs it, and it adds a dependency and a server process to every check. Revisit if a trio demo needs HTTP.
- **The application at the repository root, with the contract marked `export-ignore`:** not chosen. `export-ignore` affects archives only, so a clone of the repository would still put the contract in an agent's checkout.
- **An app-only tag per release, made with `git commit-tree` from `app/`:** deferred. It would give consumers a cloneable application with no other files, at the cost of a release step. Adopt it if a consumer needs history in the agent's checkout.
- **Two repositories, one for the application and one for the contract:** ruled out by the owner's decision for now. The brief keeps it as an open question if release cadences diverge.
- **Leaving the runner to each consumer,** as the JSON Schema Test Suite does: not chosen as the only route. The trio all run Python, so one shared runner removes three copies of the same test. The plain-JSON examples still allow a consumer's own runner.
- **Per-language packages or bindings,** as in-toto has: excluded by the owner's non-goal. in-toto's weekly regeneration job shows their cost.
- **A schema-diff or breaking-change tool:** not needed. Strict validation of released examples, with examples append-only, catches renames, removals and new required fields with no tool beyond the validator.
- **Reading test results from console output,** as SWE-bench's log parsers do: not chosen. Its parsers carry per-repository quirks that a pinned XML flavor avoids.
- **Python 3.11 as the minimum:** not chosen. Its security support ends in 2027-10, which may fall before the trio's `v1.0.0`.

## Consequences

The decision gives one pinned, self-checking contract and an application an agent can be handed whole, at the price of a few rules that reviewers must keep.

### Positive

- The exported application needs Python and one data package to run, so every trio repository and every agent environment can run it from a clone.
- One schema test runs in four places, this repository and the three trio repositories, and fails in each on the same rename.
- The fixture's checks and reference patch cannot leak into an agent's checkout.
- Each guarantee in `docs/PRODUCT.md` has a check in this repository's CI:
  - 1 and 2: the schema test and the append-only check;
  - 3: digest patterns and recomputation;
  - 4: the fixture gate;
  - 5: the layout check;
  - 6: the seeded receipt test.

### Trade-offs

- **The schema test needs Python 3.12 or later, pytest and `jsonschema` in each consumer.** Mitigation: all three trio repositories run Python and pytest already, and the examples stay plain JSON for other readers.
- **An exported application has no git history.** Mitigation: Twinseed already builds a starting commit from the pinned tag, and Latticevine can commit the export as its base. App-only tags are the fallback.
- **A change of meaning with no change of shape passes every check.** Mitigation:
  - the pull request template asks whether a message's meaning changed;
  - the change log names each affected message;
  - a changed meaning needs a new marker, as in-toto requires.
- **`zoneinfo` reads the system time zone database before `tzdata`.** Two machines could in principle render a receipt differently. Mitigation:
  - the seed uses zones whose rules have been stable for years;
  - the receipt test runs on both Python versions in CI.

  Revisit if a receipt differs between machines.
- **The SQLite library Python links against varies by platform.** Mitigation: migrations use long-standing SQL only, and CI runs on the oldest and newest supported Python.
- **One repository carries two release cadences.** Revisit, as the brief says, if application releases force contract pins to move without a contract change.
- **Research coverage:** every source was opened. RealWorld's documentation page for tests returned no readable text, so its test arrangement comes from its repository files. This leaves nothing uncertain.

## Review notes

The challenge pass has not run yet. It runs before Gate 1.
