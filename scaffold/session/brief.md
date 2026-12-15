# Brief

The owner's brief for `groveworklabs/parcel-desk`, copied verbatim, followed by the questions asked in Stage 1 with the owner's answers, the confirmed playback and the owner's confirmation.

`README.md`, as the repository was created, begins with `<!-- scaffold:template-readme -->`: it is Scaffold's own README and not part of the brief.

## Where the brief came from

The brief is in three parts. Parts 1 and 2 are files the owner keeps outside this repository, in `/Users/fooli/Documents/Grovework Labs/`, which is not under git. Each is copied below without any change, inside a four-backtick fence so that its own headings and code fences stay as written.

1. **This repository's brief:** the whole of `portfolio-briefs/brief-parcel-desk.md`, approved by the owner on 14 December 2026.
2. **The cross-project decisions this repository serves:** three sections of `flagship-build-guide.md` (dated 14 December 2026), in the guide's order: "Build in dependency order", "Agree on a small contract in stage 1" and "Extend the portfolio after the trio". The guide's other sections are not part of this brief.
3. **The owner's decisions, passed on with the task:** the message that started this first session came from another agent session, in which the owner worked through how the seven Grovework Labs repositories fit together on 14 December 2026. Its lists of what the owner has already decided and what is left open are copied from that message.

## Part 1: `portfolio-briefs/brief-parcel-desk.md`

````markdown
---
name: Parcel Desk
portfolio: Grovework Labs
repo: https://github.com/groveworklabs/parcel-desk
---

# Project brief — Parcel Desk, the shared sample application and contract

Grovework Labs · Shared support · Python, JSON Schema and pytest · 14 December 2026

## Summary

Parcel Desk is the fictional pickup shop that every Grovework Labs demo uses. This repository holds the one copy of everything that must be identical across projects. That is the Python sample application the flagship trio’s agents edit, the JSON messages the projects exchange, and the glossary and seed data that keep six sample applications describing the same shop. It depends on no project. Each project pins a tag and checks itself against it.

**Problem.** Latticevine, Briarhedge and Twinseed each planned to build their own Parcel Desk and their own copy of the shared records. The gateway’s checker and the workflow’s verifier must read the same checkout. A duplicate preview must mean the same thing to the writer that refuses it and the grader that counts it. Three copies drift, and a field renamed in one repository becomes a silent mismatch in another.

## Goals and non-goals

**Goals**

- Give the trio one Python application to pin, with a nickname fixture whose checks fail at the base and pass on a reference patch.
- Hold one authoritative schema and example set for each message that crosses a project boundary.
- Keep six sample applications in different stacks describing the same shop.
- Let any consumer verify its conformance in its own CI without code from another project.

**Non-goals**

- Becoming a real shop, a product or a reusable commerce template.
- Holding Twinseed’s task patches, acceptance tests or reference solutions.
- Hosting a schema registry or publishing a package per language.
- Deciding a message’s shape. The project named in the build guide decides it. This repository records it.

## Users and use cases

| User | Use case |
| --- | --- |
| Coding agent | Edit the sample application inside a Latticevine workflow or a Twinseed attempt |
| Project maintainer | Pin a tag, run the schema test and learn that a message changed before a release does |
| Sample-application author | Check an extension’s Parcel Desk data against the seed file |
| Reviewer | Read one glossary in place of six descriptions of the shop |

## MVP scope and contract rules

v0.1.0 ships four parts.

| Part | Holds | Rule |
| --- | --- | --- |
| Sample application | A small Python pickup shop with orders, pickup locations and their timezones, collection, receipts and returns | Stays small. Twinseed builds each task as a patch against a pinned tag |
| Nickname fixture | A base without the collection nickname, a three-step plan to store it, return it from the order API and show it on the receipt, and one check per step | The checks fail at the base and pass on the reference patch |
| Messages | A JSON Schema and example files for five messages. Briarhedge decides the checker response and the preview request with its answers. Twinseed decides the preview listing, the attempt record and the governance case | One schema test validates every example |
| Glossary and seed | One description of the shop and its terms, and one JSON seed file of orders and locations | Every sample application checks its data against the seed |

