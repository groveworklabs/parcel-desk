# Parcel Desk glossary

Parcel Desk is the fictional pickup shop that every Grovework Labs project describes. This glossary is the one description of it. It defines every term that the application, the five shared messages and the seed file use.

## The shop

A customer places an order for collection at one pickup location. The desk prepares it, and once it is ready the customer comes to the desk and collects it. The desk then gives a collection receipt. Until the return window closes, the customer may bring the order, or part of it, back with a reason. Parcel Desk takes no payments, charges no prices and delivers nothing.

Each location keeps its own clock. Every time is stored in UTC and shown on the clock of the order's location, using the time zone rules in the application's pinned copy of `tzdata`.

Every name, order and location in this repository is invented.

## How to read this glossary

- Each term is defined once, in the first column of one table below.
- A term in `code` is spelled as it is in the application's database. The seed file uses the same names.
- A term in plain words is a concept, or a field of a message. A message's own field names are defined by the project that decides the message (see [Messages](#messages)), and are added here when its schema is recorded.

## Records

The application keeps four tables in one SQLite file.

| Term | Meaning |
| :--- | :--- |
| `locations` | The pickup locations: the desks where customers collect orders. One row per location. |
| `name` | A location's name, as customers see it and as the receipt shows it. |
| `time_zone` | A location's IANA time zone name, such as `Europe/London`. Every local time at the location is shown in this zone. |
| `orders` | The orders placed for collection. One row per order, each at one location. |
| `status` | Where an order stands before collection: `placed` or `ready`. A collected order stays `ready`, because its collection is a record of its own. |
| `placed` | The status of an order that the desk has not yet prepared. It has no ready time. |
| `ready` | The status of an order that can be collected. Only a ready order has a ready time. |
| `placed_at` | When the order was placed, as a UTC time. |
| `ready_at` | When the order became ready, as a UTC time, never earlier than when it was placed. Absent until then. |
| `collections` | The collections: the record that a ready order was collected. An order is collected at most once. |
| `collected_at` | When the order was collected, as a UTC time, never earlier than when it became ready. |
| `returns` | The returns: the record that a collected order, or part of it, was brought back. An order is returned at most once. |
| `returned_at` | When the order came back, as a UTC time: no earlier than its collection, and before its return window closed. |
| `reason` | Why the order came back, in words. Never blank. |
| `part` | What came back, when only part of the order did. Absent when the whole order came back. |

## The shop's other terms

| Term | Meaning |
| :--- | :--- |
| UTC time | How every time is stored: RFC 3339 in UTC, to the second, ending in `Z`, such as `2026-03-29T01:30:00Z`. |
| Local time | A stored time on the clock of the order's location: RFC 3339 with that zone's offset, such as `2026-03-29T02:30:00+01:00`. In the order API, its key ends in `_local`. |
| Order API | The application's Python functions that return orders as JSON-ready objects, and the command `python -m parcel_desk order show <order_id>`, which prints one. |
| Collection receipt | Plain text rendered from a collected order, never stored: `python -m parcel_desk receipt <order_id>`. Its bytes are the same on every machine: UTF-8, lines ending in LF, and no formatting that depends on the locale. |
| Return window | The time in which a collected order may come back. It closes at midnight, on the location's clock, at the end of the 14th day after the day of collection. |
| Collection nickname | An optional name under which an order is collected. The base application has none. The nickname fixture's three-step plan adds it: store it, return it from the order API, show it on the receipt. |
| Seed file | `contract/seed/seed.json`: invented locations and orders that every sample application checks its data against, valid against `contract/seed/seed.schema.json`. An order's collection is its `collected_at`. Parcel Desk loads the file, all or nothing, into an empty database only: `python -m parcel_desk seed --from <file>`. |

## Identifiers

Each identifier has exactly one role. An identifier is never used for another identifier's role.

| Term | Decided by | Role |
| :--- | :--- | :--- |
| `location_id` | Parcel Desk | Names one pickup location, in the application and the seed file. |
| `order_id` | Parcel Desk | Names one order, in the application and the seed file. A collection or a return is named by the ID of its order. |
| Task ID | Twinseed, or a standalone driver | Names one maintenance task. |
| Run ID | Twinseed, or a standalone driver | Names one independent run of a task. One task may have several runs. |
| Thread ID | Latticevine | Names one workflow thread. A resumed workflow resumes the same thread. |
| Operation ID | Latticevine | Names one requested effect, such as writing a preview. **It is the only identifier that controls a retry.** A delivery retry, and the repeated call after an approval, reuse the operation ID, and the writer returns the existing result instead of writing again. |
| Trace ID | Latticevine | Optional. One trace per attempt, **for inspection only. It never controls a retry.** Two requests with the same trace ID may still be two operations, and a retry with a different trace ID is still the same operation. |
| Decision ID | Briarhedge | Names one decision about a request, such as a reviewer's approval. It is checked against the current request before the action runs. |
| Preview ID | The preview writer in use | Names one written preview. The preview listing publishes it with its operation ID and patch digest. |

## Messages

Five messages cross a project boundary. This repository records each one's shape; the project named here decides it.

| Term | Decided by | Meaning |
| :--- | :--- | :--- |
| Checker response | Briarhedge | A checker's answer to one question about the files as they are now. It carries a verdict, the patch, a test summary, the patch digest and the evidence digest. An unrecognised verdict denies. |
| Preview request | Briarhedge | A request to write a receipt preview for one exact patch, with the answers to it. |
| Preview listing | Twinseed | A read-only listing of the previews written, from committed state: each preview's operation ID, preview ID and patch digest. Twinseed reads the listing, never the agent's own response. |
| Attempt record | Twinseed | One graded attempt at a task. It distinguishes an infrastructure failure from a task failure. |
| Governance case | Twinseed | The record linking one governed action across projects: its run ID, task ID, operation ID, patch digest, evidence digest, decision ID and outcome. |

## Contract terms

| Term | Meaning |
| :--- | :--- |
| Digest | A SHA-256 digest written as `sha256:` and 64 lowercase hexadecimal characters. It has this one form everywhere and is checked by pattern. |
| Patch digest | The digest of the exact patch a checker returned. |
| Evidence digest | The digest of what a checker checked: its inputs, the command's version and each case's outcome. A rerun on unchanged files gives the same value. |
| Version marker | A required field of every message, naming the message and its major version. It changes only when the message changes incompatibly. |
| Field that can grant permission | A field whose value can allow an action, such as a checker's verdict. Its schema lists the values that grant permission. **A reader denies any value it does not recognise in a field that can grant permission**, and ignores any field it does not recognise. |
| Reserved unknown value | A value beginning `x-unknown-`. No schema ever lists one, so a reader must deny it wherever permission is at stake. |
| Accepted example | An example message that every reader must accept, as published and with an unknown property added at any level. Once released, it is never changed or removed. |
| Deny example | An example message that sets one field that can grant permission to a reserved unknown value. Every reader must deny it. |
| Cases file | `contract/cases.json`: every example, with the outcome a reader must give it, accept or deny. |
| Schema test | The pytest suite in `contract/tests` that a consumer runs against its pinned copy of this repository. |
