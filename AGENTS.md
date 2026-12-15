# Parcel Desk — Agent Guide

This file is the canonical guide for every coding agent working on Parcel Desk. Where another document seems to disagree with it, this file wins until the disagreement is fixed. Read these before a structural change:

- Product specification, guarantees and data model: `docs/PRODUCT.md`
- Roadmap and issue map: `docs/ROADMAP.md`
- Stack decision: `docs/adr/0001-stdlib-python-sqlite-app-beside-json-schema-contract.md` (all decisions live under `docs/adr/`)
- Branch, commit and pull request conventions: `CONTRIBUTING.md`
- Security invariants and how to report a vulnerability: `SECURITY.md`

## 1. Architecture and Hard Boundaries

Parcel Desk is three parts side by side, released together as one git tag that every other Grovework Labs project pins:

- `app/` is the Parcel Desk sample application: Python 3.12 or later, the standard library plus `tzdata`, and one SQLite database. It is a complete uv project of its own: `pyproject.toml`, `uv.lock`, its tests and its migrations. It is the only part an agent's checkout ever holds; a harness makes that checkout with `git archive <tag>:app`.
- `contract/` holds:
  - the five message schemas (JSON Schema 2020-12) with their accepted and deny examples;
  - `cases.json`;
  - the glossary and the seed file;
  - from `v0.2.0`, the dated pricing table;
  - the schema test that consumers run against their pinned copy.
- `fixtures/nickname/` holds the nickname plan, its three checks and the reference patch. The checks run, with their own pytest configuration, against an exported and non-editably installed application.

The boundaries:

- **What the application may touch:**
  - Only `app/` reads or writes the application's database, and only through its numbered migrations.
  - Nothing under `app/` imports from `contract/` or `fixtures/`.
  - No file from `contract/` or `fixtures/` is copied into `app/`: no schema, example, cases file, glossary, seed, plan, check or reference patch.
- **What the schema test may need:** it never imports the application, and it needs nothing but pytest and `jsonschema`. Consumers must not need uv to run it.
- **Message shapes:**
  - The project named in `docs/PRODUCT.md` decides each one: Briarhedge for the checker response and preview request, Twinseed for the preview listing, attempt record and governance case.
  - Record a shape only as that project's maintainer approved it, and name the approval in the pull request.
- **Dependencies:**
  - `tzdata`, pinned exactly, is the application's only runtime dependency.
  - Do not add a web framework, an HTTP server, an ORM or a migration framework.
  - Do not add any service, container, network call or model to the application or its tests.
  - Do not add a dependency on any Grovework Labs project.
- **Distribution:** no package, registry or publish step for any language. Parcel Desk ships only as git tags.
- **Never here:** Twinseed's task patches, acceptance tests or reference solutions.

Each of these is ruled out by ADR-0001; changing one takes a new ADR.

## 2. Non-Negotiable Invariants

Each invariant keeps a guarantee in `docs/PRODUCT.md` true; the guarantee's number is in brackets.

1. **Released examples are append-only, and a marker's shape only grows** [guarantee 1].
   - Never change or delete an example released under a live marker.
   - Under one marker, never remove or rename a field, change a field's type, make a field required, or remove a listed value.
   - Any of those, or a change in what a field means, needs a new marker.

   Prevents a pinned consumer reading a renamed or changed field as missing or wrong, with no error.
2. **Every declared field and every listed value appears in at least one accepted example** [guarantee 1]. Add an example in the same pull request that adds a field or value. Prevents strict reading from missing a later rename of a field no example uses.
3. **Published schemas stay open to unknown properties** [guarantee 2]. Never set `additionalProperties` or `unevaluatedProperties` to `false`, and never otherwise restrict unknown property names in a published schema; strictness exists only inside the schema test. Prevents an additive change from breaking every older reader.
4. **An unknown value never grants permission** [guarantee 2].
   - Every field that can grant permission lists the values that grant it.
   - Each such field has a deny example that sets it to an `x-unknown-` value, listed as `deny` in `cases.json`.
   - No schema ever lists an `x-unknown-` value.

   Prevents a reader that meets a new or misspelled value from treating it as an allow.