Readers ignore unknown fields and never treat an unknown value as permission. Each message carries a version marker that changes only on an incompatible change. Additive changes ship in a minor release, and readers upgrade their pin before a writer starts sending a new field. Write every digest as `sha256:<hex>`. Give each identifier one role. A trace ID is for inspection and an operation ID controls retries.

**Outputs.** Tagged releases, a schema test any repository can run against its pinned copy, a reference patch for the nickname fixture and a change log that names each affected message.

### Demo to build first

Tag v0.1.0. Pin it in Latticevine, Briarhedge and Twinseed and run the schema test in each repository’s CI.

Then break three things on purpose. Add an unknown field to an example and show that every reader still accepts it. Change a verdict to an unknown value and show that the gateway’s reader denies it. Rename a field in a schema without changing its version marker and show the schema test failing in all three repositories before any release.

Run the nickname plan’s three checks against the base and against the reference patch. The base fails them and the reference passes them. Seed the application and confirm that the receipt for the seeded order matches the example Briarhedge reads.

## Architecture and tech stack

```text
sample application ─┐
message schemas ────┼─▶ tagged release ─▶ pinned by each project ─▶ checked in that project’s CI
glossary and seed ──┘
```

Every project depends on this repository and it depends on none. A change to a message is proposed by the project that decides it and lands here first. Keep the application apart from the contract files, so that the checkout an agent edits contains only the application. The layout is for the first session to settle.

| Layer | Choice | Why |
| --- | --- | --- |
| Application | Python and pytest | Fixed by the trio. Twinseed grades with pytest and Briarhedge’s bundled checker runs the receipt test |
| Check reports | JUnit XML from each named check, in one pinned flavor | Latticevine’s verifier reads it |
| Storage | A file-based SQL database with one migration | The nickname plan needs a storage step and the fixture must run with no service. Open for the first session |
| Messages | JSON Schema 2020-12 with example files | Readable from every stack in the portfolio |
| Seed and glossary | Plain JSON and Markdown | The forms all six stacks consume without shared code |
| Distribution | Git tags, pinned by tag or commit | No registry and no package to publish |
| Verification | One schema test and the fixture’s own checks in CI | Catches a changed message before a consumer does |

## Zero-cost operations plan

- Run everything from a clone. No service, account or model is needed.
- Use synthetic data only. The seed holds invented orders and names.
- Release small and often until the trio freezes. After that, change a message only with a new version marker or an additive field.

## Milestones and roadmap to v1.0.0

Week estimates are left for the first session. The targets follow the build guide’s stages.

| Target | Work | Exit evidence |
| --- | --- | --- |
| v0.1.0 | The sample application, the nickname fixture with its reference patch, first schemas and examples for the five messages, the schema test, the glossary and the seed file | All three trio repositories pin the tag and pass the schema test |
| v0.2.0 | Revise the messages against the first real path through Latticevine’s adapter and the gateway. Add the dated pricing table | One approved preview and its listing validate against the pinned schemas |
| v1.0.0-rc.1 | Freeze the five messages once Twinseed’s six cases pass against the real adapters | No consumer needs an unreleased change |
| v1.0.0 public release | Tag with the trio. Publish the change log and the conformance instructions | A clean clone of each trio repository passes against the tag |
| After v1.0.0 | Add the environment message for Sproutmill and the seed checks for the three extension applications as minor releases | Each extension’s sample data matches the seed |

## Success criteria and portfolio signals

**v0.1.0 is done when** the base fails the nickname checks and the reference patch passes them, every example validates against its schema and a deliberately renamed field fails the schema test in each trio repository.

**v1.0.0 release gate.** Every reader in the trio accepts each example with an added unknown field and denies each example with an unknown verdict. Every digest in every example matches `sha256:<hex>`. Rebuilding the seeded application at the tag gives the same receipt as the example. No schema changes between the release candidate and the tag.

**What a hiring manager sees**

