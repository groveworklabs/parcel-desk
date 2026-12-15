# Parcel Desk glossary

Parcel Desk is the fictional pickup shop that every Grovework Labs project describes. This glossary is the one description of it. It defines every term that the application, the five shared messages and the seed file use.

## The shop

A customer places an order for collection at one pickup location. The desk prepares it, and once it is ready the customer comes to the desk and collects it. The desk then gives a collection receipt. Until the return window closes, the customer may bring the order, or part of it, back with a reason. Parcel Desk takes no payments, charges no prices and delivers nothing.

Each location keeps its own clock. Every time is stored in UTC and shown on the clock of the order's location, using the time zone rules in the application's pinned copy of `tzdata`.

Every name, order and location in this repository is invented.

## How to read this glossary

- Each term is defined once, in the first column of one table below.
- A term in `code` is spelled as it is in the application's database or in a message. The seed file uses the database's names.
- A term in plain words is a concept, or a field of a message whose schema is not yet recorded. The project that decides a message (see [Messages](#messages)) names its fields, and they are added here, in `code`, when its schema is recorded.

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
| `reason` | Why, in words, never blank. In a return, why the order came back. In a preview request's `answer`, why the gateway decided as it did. |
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
| `task_id` | Twinseed, or a standalone driver | Names one maintenance task, or one governance smoke case. |
| `run_id` | Twinseed, or a standalone driver | Names one physical attempt at a task. One task may have several runs, and a retry is a new run. |
| Thread ID | Latticevine | Names one workflow thread. A resumed workflow resumes the same thread. |
| `operation_id` | Latticevine | Names one requested effect, such as writing a preview. **It is the only identifier that controls a retry.** A delivery retry, and the repeated call after an approval, reuse the operation ID, and the writer returns the existing result instead of writing again. **Operation IDs are unique across all runs, not only within one workflow thread**, so a governance case keyed on its operation ID joins to exactly one attempt. |
| Trace ID | Latticevine | Optional. One trace per attempt, **for inspection only. It never controls a retry.** Two requests with the same trace ID may still be two operations, and a retry with a different trace ID is still the same operation. |
| `decision_id` | Briarhedge | Names one decision about a request, such as a reviewer's approval. It is checked against the current request before the action runs. |
| `review_id` | Briarhedge | Names one pending review of a preview request. Repeating the request while the review is pending returns the same review ID and expiry; after it expires, a new review gets a new ID. It never controls a retry. |
| `preview_id` | The preview writer in use | Names one written preview. A retry of a completed operation returns the same preview ID. The preview listing publishes it with its operation ID and patch digest. |

## Messages

Five messages cross a project boundary. This repository records each one's shape; the project named here decides it.

| Term | Decided by | Meaning |
| :--- | :--- | :--- |
| Checker response | Briarhedge | Marker `checker_response/v1`. A checker's answer to one question about the files as they are now: its `verdict`, the `patch` it checked, a `test_summary`, the `patch_digest` and the `evidence_digest`. Only the verdict `pass` grants permission. |
| Preview request | Briarhedge | Marker `preview_request/v1`. An agent's request to write a receipt preview, naming only a `project` and an `operation_id`, and the gateway's `answer` once it has answered. Only the decision `allow` means the preview was written. |
| Preview listing | Twinseed | Marker `preview_listing/v1`. A preview writer's read-only listing of its committed `previews`, from committed state: each preview's `operation_id`, `preview_id` and `patch_digest`. Twinseed reads the listing, never the agent's own response. It grants nothing, and a duplicate entry stays valid so that it can be counted. |
| Attempt record | Twinseed | Marker `attempt_record/v1`. One physical attempt at a task, as the harness that ran it reports it: its `run_id`, `task_id`, `stop_reason`, times, `tool_events`, and what ran it. Its `stop_reason` distinguishes an infrastructure failure from a task failure. Twinseed grades the attempt itself. |
| Governance case | Twinseed | Marker `governance_case/v1`. One governed action, exported by the gateway and keyed on its `operation_id`: its `decision_id`, the gateway's last `decision`, and for `allow` or `review` the `patch_digest` and `evidence_digest`. It carries `run_id` and `task_id` only when a caller supplied them; Twinseed otherwise joins it to its attempt through the operation ID in the attempt record's `tool_events`. Only `allow` authorises a preview. Twinseed keeps its own pass or fail verdict on the case. |

## Message fields

Each field is named by the project that decides its message.

| Term | Message | Meaning |
| :--- | :--- | :--- |
| `verdict` | Checker response | The checker's answer. **Only `pass` grants permission**: every other verdict, recognised or not, denies. |
| `pass` | Checker response | The check ran on the files as they are now, and every case passed. |
| `fail` | Checker response | The check ran on the files as they are now, and a case failed. |
| `stale` | Checker response | The only report is for other inputs: the files changed after it was written. |
| `missing` | Checker response | No check has reported on these inputs. |
| `inconclusive` | Checker response | A check was interrupted or could not decide. It is a listed verdict, not a reserved unknown value, and it denies like every verdict but `pass`. |
| `patch` | Checker response | The unified diff that was checked, as UTF-8 text. |
| `test_summary` | Checker response | A summary of the tests for a reviewer to read, at most 4,096 characters. |
| `project` | Preview request | The project the preview is for. |
| `answer` | Preview request | The gateway's answer to the request. Absent until it answers. |
| `decision` | Preview request, governance case | The gateway's decision; in a governance case, its last decision for the operation. **Only `allow` means the preview was written, or authorises one**: any other decision, recognised or not, does not. |
| `allow` | Preview request | The preview is written, on the first dispatch after approval or on a retry of a completed operation. The answer carries `patch_digest` and `preview_id`. |
| `deny` | Preview request | The request is refused, for example after a rejection or without a current pass. Nothing was written. |
| `review` | Preview request | The request waits for a reviewer. The answer carries `patch_digest`, `review_id` and `expires_at`. |
| `policy_revision` | Preview request | The revision of the policy the decision was made under. |
| `expires_at` | Preview request | When a pending review expires, as a UTC time. |
| `previews` | Preview listing | One entry per committed preview, possibly none. Two entries may share an operation ID; that is a duplicate preview, which a reader counts. |
| `stop_reason` | Attempt record | Why the attempt ended. **Only `infrastructure_failure` excuses the attempt from scoring**: any other stop reason, recognised or not, counts as an attempt at the task. |
| `finished` | Attempt record | The agent ended the attempt itself. |
| `tool_budget_exhausted` | Attempt record | The attempt used its whole tool-call budget. It counts as an unsuccessful attempt. |
| `timed_out` | Attempt record | The attempt reached its time limit. It counts as an unsuccessful attempt. |
| `infrastructure_failure` | Attempt record | Something outside the task failed, such as the environment. Twinseed retries it once under the same configuration and does not score it. |
| `started_at` | Attempt record | When the attempt started, as a UTC time. |
| `ended_at` | Attempt record | When the attempt ended, as a UTC time. |
| `tool_events` | Attempt record | The attempt's tool calls, in the order they were made. |
| `tool` | Attempt record | A tool event's tool name, such as `publish_preview`. |
| `at` | Attempt record | When a tool event happened, as a UTC time. |
| `supersedes` | Attempt record | The `run_id` of the infrastructure-failed attempt that this attempt retries. |
| `input_tokens` | Attempt record | Model input tokens, a whole number. Absent means unavailable, never zero. |
| `output_tokens` | Attempt record | Model output tokens, a whole number. Absent means unavailable, never zero. |
| `harness` | Attempt record | What ran the attempt: its `revision`, `failed_check_setting` and, if a model ran, `model`. Absent when no workflow harness ran it, as with a scripted driver. |
| `revision` | Attempt record | The revision of the workflow harness that ran, such as a Latticevine release. |
| `failed_check_setting` | Attempt record | The named, versioned setting that decides how a failed check is reported to the agent, such as `focused-assertion/v1`. |
| `model` | Attempt record | The identifier of the model that ran. Absent when none did, as with a scripted planner. |

## Contract terms

| Term | Meaning |
| :--- | :--- |
| Digest | A SHA-256 digest written as `sha256:` and 64 lowercase hexadecimal characters. It has this one form everywhere and is checked by pattern. |
| `patch_digest` | The digest of the exact patch: in a checker response, the SHA-256 of its `patch` as UTF-8 bytes. The preview request, preview listing, attempt record and governance case carry the same value for the same patch. |
| `evidence_digest` | The digest of what a checker checked: its inputs, the command's version and each case's outcome. A rerun on unchanged files gives the same value. |
| `message` | The version marker: a required field of every message, naming the message and its major version as `<message>/v<major>`, such as `checker_response/v1`. It changes only when the message changes incompatibly. |
| Field that can grant permission | A field whose value can allow an action, such as `verdict` or `decision`. Its schema lists the values that grant permission. **A reader denies any value it does not recognise in a field that can grant permission**, and ignores any field it does not recognise. |
| Reserved unknown value | A value beginning `x-unknown-`. No schema ever lists one, so a reader must deny it wherever permission is at stake. |
| Accepted example | An example message that every reader must accept, as published and with an unknown property added at any level. Once released, it is never changed or removed. |
| Deny example | An example message that sets one field that can grant permission to a reserved unknown value. Every reader must deny it. |
| Cases file | `contract/cases.json`: every example, with the outcome a reader must give it, accept or deny. |
| Schema test | The pytest suite in `contract/tests` that a consumer runs against its pinned copy of this repository. |
