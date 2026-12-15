Follow `AGENTS.md` at the repository root. It is the canonical guide for every coding agent in this repository.

## Quick reference

- Product specification: `docs/PRODUCT.md`; roadmap: `docs/ROADMAP.md`; stack decision: `docs/adr/0001-stdlib-python-sqlite-app-beside-json-schema-contract.md`.
- `app/` is Python 3.12+, the standard library plus pinned `tzdata`, on SQLite; `contract/` holds the JSON Schema 2020-12 messages, examples, `cases.json`, glossary and seed; `fixtures/nickname/` holds the plan, checks and reference patch. Nothing from `contract/` or `fixtures/` goes into `app/`, and no web framework, ORM, service or Grovework Labs dependency is added.
- Invariants, in full in `AGENTS.md`: 1. released examples append-only, a marker's shape only grows; 2. every field and value in an example; 3. schemas stay open; 4. unknown values never grant permission; 5. digests and timestamps by pattern; 6. checks test only their step, the fixture gate stays strict; 7. the application stands alone; 8. receipts are deterministic; 9. data is synthetic.
- Branches: `<type>/<issue-number>-<short-kebab-summary>`. Pull request titles: Conventional Commits, with an area as the scope where it fits.
- Each pull request addresses one sub-issue: `Closes #<number>` from the one that completes it, `Refs #<number>` from an earlier one.
- Verification commands: none yet; the sub-issue "Scaffold the repository, dev environment and CI" in `v0.1.0` establishes them.