- A cross-repository contract kept in one place and enforced by tests in every consumer.
- A stated rule for changing a shared message, with the failure it prevents shown on purpose.
- One sample domain kept coherent across six stacks.

## Risks and open questions

| Risk | Mitigation |
| --- | --- |
| The sample application grows into a product | Add a feature only when a named task or demo needs it |
| Contract files end up in the checkout an agent edits | Keep them apart from the application and test that its checkout contains none |
| A schema change breaks a pinned consumer without notice | Consumers pin by tag and run the schema test. A changed message needs a new version marker or an additive field |
| The six descriptions of the shop drift | One glossary and one seed file, checked in each sample application’s CI |
| A held-out task leaks through this repository | Task patches, acceptance tests and reference solutions stay in Twinseed |

**Open question.** Should the contract and the application split into two repositories if their release cadences diverge? Revisit if application releases force contract pins to move without a contract change.

**Implementation references** · [JSON Schema specification](https://json-schema.org/specification) · [JSON Schema Test Suite](https://github.com/json-schema-org/JSON-Schema-Test-Suite) · [RealWorld specification](https://docs.realworld.show/introduction/)
````

## Part 2: `flagship-build-guide.md`, three sections

````markdown
## Build in dependency order

Each project’s first version stands alone on a pinned copy of the shared repository, so a delay in one does not block another’s first version. Two things do depend on another project: Latticevine’s gateway adapter needs Briarhedge, and Twinseed’s live study needs Latticevine’s loop. Two rules govern integration. Run one real path through the adapter and the gateway as soon as both exist. Freeze no schema until Twinseed’s six cases pass against the real adapters.

| Stage | Build | Needs | Done when |
| --- | --- | --- | --- |
| 1 | Shared repository: the Python sample application with the nickname fixture, schemas and examples for the five messages, the glossary and the seed file | Nothing | All three trio repositories pin a tag and pass the schema test |
| 2 | First versions, in any order: Latticevine v0.1.0, Briarhedge v0.1.0, and Twinseed v0.1.0 with its six cases on doubles | Stage 1 | Each standalone demo runs on the pinned shared application |
| 3 | Latticevine’s agent loop, local model adapter, failed-check setting, status command and gateway adapter. Briarhedge’s expiry, concurrency and reconciliation | Stage 2 | Each passes its own second-version exit evidence |
| 4 | One real path: adapter, gateway, checker, review, repeat call, preview and listing | Stage 3 | One approved preview flows end to end and a lost response returns the same preview ID |
| 5 | Twinseed on the real path: its six cases against the real adapters, its Latticevine adapter and the pilot on six development tasks | Stage 4 | The six cases pass and the pilot fixes repetitions and margins |
| 6 | Freeze and release in order: Briarhedge, Latticevine, then Twinseed with the held-out study on a pinned Latticevine release | Stage 5 | Each release candidate passes the six cases |
| 7 | Extensions, in any order. Each adds its hook to the trio as a minor release | Trio v1.0.0 to attach. Stage 1 alone for each standalone demo | Each attached demo runs against released trio versions |

The three roadmaps totalled 34 developer-weeks, or 35 with an integration week, before the shared repository and the single agent loop were decided. Re-estimate each roadmap when its repository is initialized. The live study also needs up to 40 hours of local inference.

## Agree on a small contract in stage 1

Keep everything shared in one repository, `groveworklabs/parcel-desk`, which depends on no project. It holds the trio’s Python sample application with the nickname fixture, versioned JSON Schemas with example files and a schema test, and a Parcel Desk glossary with one seed file. Each project pins a tag and validates the examples in its own CI. The table says which project decides each field. Five messages cross a project boundary. Briarhedge decides the checker response and the preview request with its answers. Twinseed decides the preview listing, the attempt record and the governance case. Readers ignore unknown fields and never treat an unknown value as permission. Write every digest as `sha256:<hex>`. Keep the databases private to their owners. A trace ID helps inspection. A stable operation ID controls retries. They serve different purposes.

| Field | Owner | Rule |
| --- | --- | --- |
| Task and run IDs | Twinseed or standalone driver | One task may have several independent runs |
| Thread and operation IDs | Latticevine | Resume the same thread and reuse the operation ID for a delivery retry and for the call after approval |
| Trace ID | Latticevine | Optional. One trace per attempt, for inspection only. Never use it to control a retry |
| Patch and evidence digests | Rust verifier | Recheck the actual inputs on resume. The gateway reads them from the verifier and never from the agent |
| Checker response schema | Briarhedge | Any verifier answers the gateway’s evidence question in this shape. Latticevine pins a tagged copy. An unrecognized verdict denies |
| Decision ID and policy revision | Briarhedge | Validate the reviewer’s decision against the current request |
| Preview ID and count | The preview writer in use: Briarhedge’s, or Latticevine’s bundled tool when standalone | Publish a read-only listing of operation ID, preview ID and patch digest from committed state. Twinseed reads the listing and never the agent’s response |
| Verdict and stop reason | Twinseed | Retain the underlying receipts and distinguish infrastructure failure from task failure |

## Extend the portfolio after the trio

Each of the three remaining projects has an independent demo and its own sample application in its own stack. Each checks its sample data against the shared seed file. Each attaches to the trio through one optional hook, added to the trio as a minor release after v1.0.0. The trio never depends on an extension. Live-model work in an extension runs on Latticevine’s loop.

- **Sproutmill** gives each Twinseed trial a clean workspace, a private database and a replayable patch. Twinseed decides a small environment message and keeps its own containers as the default. Sproutmill ships a provider command that answers in that message and a template for the shared Python application.
- **Glass Canopy** follows a failed browser assertion back to the tool call and server response in Langfuse. Its MCP server attaches to Latticevine’s loop as a tool server. Latticevine starts one trace per attempt and passes the trace context on each tool call. Glass Canopy and Twinseed read one dated pricing table from the shared repository.
- **Rootloom** supplies the starting context packet to Latticevine’s loop through a configured command. Its recall benchmark stays its own primary result. Its patch study runs in Twinseed as paired comparisons of each strategy against keyword search, graded by each task’s declared test command.
````

## Part 3: the owner's decisions, from the message that started this session

````markdown
**What the owner has already decided.** Present these as fixed constraints in the Stage 1 playback and do not reopen them in the research stage:

- The repository's name, that it is public, and that one repository holds both the sample application and the shared contract.
- The sample application is Python, checked with pytest.
- It holds five messages. Briarhedge decides the checker response and the preview request with its answers. Twinseed decides the preview listing, the attempt record and the governance case.
- Readers ignore unknown fields and never treat an unknown value as permission. Digests are written `sha256:<hex>`.
- Every other project pins a tag of this repository, and it depends on none of them.
- Twinseed's task patches, acceptance tests and reference solutions never live here.

Open, for you to settle through the playbook: the storage engine, the repository layout (the checkout an agent edits must contain only the application), the JUnit XML flavor, and week estimates. The brief states no license, so ask the owner.
````

## Questions and answers

Asked one at a time in Stage 1. The brief and the owner's decisions answer everything else that changes the product or the stack; the remaining details are stated as assumptions in the playback.

1. **License.** The brief states no license, and nothing in the owner's planning folder names one. Asked: which license should parcel-desk use? MIT was recommended, with Apache-2.0 as the alternative.

   The owner's answer, verbatim:

   > MIT

## Playback

Presented to the owner in Stage 1 and confirmed without changes. Items marked **Assumption** are the agent's reading, not the owner's words.

### 1. Product statement

**Parcel Desk** (`groveworklabs/parcel-desk`) is the support repository behind Grovework Labs. It holds the only copy of everything that must be identical across the projects:

- **The sample application.** A small Python pickup shop, the one that Latticevine's and Twinseed's coding agents edit. It has orders, pickup locations with their timezones, collection, receipts and returns.
- **The nickname fixture.** A base without the collection nickname, a three-step plan, one check per step, and a reference patch. The checks fail at the base and pass on the patch.
- **The messages.** JSON Schemas and example files for the five messages that cross project boundaries, plus one schema test any consumer runs against its pinned copy.
- **The glossary and seed.** One glossary and one seed file, so that six sample applications describe the same shop.

It's for:

- coding agents editing the app
- maintainers who pin a tag and learn about a changed message before a release does
- authors of sample applications checking their data against the seed
- reviewers who read one glossary

It exists because three separate copies would drift, and a field renamed in one repository becomes a silent mismatch in another. It records message shapes that Briarhedge and Twinseed decide; it never decides them itself.

### 2. What `v1.0.0` means

It's tagged together with the trio, with a published change log and conformance instructions. All of the following can be observed:

- Every reader in the trio accepts each example with an added unknown field.
- Every reader in the trio denies each example with an unknown verdict.
- Every digest in every example matches `sha256:<hex>`.
- Rebuilding the seeded application at the tag gives the same receipt as the example.
- No schema changes between `v1.0.0-rc.1` and the tag.
- A clean clone of each trio repository passes against the tag.

Its timing depends on the trio freezing, after Twinseed's six cases pass against the real adapters.

### 3. Constraints

**Fixed** (the owner's decisions and the brief's contract rules):

- **Repository:** the name `parcel-desk`; public; one repository holds both the application and the contract. The brief's question about splitting them is a later revisit.
- **Application:** Python, checked with pytest.
- **Messages:** five of them. Briarhedge decides the checker response and the preview request with its answers. Twinseed decides the preview listing, the attempt record and the governance case.
- **Reading and versioning:**
  - Readers ignore unknown fields and never treat an unknown value as permission.
  - Each message has a version marker that changes only on an incompatible change. Additive changes go in a minor release, and readers move their pin before a writer sends a new field.
  - Digests are written `sha256:<hex>`.
  - Each identifier has one role: a trace ID is for inspection, and an operation ID controls retries.
- **Dependencies:** every other project pins a tag or a commit, and this repository depends on none of them. There's no registry and no package for any language.
- **What never lives here:** Twinseed's task patches, acceptance tests and reference solutions.
- **Operation:** everything runs from a clone, with no service, account or model. All data is synthetic.
- **The agent's checkout:** it contains only the application, and a test proves that.
- **Check reports:** each named check writes JUnit XML, because Latticevine's verifier reads it.
- **Assumption:** JSON Schema 2020-12, a plain JSON seed file, a Markdown glossary and distribution by git tag are fixed, not open. The brief names them, and the owner's list of open items leaves them out.

**Open** (for research and the ADR to settle):

- The storage engine. The brief proposes a file-based SQL database with one migration. It must run with no service.
- The repository layout.
- The one JUnit XML flavor to pin.
- How a consumer's CI runs the schema test against its pinned copy, and the validator and Python version behind it.
- Week estimates. **Assumption:** weeks of 8–10 hours, the pace the build guide gives.

### 4. Distribution, license, reviewers

- A public GitHub repository, released as git tags, small and often until the trio freezes.
- **MIT**, the owner's answer.
- **Assumption:** the owner is the only reviewer, so the `Protect main` ruleset requires zero approvals.

### 5. Non-goals

- A real shop, a product or a reusable commerce template. A feature is added only when a named task or demo needs it.
- Holding Twinseed's task patches, acceptance tests or reference solutions.
- Hosting a schema registry or publishing a package per language.
- Deciding the shape of a message.

### Further assumptions

- **The nickname fixture:** its reference patch lives here, as the brief's outputs list says. It's a public demonstration task, not one of Twinseed's held-out tasks.
- **The dated pricing table (v0.2.0):** shared data under the same versioning rules, not a sixth message. Who decides its shape isn't stated; the agent assumed Twinseed, whose studies measure cost.
- **Seed checks:** until `v1.0.0`, the only application checked against the seed is this one. The extensions' seed checks and Sproutmill's environment message come after `v1.0.0` as minor releases.

## Confirmation

The owner's words, verbatim, on 14 December 2026:

> Yes, confirmed
