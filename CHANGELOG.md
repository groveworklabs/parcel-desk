# Changelog

Each release names every message and marker it changes. Parcel Desk ships only as git tags; [`docs/CONFORMANCE.md`](docs/CONFORMANCE.md) says how to pin one and check yourself against it.

## v0.1.0

The first release: the shared shop and its five messages, for the trio to pin. Each message's shape was decided by the project named beside it and confirmed by its maintainer on 15 December 2026.

### Messages

All five are new, each at its first marker. All five follow the conventions both deciding projects confirmed: snake_case field names, a required `message` marker of the form `<message>/v<major>`, and UTC timestamps ending in `Z`, checked by pattern.

- **Checker response**, marker `checker_response/v1`, decided by Briarhedge: schema, an accepted example for each verdict, and a deny example for an unrecognised verdict. The verdicts are `pass`, `fail`, `stale`, `missing` and `inconclusive`, and only `pass` grants permission.
- **Preview request**, marker `preview_request/v1`, decided by Briarhedge: schema, accepted examples of the request and of an answer for each decision, a deny example for an unrecognised decision, and the receipt example for the seeded order, `receipt-ord-1001.txt`. Only the decision `allow` means the preview was written.
- **Preview listing**, marker `preview_listing/v1`, decided by Twinseed: schema and accepted examples of an empty listing, one preview, and a duplicate preview, which stays valid so that a reader can count it. It grants nothing, so it has no deny example.
- **Attempt record**, marker `attempt_record/v1`, decided by Twinseed: schema, an accepted example for each stop reason, and a deny example for an unrecognised stop reason. The stop reasons are `finished`, `tool_budget_exhausted`, `timed_out` and `infrastructure_failure`, and only `infrastructure_failure` excuses an attempt from scoring. Optional `input_tokens` and `output_tokens` are absent when unavailable, never zero, and an optional `harness` records the revision, failed-check setting and model that ran.
- **Governance case**, marker `governance_case/v1`, decided by Twinseed: schema, an accepted example for each decision, and a deny example for an unrecognised decision. A case is keyed on its `operation_id` and reports the gateway's last `decision`. Only `allow` authorises a preview. `run_id` and `task_id` are optional, present only when a caller supplies them.
- **Operation IDs are unique across all runs, not only within one workflow thread,** so a governance case joins to exactly one attempt through the operation ID in that attempt's tool events. The glossary records the rule.

### Contract

- `contract/cases.json` lists every example of the five messages with the outcome a reader must give it, `accept` or `deny`.
- The schema test, `contract/tests`, applies the seven checks of ADR-0001 to every schema and example:
  1. the metaschema, and no reserved value listed;
  2. valid as published and read strictly;
  3. still valid with an unknown property at every level;
  4. every declared field and listed value in an accepted example;
  5. every deny example invalid;
  6. digests and timestamps in their one form;
  7. every example listed in the cases file exactly once.

  It also checks that every `patch_digest` in every example is the digest of a patch held here.
- `contract/glossary.md` is the one description of the shop and its terms.
- `contract/seed/seed.json` holds invented locations and orders, with its schema, `contract/seed/seed.schema.json`. Its one collected order, `ord-1001`, is the seeded order whose receipt the receipt example records.

### Application

- A Python 3.12+ pickup shop on SQLite with numbered, transactional migrations. Its tables are locations, orders, collections and returns, and zone rules come only from the pinned `tzdata`.
- The command line: `order show`, `receipt` and `seed --from`.
- Seeding from the shared seed file and rendering the seeded order's receipt gives the receipt example byte for byte, on Python 3.12, Python 3.15 and SQLite 3.37.

### Nickname fixture

- A three-step plan, `store-nickname`, `return-nickname` and `show-nickname`, with one check per step and a reference patch.
- The fixture gate, `make fixture-gate`, shows each check failing at the base and passing with the patch.
