# Changelog

Each release names every message and marker it changes. Parcel Desk ships only as git tags.

## Unreleased

- Added the `contract/` and `fixtures/nickname/` directories, each holding only a README. No message or marker is affected.
- Added `contract/glossary.md`, the one description of the shop and its terms. No message or marker is affected.
- Added the seed file, `contract/seed/seed.json`, with its schema, `contract/seed/seed.schema.json`, and the first part of the schema test, `contract/tests/test_seed_file.py`. No message or marker is affected.
- Added the **checker response**, marker `checker_response/v1`, decided by Briarhedge: schema, an accepted example for each verdict, and a deny example for an unrecognised verdict. The verdicts are `pass`, `fail`, `stale`, `missing` and `inconclusive`, and only `pass` grants permission.
- Added the **preview request**, marker `preview_request/v1`, decided by Briarhedge: schema, accepted examples of the request and of an answer for each decision, a deny example for an unrecognised decision, and the receipt example for the seeded order, `receipt-ord-1001.txt`. Only the decision `allow` means the preview was written.
- Both messages follow the conventions Briarhedge's maintainer confirmed on 15 December 2026: snake_case field names, a `message` marker of the form `<message>/v<major>`, and UTC timestamps ending in `Z`, checked by pattern.