5. **Digests and timestamps are checked by pattern, never by `format`** [guarantee 3]. A digest is `sha256:` and 64 lowercase hexadecimal characters (`^sha256:[0-9a-f]{64}$`). A digest of bytes held in this repository is recomputed from those bytes, which stay at LF line endings. Prevents a validator without a format checker from passing a malformed value, and a line-ending change from breaking a digest.
6. **Each nickname check tests only what its plan step states, and the fixture gate is never weakened** [guarantee 4].
   - At the base, each check must end in a JUnit `<failure>`. An error, a skip or a missing report never counts as one.
   - With the reference patch applied, each check must pass.

   Prevents a check that rejects a valid solution, and a gate that passes because nothing ran.
7. **The application stands alone** [guarantee 5]. `git archive <tag>:app` must install from its own lock file and pass its own tests, and must contain no contract or fixture file. Prevents an agent's checkout from exposing the grading checks, or needing files it does not have.
8. **Receipts are deterministic** [guarantee 6].
   - Load zone rules only from the pinned `tzdata`.
   - Store times in UTC.
   - Use no locale-dependent formatting.
   - Order every query that feeds output with an explicit `ORDER BY`.
   - Write UTF-8 with LF line endings.

   Prevents the seeded receipt from differing between machines and breaking the example Briarhedge reads.
9. **Data is synthetic.** Every name, order and location in the seed, the examples and the tests is invented. Prevents real personal data from being published in a public repository.

## 3. Stack Discipline

- **Generated files:** nothing in the product is generated. Schemas, examples, `cases.json`, the seed and the glossary are written by hand. The two `uv.lock` files are written only by `uv lock`, never by hand.
- **Migrations:**
  - A merged migration is never edited, only followed by a new one.
  - Each migration is a numbered SQL file. It runs in one explicit transaction together with its `PRAGMA user_version` update; `executescript` adds no transaction of its own.
  - Every table is `STRICT`, and SQL stays within what SQLite 3.37.0 supports.
- **Runtime hygiene:**
  - Open every database connection in a context that closes it on every path, errors included.
  - Amounts are whole minor units, never floats.
  - The command line exits non-zero with a one-line message on bad input, never a traceback.
- **Contract changes:** every pull request that changes anything under `contract/` adds a `CHANGELOG.md` entry naming each affected message and marker.
- **Verification before pushing:** run `make setup` once, then `make lint` and `make test`; both must pass. `CONTRIBUTING.md` section 7 lists every target.
  - `make lint` checks both lock files with `uv lock --check`, then runs `ruff format --check`, `ruff check` and `mypy` in strict mode.
  - `make test` runs pytest, in strict mode, for the root project and for `app/`. The root tests include the export check, which reads `git archive HEAD:app`: commit an application change before relying on it. The export must hold no contract or fixture file, and must install from its own lock file and pass its own tests.
  - CI also runs `make build` (`uv build` of `app/`) and `make audit` (`pip-audit` of both lock files), with tests on Python 3.12 and 3.15.
  - The schema test, `contract/tests`, runs within `make test`. A consumer runs it against its pinned copy with only pytest and `jsonschema` installed: `python -m pytest <pinned copy>/contract/tests`. A new message, field or example needs no change to it, but every example must be listed in `contract/cases.json`.
  - The fixture gate, `make fixture-gate`, runs each nickname check against the exported base and against it with `fixtures/nickname/reference.patch` applied. Each must fail at the base and pass with the patch. `make test` runs the gate too, through `tests/test_fixture_gate.py`.

## 4. Git, Branch and Pull Request Workflow

Every change reaches `main` through a reviewed pull request, one sub-issue at a time.

- Never push to `main`; every change lands through a pull request, as the `Protect main` ruleset enforces.
- All work toward `v1.0.0` sits in one milestone, with one epic per phase and the sub-issues under their epics.
- Each sub-issue owns one branch, named `<type>/<issue-number>-<short-kebab-summary>`. No branch carries work for two issues.
- Each pull request addresses exactly one sub-issue. The pull request that completes it uses `Closes #<number>`; when a sub-issue needs a second pull request, the earlier one uses `Refs #<number>`.
- A branch without an issue number is only for a small maintenance or documentation change that has no sub-issue, and its pull request closes no issue.
- Branch names are lowercase and use a prefix from `CONTRIBUTING.md`. Pull request titles follow Conventional Commits, with a type from `CONTRIBUTING.md` and, where it fits, an area as the scope (`app`, `fixture`, `messages`, `reference-data`, `devops`). The `PR Conventions` check enforces both.
- Never commit secrets or a real environment file. The secret scan and push protection catch mistakes; they do not replace care.
