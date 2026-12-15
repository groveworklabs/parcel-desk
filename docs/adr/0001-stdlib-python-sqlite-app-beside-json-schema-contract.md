# ADR-0001: A standard-library Python application on SQLite, beside a JSON Schema contract

- **Status:** Proposed
- **Date:** 2026-12-14
- **Decision makers:** `edward-sf` (owner)

## Context

Parcel Desk holds everything the Grovework Labs projects must share:

- the Python sample application that coding agents edit, with the nickname fixture;
- the JSON Schemas and examples for the five messages that cross project boundaries;
- the glossary and the seed file.

Every other project pins a tag of it and checks its own conformance against it.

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
| JSON Schema Test Suite | [JSON-Schema-Test-Suite README](https://github.com/json-schema-org/JSON-Schema-Test-Suite/blob/main/README.md) | Plain JSON test files; a Python sanity check run with tox and `jsonschema`; no package | Fixtures that "should require only a JSON parser", each with an expected `valid` flag that a consumer's own runner checks; pinned by consumers as a git submodule or subtree of `main`. |
| in-toto Attestation Framework | [in-toto spec v1](https://github.com/in-toto/attestation/blob/main/spec/v1/README.md) | Markdown spec, protobuf definitions, bindings for Go, Python, Rust and Java | Must-ignore bounded by the monotonic principle; the major version in the type. "Your predicate is yours" for ownership, from its [new predicate guidelines](https://github.com/in-toto/attestation/blob/main/docs/new_predicate_guidelines.md). Bindings cost a weekly regeneration job. |
| OCI Distribution Spec | [conformance README](https://github.com/opencontainers/distribution-spec/blob/main/conformance/README.md) | Go conformance test run with `go run`, Docker or a GitHub Action; writes `junit.xml` | Consumers run one conformance test against their own implementation in their own CI. Extra fields are pushed on purpose. Digests are `algorithm:encoded`, with `sha256` as 64 lowercase hex characters. |
| SWE-bench | [datasets guide](https://github.com/SWE-bench/SWE-bench/blob/main/docs/guides/datasets.md) | Python harness, layered Docker images, uv and pytest in CI | Base commit, gold patch and test patch are kept apart. "The tests are not shown to the agent", and the gold patch runs through the same harness. In the [Verified review](https://openai.com/index/introducing-swe-bench-verified/), 61.1% of samples were flagged for tests that may reject valid solutions. |
| RealWorld | [specs/api README](https://github.com/realworld-apps/realworld/blob/main/specs/api/README.md) | OpenAPI file, Hurl tests as the source of truth, a generated Bruno collection checked in CI | One app across 150+ implementations. Three hand-kept copies of the spec drifted (#626). Consumers could not tell when the spec changed (#905). A shared test rejected valid timestamps (#832). |

### Problems found in the brief's proposal

1. **"One schema test validates every example" checks only this repository's own files.**
   - It never runs a consumer's reader, yet the `v1.0.0` gate is about readers: each must accept an example with an added unknown field and deny one with an unknown verdict.
   - The JSON Schema Test Suite and OCI show the remedy: cases with an expected outcome, run against the consumer's own implementation.
2. **Validation alone does not catch a renamed field.**
   - The must-ignore rule needs open schemas, and in an open schema a renamed optional field just becomes an ignored unknown property.
   - Catching it takes strict validation of released examples, examples that cover every declared field, and a comparison with the previous tag.
   - in-toto states the rule this enforces: an older message stays correct under any newer minor version.
3. **"Keep the application apart" needs a mechanism.** A subdirectory alone does not do it, because a clone carries the whole repository. `git archive` exports one directory of a tag ([git-archive](https://git-scm.com/docs/git-archive)).
4. **The fixture's checks cannot sit in the agent's checkout.** SWE-bench keeps tests away from the agent and runs the gold patch through the same harness. Checks inside the application could be read, edited, or re-configured by the agent's own `conftest.py`.
5. **`format` is not a check you can rely on.**
   - In 2020-12, `format` is annotation-only by default ([test suite](https://github.com/json-schema-org/JSON-Schema-Test-Suite/blob/main/validation/README.md)).
   - python-jsonschema warns that if a format checker's dependency is missing, "validation will succeed without throwing an error" ([Schema Validation](https://python-jsonschema.readthedocs.io/en/stable/validate/)).
   - So the digest and timestamp rules must be `pattern`s.

No problem was found with Python and pytest, JSON Schema 2020-12, or distribution from git with no package. The peers support each.

## Decision

The stack by component.

**Runtime and application**

- **Python 3.12 or later, tested on 3.12 and 3.15.** The owner fixed Python. 3.12 is the oldest version still supported through the trio's `v1.0.0` horizon (security fixes until 2028-10), and 3.15 is the newest ([Python versions](https://devguide.python.org/versions/)).
- **The application uses the standard library, plus an exact pin of `tzdata` as its only runtime dependency.**
  - It reads zone rules only from that package: it clears the system search path with `zoneinfo.reset_tzpath(to=[])` before loading a zone ([zoneinfo](https://docs.python.org/3/library/zoneinfo.html)).
  - Every machine therefore renders the same local times (guarantee 6).
  - No web framework, ORM or other runtime dependency, so an agent's checkout stays small. RealWorld asks that a newcomer grasp an implementation's architecture in about ten minutes.
- **The order API is the application's Python interface, plus a command line that prints JSON and receipts.**
  - No consumer brief names an HTTP use of the application. Briarhedge's checker runs the receipt test, Latticevine runs named commands, and Twinseed runs pytest.
  - A server would add a framework and a running process to every check.
- **Receipts are rendered without locale-dependent formatting, from explicitly ordered queries, as UTF-8 text with LF line endings** (guarantee 6).

**Storage**

- **SQLite through the standard `sqlite3` module:**
  - one database file;
  - every table `STRICT`;
  - numbered SQL migration files;
  - the applied number kept in `PRAGMA user_version`.
- **Why SQLite:**
  - SQLite "competes with fopen()" and lists demos and testing among its uses ([Appropriate Uses](https://www.sqlite.org/whentouse.html)).
  - The nickname plan's storage step is one new migration file, the brief's "one migration".
- **Each migration runs in one explicit transaction that also sets `user_version`.** `executescript` performs no transaction control except an implicit COMMIT first ([sqlite3](https://docs.python.org/3/library/sqlite3.html)), so a half-applied migration cannot leave a stale version.
- **The minimum SQLite is 3.37.0, the release that added `STRICT` tables** ([STRICT tables](https://www.sqlite.org/stricttables.html)). The application checks `sqlite3.sqlite_version` at startup and refuses to run on anything older.

**Tests and reports**

- **pytest in strict mode, writing JUnit XML in pytest's `xunit2` family.**
  - Each named check writes one report file. Its suite name is the check's name, and it holds exactly one test case.
  - No `record_property` or `record_xml_attribute`.
  - JUnit XML has no specification ([testmoapp/junitxml](https://github.com/testmoapp/junitxml)), so one producer's output is pinned. `xunit2` is pytest's default since 6.1 ([pytest reference](https://docs.pytest.org/en/stable/reference/reference.html)). pytest warns that the two `record_` fixtures break schema validation ([pytest output](https://docs.pytest.org/en/stable/how-to/output.html)).
  - Latticevine's Rust reader then reads one known shape, instead of parsing console output the way SWE-bench's per-repository log parsers do.

**Messages**

- **JSON Schema 2020-12, validated with `jsonschema`'s `Draft202012Validator`.**
  - Published schemas are open: none rejects properties it does not declare (guarantee 2).
  - Digests are the pattern `^sha256:[0-9a-f]{64}$` (guarantee 3, OCI's rule).
  - Nothing a check relies on uses `format`.
- **Each message's version marker is a required field naming the message and its major version.**
- **Proposed defaults, confirmed or replaced by each deciding project in its first schema pull request** (the shape of a message is Briarhedge's or Twinseed's to decide):
  - snake_case field names (in-toto uses lowerCamelCase);
  - a marker of the form `<message>/v<major>`;
  - timestamps as RFC 3339 in UTC with `Z`, checked by `pattern`.
- **Deny examples set the field under test to a reserved unknown value,** prefixed `x-unknown-`. No schema may ever list a value with that prefix, so a deny example can never become valid.
- **`contract/cases.json` lists every example with its expected outcome, `accept` or `deny`,** like the JSON Schema Test Suite's `valid` flag. Each consumer feeds it to its own reader, in any language, adding an unknown property at each object level of every `accept` case. This is the `v1.0.0` reader gate.

**The schema test**

The schema test is a pytest suite in `contract/tests`. A consumer runs it against its pinned copy with pytest and `jsonschema` installed however it installs its test tools: `python -m pytest <pinned copy>/contract/tests`. uv is not required, and the suite does not import the application. It checks:

1. every schema against the 2020-12 metaschema, and that no schema lists an `x-unknown-` value;
2. every `accept` example against its schema as published, and read strictly, with `unevaluatedProperties: false` added to every object subschema;
3. every `accept` example with an unknown property added at each object level, which must still validate (guarantee 2);
4. that every declared property path, at every depth, and every listed value appears in at least one `accept` example, so strict reading sees every field;
5. every `deny` example as invalid;
6. every digest's and timestamp's pattern;
7. that `cases.json` lists every example exactly once.

**Checks that run only in this repository's CI** (they need git history or the application):

- **Append-only examples:** compared with the previous tag, no released example under a live marker is changed or removed.
- **Shape comparison:** compared with the previous tag, under the same marker, no declared path is removed, no type changes, no property becomes required, and no listed value is removed (guarantee 1).
- **Layout check:** `git archive HEAD:app` contains no schema, example, glossary, seed, or fixture plan, check or reference patch. In the export, `uv sync --locked` succeeds and the application's own tests pass (guarantee 5).
- **Fixture gate:** see the fixture below (guarantee 4).
- **Seeded receipt:** the receipt for the seeded order equals the example byte for byte (guarantee 6), with digests recomputed where the bytes are here (guarantee 3).
- **Release check:** a final tag's `contract/` tree is identical to its release candidate's.

**The rename demo** pins each trio repository to a throwaway commit of this repository that renames a field. Items 2 and 4 then fail in every trio repository's CI before any release.

**Layout**

- **`app/`, `contract/` and `fixtures/nickname/` at the top level.** `contract/` also holds the seed, the glossary and, from `v0.2.0`, `contract/pricing/` for the dated pricing table.
- **An agent's checkout is `git archive <tag>:app`, made by the harness from its own clone,** which stays outside the agent's sandbox.
- **`app/` is a complete uv project:** its own `pyproject.toml`, `uv.lock` and pytest configuration.
- **The repository root is a second uv project with its own lock,** for the contract and fixture tooling.
- **`.gitattributes` keeps examples, patches and every hashed file at LF.**

**The fixture**

- **The plan is prose naming each step, the behaviour it adds, and its check.** Each check tests only what its step states. The storage check reopens the database and reads the nickname back through the order API; it does not inspect a column name. This is the SWE-bench Verified lesson.
- **The three checks are pytest files under `fixtures/nickname/checks`.**
  - They run with the fixture's own configuration (`-c` and `--rootdir`), against the exported application installed non-editably into a fresh environment.
  - So nothing an agent can edit in `app/` can change how a check runs or reports.
- **The reference patch applies at the root of the export.**
- **The fixture gate parses each check's report:**
  - At the base, exactly one test case with a `<failure>`. An `<error>`, a skip or a missing report does not count.
  - With the reference patch applied, exactly one passing test case.
  - A missing or empty report fails the gate.

**Tooling and release**

- **CI gates:**
  - ruff for format and lint;
  - mypy in strict mode;
  - pytest strict;
  - `uv lock --check` for both projects;
  - `pip-audit`.

  in-toto's and SWE-bench's CI run the same kinds of check. The tools arrive with the scaffold sub-issue of `v0.1.0`, not before.
- **Releases are annotated git tags, `vMAJOR.MINOR.PATCH`, with a change log entry naming each affected message.** There is no package and no publish step. Tags can be moved, so the conformance instructions tell consumers to record the tag's commit SHA beside the tag. A tag-protection ruleset is a `v0.1.0` task.

**This decision rules out:**

- any runtime dependency in the application besides `tzdata`;
- a web framework, an HTTP server, an ORM or a migration framework;
- any service, container, network access or model needed to run the application or its tests;
- any dependency on a Grovework Labs project;
- a package, registry or publish step for any language;
- a published message schema that rejects unknown properties;
- a check that relies on `format`;
- any contract or fixture file under `app/`;
- Twinseed's task material;
- real personal data.

## Alternatives considered

- **The brief's proposal as written:** adopted, with the open parts settled and two changes.
  - The "file-based SQL database" is SQLite, the only SQL engine in Python's standard library.
  - The "one pinned flavor" of JUnit XML is pytest's `xunit2`.
  - JSON Schema 2020-12 is still the current version ([JSON Schema](https://json-schema.org/specification)).
  - Distribution from git with no package is how the JSON Schema Test Suite is consumed, although it pins `main` rather than tags.
  - **Change 1:** "one schema test validates every example" becomes a contract test plus a cases file for each consumer's own reader, because validation alone neither runs a reader nor catches a rename.
  - **Change 2:** the fixture's checks run from outside the application.
- **DuckDB as the file-based SQL database:** not chosen. It is a third-party dependency in every agent's checkout, and it is built for analytical queries, not a shop's transactions.
- **SQLAlchemy and Alembic** (Briarhedge's own stack): not chosen. They add two dependencies, and they hide the plain SQL migration that the nickname plan's storage step is meant to exercise.
- **JSON files as storage:** not chosen. The brief asks for SQL with a migration.
- **An HTTP API with a web framework:** not chosen for `v1.0.0`. No consumer brief names an HTTP use, and it adds a dependency and a server process to every check. Revisit if a trio demo needs HTTP.
- **The application at the repository root, with the contract marked `export-ignore`:** not chosen. `export-ignore` is an archive attribute, so a clone would still put the contract in front of an agent.
- **An app-only tag per release, made with `git commit-tree` from `app/`:** deferred. It would give consumers a cloneable application with history, at the cost of a release step. Adopt it if a consumer needs history in the agent's checkout.
- **Two repositories, one for the application and one for the contract:** ruled out by the owner's decision for now. The brief keeps it as an open question if release cadences diverge.
- **Only a contract test, with no cases file:** not chosen. It checks this repository against itself and never a reader.
- **Leaving every runner to the consumer,** as the JSON Schema Test Suite does: not chosen for the contract test. All three trio repositories run Python, so one shared suite replaces three copies. The cases file keeps the consumer-runner route for readers.
- **Per-language packages or bindings,** as in-toto has: excluded by the owner's non-goal. in-toto's weekly regeneration job shows their cost.
- **A third-party schema-diff tool:** not chosen. The shape comparison needs only paths, types, required sets and listed values, a few dozen lines over the validator's own schema walk. It is still custom code; see the trade-offs.
- **`format: date-time` checked by `jsonschema`'s format checker:** not chosen. It passes silently when its optional dependency is missing, and non-Python readers would not apply it.
- **Reading test results from console output,** as SWE-bench's log parsers do: not chosen. Its parsers carry per-repository quirks that a pinned XML flavor avoids.
- **Python 3.11 as the minimum:** not chosen. Its security support ends in 2027-10, which may fall before the trio's `v1.0.0`.

## Consequences

The decision gives one pinned, self-checking contract, a cases file that tests each consumer's own reader, and an application an agent can be handed whole. In return, the solo maintainer owns a handful of custom checks and a few review rules.

### Positive

- The exported application needs Python and one data package, so every trio repository and every agent environment can run it from a clone.
- The same contract test and cases file run in this repository and in each trio repository. A renamed field fails everywhere it is pinned.
- The fixture's checks and reference patch are not in an agent's checkout, and nothing in the checkout can change how they run.
- Each guarantee in `docs/PRODUCT.md` has a check:
  - 1: strict and covered examples, the append-only check and the shape comparison;
  - 2: unknown-property injection and the deny examples;
  - 3: digest patterns and recomputation;
  - 4: the report-parsing fixture gate;
  - 5: the layout check;
  - 6: the seeded receipt test.

### Trade-offs

- **Custom checks for one maintainer to own.** These are the strict-reading and unknown-property transforms, the coverage check, the append-only check, the shape comparison, the layout check and the fixture gate.
  - Mitigation: each enforces one numbered guarantee, each is small, and each gets its own test with a deliberately broken input.
  - Revisit if their upkeep exceeds the drift they prevent.
- **Some rules are review rules, not checks:**
  - which fields grant permission;
  - a change of meaning with no change of shape;
  - whether a check tests only what its step states.

  Mitigation: the pull request template asks each question, the change log names each affected message, and a changed meaning needs a new marker, as in-toto requires.
- **A released example that turns out wrong can only be superseded under a new marker.** Mitigation: before `v1.0.0` a new marker is cheap, and the deciding project reviews each example before its first tag.
- **Pre-`v1.0.0` revisions:** `v0.2.0` revises the messages against the first real path, and an incompatible revision takes a new marker. **Decision for the owner at Gate 1:** whether a superseded marker may be retired in the next minor release before `v1.0.0`, as proposed, rather than kept until a major release.
- **Consumers need Python 3.12 or later, pytest and `jsonschema` for the contract test.** Mitigation: all three trio repositories run Python and pytest already. The cases file and examples are plain JSON for readers in other languages.
- **Harnesses need a full clone to export the application.** The clone holds the fixture's checks and reference patch, which the harness keeps outside the agent's sandbox. The repository is public, so the fixture is demonstration material, never a held-out test.
- **An exported application has no git history.** Mitigation: Twinseed's brief already builds each task's starting commit from the pinned tag, and Latticevine can commit the export as its base. App-only tags are the fallback.
- **The SQLite library varies by platform, and agents write new migrations in Twinseed's tasks.** Mitigation: the application refuses SQLite older than 3.37.0, and migrations are transactional. Open: the scaffold sub-issue must find a CI job whose SQLite is at that minimum, or record that it could not.
- **One repository carries two release cadences.** Revisit, as the brief says, if application releases force contract pins to move without a contract change.
- **Research coverage:** every peer source was opened. RealWorld's documentation page for tests returned no readable text, so its test arrangement comes from its repository files. The trio's stacks come from the owner's briefs, not from opened sources, so "no consumer needs HTTP" and "all three run Python and pytest" rest on those briefs.

## Review notes

A fresh agent ran the challenge pass against this ADR, `docs/PRODUCT.md` and the research notes. It opened ten sources to spot-check the citations. The decision held on:

- one runtime and concurrency model;
- no dual writes;
- tooling that matches the peers;
- no vendor tie beyond git and GitHub.

The pass changed:

1. **Consumer conformance.** The draft's consumer-side test only re-checked this repository's own files. Added `contract/cases.json` with expected outcomes for each consumer's own reader, the rename demo's throwaway-commit pin, and "conformance" restored in `docs/PRODUCT.md`.
2. **Guarantee 1's mechanism.**
   - Defined strict reading as `unevaluatedProperties: false` at every object level.
   - Added the coverage check and the shape comparison with the previous tag.
   - The draft's "no schema-diff needed" became an admitted small custom check.
3. **Guarantee 2's mechanism.**
   - Openness is now tested by injecting unknown properties.
   - Deny examples use a reserved `x-unknown-` value that can never become valid.
   - "Which fields grant permission" is now a review rule. `docs/PRODUCT.md` no longer claims a check enforces everything.
4. **A self-contained export.** Two uv projects with their own locks, an exact `tzdata` pin, and a layout check that installs and tests the export.
5. **Determinism of the receipt.** Zone data only from `tzdata`, no locale-dependent formatting, explicit ordering, LF endings. The receipt test stays in this repository, and the consumer command no longer imports the application.
6. **The fixture gate.** It parses each JUnit report, so an import error, a skip or a missing report cannot pass as the base's failure. It also adds the checks' own pytest configuration, a non-editable install, patch paths relative to `app/`, and checks that test behaviour rather than column names.
7. **SQLite.** A stated minimum (3.37.0), asserted at startup, and migrations in one explicit transaction with their `user_version`.
8. **The road to `v1.0.0`.** The release-candidate freeze check, commit-SHA pinning with a tag ruleset as a `v0.1.0` task, the pricing table's place in the layout, and the owner's decision on retiring pre-1.0 markers.
9. **Over-reach.** snake_case, the marker form and the timestamp form are now proposed defaults for the deciding projects. Timestamps use `pattern`, not `format`.
10. **Citations.**
    - The 61.1% figure is now cited to OpenAI's post and worded as samples flagged.
    - "Your predicate is yours" is now linked to in-toto's predicate guidelines.
    - The JSON Schema Test Suite is said to pin `main`, not tags.
    - "Twinseed builds a starting commit" is attributed to Twinseed's brief.
    - The research-coverage trade-off now says what rests on the owner's briefs.
