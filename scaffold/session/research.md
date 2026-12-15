# Research

Stage 2 notes for `groveworklabs/parcel-desk`, written on 14 December 2026. Every source linked below was opened in this session; the research notes in the owner's planning folder were used only as a list of links to reopen.

## The core requirement

From the confirmed playback in `brief.md`: **one authoritative copy of what the Grovework Labs projects share (message schemas with examples and a test, a sample application with a fixture that fails at the base and passes on a reference patch, a glossary and a seed file) that independent repositories pin by tag and check themselves against in their own CI, so that a changed message never reaches a pinned consumer silently.**

The peers were chosen because they hold a shared contract or fixture set that other people's code is checked against, not because of their stack. The owner fixed Python with pytest, distribution by git tag with no package, the five messages and their deciders, the must-ignore rule and `sha256:<hex>` digests. The research tests the parts left open: the storage engine, the repository layout, the JUnit XML flavor, how a consumer runs the schema test, and the Python version behind it.

## Peers

### JSON Schema Test Suite

- **What it is:** "a set of JSON objects that implementers of JSON Schema libraries can use to test their implementations", governed by the JSON Schema organisation. [README](https://github.com/json-schema-org/JSON-Schema-Test-Suite/blob/main/README.md)
- **Stack:** plain JSON files under `validation/tests`; each file holds test cases of `schema`, a `tests` array of `data` and a boolean `valid`, and an optional `compatibility` property naming the dialects a case applies to. [Validation README](https://github.com/json-schema-org/JSON-Schema-Test-Suite/blob/main/validation/README.md) Its only code is a sanity check that validates the test files themselves, run through tox with `jsonschema>=4.20.0`. [tox.ini](https://github.com/json-schema-org/JSON-Schema-Test-Suite/blob/main/tox.ini) CI runs it on every push, pull request and release, and daily on a schedule. [ci.yml](https://github.com/json-schema-org/JSON-Schema-Test-Suite/blob/main/.github/workflows/ci.yml) There is no package and no service.
- **Decisions on the core requirement:**
  - It "is meant to be language agnostic and should require only a JSON parser"; turning the files into tests "is left to be done by the implementation author". [README](https://github.com/json-schema-org/JSON-Schema-Test-Suite/blob/main/README.md)
  - Consumers pin it from git: "clone the `main` branch of this repository as a `git submodule` or `git subtree`. The `main` branch is always stable." [README](https://github.com/json-schema-org/JSON-Schema-Test-Suite/blob/main/README.md)
  - It states invariants a consumer can rely on: every test file is valid JSON and every `schema` is a valid schema for each dialect it claims; deviation "is generally considered a bug". [Validation README](https://github.com/json-schema-org/JSON-Schema-Test-Suite/blob/main/validation/README.md)
- **Lessons:**
  - The suite records its own limits: validation "can only assert that an instance is valid (`true`) or invalid (`false`)" and cannot express error states, so some specified behaviour is untestable by fixtures alone. [Validation README](https://github.com/json-schema-org/JSON-Schema-Test-Suite/blob/main/validation/README.md)
  - `format` behaviour differs by dialect: "In 2019-09 and 2020-12, annotation is required by default", so format tests are tagged and runners opt in. [Validation README](https://github.com/json-schema-org/JSON-Schema-Test-Suite/blob/main/validation/README.md) The Python validator agrees: for `format`, "By default, as per the specification, no validation is enforced." [python-jsonschema: Schema Validation](https://python-jsonschema.readthedocs.io/en/stable/validate/)

### in-toto Attestation Framework

- **What it is:** a specification "for generating verifiable claims about any aspect of how a piece of software is produced", part of the in-toto project under the CNCF. [README](https://github.com/in-toto/attestation/blob/main/README.md)
- **Stack:** a Markdown specification with "protobuf definitions of the spec" and "language bindings for Go, Python, Rust and Java". [README](https://github.com/in-toto/attestation/blob/main/README.md) The Python bindings are tested on Python 3.8 to 3.14 and linted separately. [python.yml](https://github.com/in-toto/attestation/blob/main/.github/workflows/python.yml) A scheduled workflow regenerates the bindings weekly and opens a pull request when they differ from `main`; maintainers must approve it. [make-protos.yml](https://github.com/in-toto/attestation/blob/main/.github/workflows/make-protos.yml)
- **Decisions on the core requirement:**
  - Must-ignore: "Consumers MUST ignore unrecognized fields unless otherwise noted in the predicate specification. This is to allow minor version upgrades and extension fields. Ignoring fields is safe due to the monotonic principle." [Spec v1](https://github.com/in-toto/attestation/blob/main/spec/v1/README.md)
  - Monotonic principle: a policy is monotonic "if ignoring an attestation, or a field within an attestation, will never turn a DENY decision into an ALLOW". It advises "deny unless a 'no vulnerabilities' attestation exists" over "deny if a 'has vulnerabilities' attestation exists". [Spec v1](https://github.com/in-toto/attestation/blob/main/spec/v1/README.md)
  - Versioning: "Any message MUST be semantically correct when parsed as any other version with the same major number"; the type identifier carries only the major version, and "we can add new information without requiring consumers to update". Changing an existing field's meaning needs a new major version. [Versioning rules](https://github.com/in-toto/attestation/blob/main/spec/versioning.md)
  - Ownership: "Your predicate is yours. This means that in-toto Attestation Framework maintainers can provide feedback, but will not write the specification for you." New predicates arrive as pull requests with concrete JSON examples and are reviewed before they enter the directory. [New predicate guidelines](https://github.com/in-toto/attestation/blob/main/docs/new_predicate_guidelines.md)
  - Conventions: field names "SHOULD use lowerCamelCase"; timestamps "SHOULD use RFC 3339 syntax with timezone "Z"" and say what they mean (`builtAt`, not `timestamp`). [New predicate guidelines](https://github.com/in-toto/attestation/blob/main/docs/new_predicate_guidelines.md)
- **Lessons:** the README still says the framework "is still under development" while publishing v1.2 of the spec. [README](https://github.com/in-toto/attestation/blob/main/README.md); [Spec v1](https://github.com/in-toto/attestation/blob/main/spec/v1/README.md) Keeping four languages' bindings in step takes a scheduled regeneration job and human review of each regenerated pull request. [make-protos.yml](https://github.com/in-toto/attestation/blob/main/.github/workflows/make-protos.yml)

### OCI Distribution Specification and its conformance test

- **What it is:** the Open Container Initiative's specification of the registry API, in a repository that "also provides Go types, and registry conformance tooling". [README](https://github.com/opencontainers/distribution-spec/blob/main/README.md)
- **Stack:** the conformance test is Go (1.24 or later), run with `go run`, as a Docker image, or as a GitHub Action from the spec repository. It writes `result.yaml`, `report.html` and `junit.xml`. Configuration is a YAML file or environment variables, and `OCI_VERSION` selects the spec version to test against. [Conformance README](https://github.com/opencontainers/distribution-spec/blob/main/conformance/README.md)
- **Decisions on the core requirement:**
  - Consumers run the conformance test in their own CI, against their own implementation, with one pinned spec version. [Conformance README](https://github.com/opencontainers/distribution-spec/blob/main/conformance/README.md)
  - Unknown content is tested on purpose: `OCI_DATA_CUSTOM_FIELDS` pushes "manifests and config json with additional fields". [Conformance README](https://github.com/opencontainers/distribution-spec/blob/main/conformance/README.md) The image specification requires that "Implementations processing content SHOULD NOT generate an error if they encounter an unknown property in a known media type." [Considerations](https://github.com/opencontainers/image-spec/blob/main/considerations.md) An implementation that only stores or copies manifests "MUST NOT error on encountering a value that is unknown to the implementation". [Manifest](https://github.com/opencontainers/image-spec/blob/main/manifest.md)
  - Digests: `digest ::= algorithm ":" encoded`; for `sha256` the encoded part "MUST match `/[a-f0-9]{64}/`"; content from untrusted sources "SHOULD be verified against the digest string". [Descriptor](https://github.com/opencontainers/image-spec/blob/main/descriptor.md)
- **Lessons:** the conformance tool keeps flags for optional features, so that for "APIs with a valid unsupported response code, attempts are made to track the missing feature without needing to manually disable the test". A conformance test needs a way to say "not supported" that is distinct from "failed". [Conformance README](https://github.com/opencontainers/distribution-spec/blob/main/conformance/README.md)

### SWE-bench

- **What it is:** a benchmark that gives coding agents a repository and an issue and grades the patch they produce; it has full, Lite, Verified (500 instances), Multimodal and Multilingual variants. [Datasets guide](https://github.com/SWE-bench/SWE-bench/blob/main/docs/guides/datasets.md)
- **Stack:** a Python harness; evaluation runs in Docker images layered as base, environment and instance images; datasets are on Hugging Face. [Harness reference](https://github.com/SWE-bench/SWE-bench/blob/main/docs/reference/harness.md) Its CI installs with uv and runs pytest [pytest.yaml](https://github.com/SWE-bench/SWE-bench/blob/main/.github/workflows/pytest.yaml), with ruff as linter and formatter in pre-commit. [.pre-commit-config.yaml](https://github.com/SWE-bench/SWE-bench/blob/main/.pre-commit-config.yaml)
- **Decisions on the core requirement:**
  - Each task instance names a `base_commit`, a gold `patch`, a separate `test_patch`, and the `FAIL_TO_PASS` and `PASS_TO_PASS` tests. [Datasets guide](https://github.com/SWE-bench/SWE-bench/blob/main/docs/guides/datasets.md)
  - "The tests are not shown to the agent"; `FAIL_TO_PASS` tests fail before the fix and pass after it, and `PASS_TO_PASS` tests guard unrelated behaviour. [Introducing SWE-bench Verified](https://openai.com/index/introducing-swe-bench-verified/)
  - The harness verifies the reference itself: `--predictions_path gold` runs the gold patches through the same evaluation. [Harness reference](https://github.com/SWE-bench/SWE-bench/blob/main/docs/reference/harness.md)
  - It separates infrastructure failures from wrong patches, "so a broken image is not silently counted as a model failure". [infra_failure.py](https://github.com/SWE-bench/SWE-bench/blob/main/swebench/harness/infra_failure.py) Its reports count "likely infrastructure failures" and "ambiguous failures" apart from resolved and unresolved instances. [Evaluation guide](https://github.com/SWE-bench/SWE-bench/blob/main/docs/guides/evaluation.md)
- **Lessons:**
  - In the Verified annotation, "38.3% of samples were flagged for underspecified problem statements, and 61.1% were flagged for unit tests that may unfairly mark valid solutions as incorrect"; 68.3% were filtered out. One example test required an exact deprecation message that the issue never stated. [Introducing SWE-bench Verified](https://openai.com/index/introducing-swe-bench-verified/)
  - Grading reads console output through per-repository log parsers. One of them keeps a known quirk because two instances' expected test lists "literally" contain a progress-bar artifact. [log_parsers/python.py](https://github.com/SWE-bench/SWE-bench/blob/main/swebench/harness/log_parsers/python.py)
  - Result caching is keyed by run and instance and "does not consider the prediction diff content". [Harness reference](https://github.com/SWE-bench/SWE-bench/blob/main/docs/reference/harness.md)

### RealWorld

- **What it is:** one Medium-style demo application built with many frontends and backends that "all adhere to the same API spec"; over 150 implementations exist. [Introduction](https://docs.realworld.show/introduction/)
- **Stack:** the shared repository holds an OpenAPI file, a Hurl test collection and a Bruno collection generated from it. Implementations live in their own repositories and run the shared tests against their own backend with `HOST=... ./run-api-tests-hurl.sh`. [specs/api README](https://github.com/realworld-apps/realworld/blob/main/specs/api/README.md); [run-api-tests-hurl.sh](https://github.com/realworld-apps/realworld/blob/main/specs/api/run-api-tests-hurl.sh)
- **Decisions on the core requirement:**
  - "The Hurl files are the source of truth. The Bruno collection is generated with `make bruno-generate` and kept in sync via CI (`make bruno-check`)." [specs/api README](https://github.com/realworld-apps/realworld/blob/main/specs/api/README.md); [bruno-check.yml](https://github.com/realworld-apps/realworld/blob/main/.github/workflows/bruno-check.yml)
  - Implementations should look like "an early-stage startup's MVP: functionally complete & stable, but not unnecessarily over-engineered", and a new developer should grasp the architecture within about 10 minutes. [Expectations](https://docs.realworld.show/implementation-creation/expectations/)
- **Lessons (open issues):**
  - Three copies of the spec drifted: registration was `POST /api/users` in the README and the Postman collection but `user` in the Swagger file after one change. [#626](https://github.com/realworld-apps/realworld/issues/626)
  - The shared test rejected valid data: a regex in the collection rejected RFC 3339 timestamps with a `+00:00` offset. [#832](https://github.com/realworld-apps/realworld/issues/832)
  - A test expected tags in an order the spec never stated. [#839](https://github.com/realworld-apps/realworld/issues/839)
  - Consumers copied the collection and script by hand, and "once the API spec evolves, there's really no way for me as an implementation maintainer to find out other than periodically checking the repository". [#905](https://github.com/realworld-apps/realworld/issues/905)

## Sources for the open choices

These are not peers. They are the documentation behind the choices the brief left open.

- **JSON Schema version:** "The current version is 2020-12!" [JSON Schema specification](https://json-schema.org/specification) The Python `jsonschema` library has "Full support for Draft 2020-12". [python-jsonschema README](https://github.com/python-jsonschema/jsonschema/blob/main/README.rst)
- **JUnit XML:** "There is no official specification for the JUnit XML file format and various tools generate and support different flavors of this format." [testmoapp/junitxml](https://github.com/testmoapp/junitxml) pytest writes it with `--junit-xml=path`. Its `junit_family` option is `xunit2` by default since pytest 6.1, described as "more compatible with latest Jenkins versions". [pytest reference: junit_family](https://docs.pytest.org/en/stable/reference/reference.html) pytest warns that `record_property` and `record_xml_attribute` "will break schema verifications for the latest JUnitXML schema". [pytest: Creating JUnitXML format files](https://docs.pytest.org/en/stable/how-to/output.html)
- **Storage:** "SQLite does not compete with client/server databases. SQLite competes with fopen()". Its listed good uses include "Stand-in for an enterprise database during demos or testing". [Appropriate Uses For SQLite](https://www.sqlite.org/whentouse.html) Python's standard library has `sqlite3`, a "DB-API 2.0 interface for SQLite databases". [sqlite3](https://docs.python.org/3/library/sqlite3.html) `PRAGMA user_version` is an integer in the database header that "is available to applications to use however they want. SQLite makes no use of the user-version itself." [PRAGMA user_version](https://www.sqlite.org/pragma.html#pragma_user_version)
- **Strict tables and migrations:** SQLite "supports a strict typing mode, as of version 3.37.0 (2021-11-27), that is enabled separately for each table". [STRICT Tables](https://www.sqlite.org/stricttables.html) Python's `executescript` issues an implicit COMMIT first when a transaction is pending. "No other implicit transaction control is performed; any transaction control must be added to sql_script." [sqlite3: executescript](https://docs.python.org/3/library/sqlite3.html#sqlite3.Cursor.executescript)
- **Format checking:** if a format checker's dependency is not installed, "validation will succeed without throwing an error, as also specified by the specification". [python-jsonschema: Validating Formats](https://python-jsonschema.readthedocs.io/en/stable/validate/)
- **Time zones:** `zoneinfo` "does not directly provide time zone data". It reads the system database first, then the first-party `tzdata` package. Some systems, "notably Windows systems, do not have an IANA database available", so cross-platform projects should "declare a dependency on tzdata". The search path can be changed at run time with `reset_tzpath()`, or with the `PYTHONTZPATH` environment variable. [zoneinfo](https://docs.python.org/3/library/zoneinfo.html)
- **App-only export:** `git archive` takes a tree-ish, and the manual's own example exports one directory: `git archive --format=zip --prefix=git-docs/ HEAD:Documentation/` puts "everything in the current head's Documentation/ directory" in the archive. [git-archive](https://git-scm.com/docs/git-archive) `export-ignore` is an archive attribute: files with it "won't be added to archive files". A clone is not an archive, so (by inference, not from the page) a clone still holds them. [git-archive: attributes](https://git-scm.com/docs/git-archive#ATTRIBUTES)
- **Python versions:** 3.15 (released 2026-10-09) and 3.14 receive bugfixes; 3.13, 3.12 and 3.11 receive security fixes only, with 3.12 supported until 2028-10. [Status of Python versions](https://devguide.python.org/versions/)
- **The trio's own stacks** (from the owner's briefs, not opened sources): Latticevine runs a Python LangGraph workflow and a Rust CLI whose verifier has "A named command registry and a JUnit XML reader"; Briarhedge verifies with "OPA tests, pytest, Playwright and Docker Compose"; Twinseed executes with "Local containers, Git and pytest". All three can run Python and pytest in CI.

## Synthesis

### 1. Where the peers converge

- **One normative home, many pinned consumers.** Every peer keeps one authoritative copy and has consumers check themselves against it in their own CI:
  - the test suite by submodule or subtree;
  - OCI with a conformance action;
  - RealWorld with a script run against each backend;
  - SWE-bench with one harness for every submission.

  None depends on a registry or a service.
- **The fixtures are data, readable with only a parser.** The JSON Schema Test Suite and RealWorld keep the cases as files and leave the runner thin or to the consumer. in-toto publishes JSON examples alongside its schemas.
- **Unknown fields are tolerated, and tolerance is tested.** in-toto requires must-ignore and bounds it with the monotonic principle. OCI requires implementations not to error on unknown properties and pushes extra fields on purpose in its conformance test.
- **Versions change only on incompatible change.** in-toto's major-in-type rule says an old message parses correctly under any newer minor version, and a changed meaning needs a new major.
- **Fixtures for agents keep the checks and the reference out of the agent's view.** SWE-bench stores the base commit, the gold patch and the test patch separately. It shows the agent neither the tests nor the gold patch, and runs the gold patch through the same harness to prove the checks pass on it.

### 2. Where the brief's proposal diverges, and whether that is justified

- **Distribution from git, no package:** this matches the JSON Schema Test Suite and RealWorld. The test suite is consumed from git with no package, although its consumers pin `main` by submodule or subtree, not a tag. It diverges from in-toto's per-language bindings, which is justified here: the brief rules out a package per language, and in-toto's bindings need a weekly regeneration job and review of each regenerated pull request. RealWorld #905 shows the cost of the no-package route: consumers copy files by hand and miss changes. That cost is met by the owner's rule that consumers pin a tag, by one documented command, and by a change log that names each affected message.
- **"One schema test any repository can run":** the peers split here. The JSON Schema Test Suite leaves the runner to each consumer; OCI and RealWorld ship one runner. Position: **ship one runner, as a pytest suite in this repository.** All three trio repositories already run Python and pytest, so it needs no new tooling there. The examples stay plain JSON, so Latticevine's Rust reader and Briarhedge's Rego policies can also load them with only a parser.
  - **Amended after the ADR challenge pass:** a contract test alone checks this repository against itself and never runs a consumer's reader. The `v1.0.0` gate is about readers, so the contract also ships a cases file: each example with its expected outcome, like the JSON Schema Test Suite's `valid` flag. Each consumer feeds it to its own reader.
- **Detecting a renamed field without a new version marker:** no peer validates examples alone and catches this. in-toto states the rule (an older message stays semantically correct under any newer minor version) but enforces it by review. Position: **keep every example released under a version marker, and validate all of them against the marker's current schema read strictly, with undeclared properties rejected.** A renamed or removed field then fails on the old examples. An added optional field passes. An added required field fails, as an incompatible change should. A change of meaning with no change of shape is still invisible, so that stays a review rule, as in-toto has it.
- **Storage "a file-based SQL database with one migration":** none of the peers bears on the engine. The documentation does: SQLite is built for exactly this use, and Python's standard library includes it, so the fixture needs no service and no extra dependency. Position: **SQLite through the standard `sqlite3` module, with numbered SQL migration files recorded in `PRAGMA user_version`.** The nickname plan's storage step is then one new migration file, which is the brief's "one migration".
- **"JUnit XML in one pinned flavor":** JUnit XML has no specification, and SWE-bench's console log parsers show the cost of reading test results with nothing structured. Position: **pin pytest's `xunit2` family, one report file per named check, and no `record_property` or `record_xml_attribute`**, which pytest itself says breaks schema validation. OCI's conformance test producing `junit.xml` for consumers' CI is the same pattern.
- **Layout ("the checkout an agent edits contains only the application"):** SWE-bench is the model: the agent sees the repository at its base commit, and the tests and gold patch live apart. Position: **the application in its own top-level directory, exported for an agent with `git archive <tag>:<directory>`; the fixture's plan, checks and reference patch, and the contract files, in sibling directories outside it; and a test that fails if anything from outside the application appears in the export.** No peer uses exactly this export. It rests on `git archive`'s documented subdirectory export, so it adds no tooling.

### 3. Guarantees the peers treat as non-negotiable

1. **One normative copy.** Every other copy is generated from it or checked against it. RealWorld's drift between three copies (#626) is the failure this prevents.
2. **Ignoring an unknown field never turns a deny into an allow** (in-toto's monotonic principle). The owner's rule "never treat an unknown value as permission" is the same guarantee applied to values.
3. **A message keeps its meaning under its version marker.** Additions are optional and meaningless when absent; anything else needs a new marker (in-toto versioning).
4. **Digests are `algorithm:encoded`, and `sha256` is 64 lowercase hex characters** (OCI descriptor), verified by recomputing them rather than trusted.
5. **The base fails the checks and the reference passes them, shown by running both** (SWE-bench's `FAIL_TO_PASS` and gold verification). The checks test only what the plan states: SWE-bench Verified found 61.1% of sampled tests could reject valid solutions, and RealWorld #832 and #839 show shared tests rejecting valid data.

### 4. What the peers treat as core, and what as extension

- **Core everywhere:** the normative definitions, concrete examples or test cases, one way to run them, and stated invariants. For Parcel Desk that is:
  - the five messages with their examples and the schema test;
  - the sample application with the nickname fixture;
  - the glossary and seed file;
  - the change log and conformance instructions.

  These make up `v1.0.0`.
- **Extensions in the peers:** per-language bindings (in-toto), a reusable GitHub Action (OCI; requested in RealWorld #905), generated alternative collections (RealWorld's Bruno), HTML reports (OCI) and container images per task (SWE-bench). For Parcel Desk these are beyond `v1.0.0` and wait for a named consumer's need, as the brief's non-goals require. The brief's own later items (the dated pricing table at v0.2.0, Sproutmill's environment message and the extensions' seed checks after v1.0.0) are planned additions under the same rules, not extensions.

## Quality gates of the emerging stack (named, not installed)

- **Formatter and linter:** `ruff format --check` and `ruff check`, as in in-toto's Python lint target [python/Makefile](https://github.com/in-toto/attestation/blob/main/python/Makefile) and SWE-bench's pre-commit hooks. [.pre-commit-config.yaml](https://github.com/SWE-bench/SWE-bench/blob/main/.pre-commit-config.yaml)
- **Type checking:** `mypy` in strict mode on the application and the test code, as in-toto's lint target runs mypy on its module. [python/Makefile](https://github.com/in-toto/attestation/blob/main/python/Makefile)
- **Tests:** pytest with `strict = true` (strict config, markers, parametrisation IDs and xfail; pytest 9.0 or later, with pytest locked as the documentation advises) and `junit_family = "xunit2"`. [pytest reference](https://docs.pytest.org/en/stable/reference/reference.html)
- **Lock file in step with the project:** `uv lock --check`, which is "equivalent to the --locked flag for other commands". [uv: Locking and syncing](https://docs.astral.sh/uv/concepts/projects/sync/) SWE-bench's CI installs with uv. [pytest.yaml](https://github.com/SWE-bench/SWE-bench/blob/main/.github/workflows/pytest.yaml)
- **Dependency audit:** `pip-audit`, the PyPA tool for "scanning Python environments for packages with known vulnerabilities". [pip-audit](https://github.com/pypa/pip-audit)
- **Static analysis:** the CodeQL workflow the template ships. [RealWorld's codeql.yml](https://github.com/realworld-apps/realworld/blob/main/.github/workflows/codeql.yml) is a peer running the same analysis.
- **Contract gates, the product's own:**
  - every schema validates against the 2020-12 metaschema, as the JSON Schema Test Suite's sanity check validates its own files [tox.ini](https://github.com/json-schema-org/JSON-Schema-Test-Suite/blob/main/tox.ini);
  - the schema test (every example against its schema, open and strict);
  - the fixture gate (the base fails each nickname check and the reference patch passes it, as SWE-bench's gold run does);
  - the layout gate (the application export holds nothing from outside its directory).
- **Generated files match their source:** nothing is generated at this point. If anything is later generated from the schemas, it gets a drift check like RealWorld's `make bruno-check`. [bruno-check.yml](https://github.com/realworld-apps/realworld/blob/main/.github/workflows/bruno-check.yml)

## Sources that could not be read

Every page cited above was opened in this session. Two read poorly:

- `https://docs.realworld.show/specifications/backend/tests/` returned no readable text when fetched as HTML, so RealWorld's test arrangement is taken from its repository files instead. Nothing is uncertain as a result.
- The peers' issue trackers were searched only for the issues cited. No search was made for operational incidents beyond them, so the lessons above are the ones found, not a survey.

No waiver was needed.
