# Changelog

Each release names every message and marker it changes. Parcel Desk ships only as git tags.

## Unreleased

- Added the `contract/` and `fixtures/nickname/` directories, each holding only a README. No message or marker is affected.
- Added `contract/glossary.md`, the one description of the shop and its terms. No message or marker is affected.
- Added the seed file, `contract/seed/seed.json`, with its schema, `contract/seed/seed.schema.json`, and the first part of the schema test, `contract/tests/test_seed_file.py`. No message or marker is affected.
- Added the **checker response**, marker `checker_response/v1`, decided by Briarhedge: schema, an accepted example for each verdict, and a deny example for an unrecognised verdict. The verdicts are `pass`, `fail`, `stale`, `missing` and `inconclusive`, and only `pass` grants permission.
- Added the **preview request**, marker `preview_request/v1`, decided by Briarhedge: schema, accepted examples of the request and of an answer for each decision, a deny example for an unrecognised decision, and the receipt example for the seeded order, `receipt-ord-1001.txt`. Only the decision `allow` means the preview was written.
- Both messages follow the conventions Briarhedge's maintainer confirmed on 15 December 2026: snake_case field names, a `message` marker of the form `<message>/v<major>`, and UTC timestamps ending in `Z`, checked by pattern.
- Added the **preview listing**, marker `preview_listing/v1`, decided by Twinseed: schema and accepted examples of an empty listing, one preview, and a duplicate preview, which stays valid so that a reader can count it. It grants nothing, so it has no deny example.
- Added the **attempt record**, marker `attempt_record/v1`, decided by Twinseed: schema, an accepted example for each stop reason, and a deny example for an unrecognised stop reason. The stop reasons are `finished`, `tool_budget_exhausted`, `timed_out` and `infrastructure_failure`, and only `infrastructure_failure` excuses an attempt from scoring. Optional `input_tokens` and `output_tokens` are absent when unavailable, never zero, and an optional `harness` records the revision, failed-check setting and model that ran.
- Added the **governance case**, marker `governance_case/v1`, decided by Twinseed: schema, an accepted example for each decision, and a deny example for an unrecognised decision. A case is keyed on its `operation_id` and reports the gateway's last `decision`. Only `allow` authorises a preview. `run_id` and `task_id` are optional, present only when a caller supplies them.
- **Operation IDs are unique across all runs, not only within one workflow thread,** so a governance case joins to exactly one attempt through the operation ID in that attempt's tool events. The glossary records the rule.
- The three Twinseed messages follow the same conventions, which Twinseed's maintainer confirmed on 15 December 2026.
- Added `contract/cases.json`, listing every example of the five messages with its outcome, `accept` or `deny`, and completed the schema test in `contract/tests`. It applies the seven checks of ADR-0001 to every schema and example: the metaschema and no reserved value listed; valid as published and read strictly; still valid with an unknown property at every level; every declared field and listed value in an accepted example; every deny example invalid; digests and timestamps in their one form; and every example listed in the cases file exactly once. No message or marker is affected.
- The schema test also checks that every `patch_digest` in every example is the digest of a patch held in this repository, and `.gitattributes` keeps every file under `contract/` and `fixtures/` at LF. No message or marker is affected.
