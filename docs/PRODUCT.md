# Parcel Desk — Product Specification

Parcel Desk is the shared sample shop and message contract for the Grovework Labs projects: one small Python pickup-shop application that coding agents edit, the JSON Schemas and examples for the five messages that cross project boundaries, and the glossary and seed file that keep every sample application describing the same shop, all released together as git tags that each project pins and checks itself against.

## Problem

Grovework Labs is seven repositories maintained by one developer. Three of them, Latticevine, Briarhedge and Twinseed, must agree on what a receipt preview, a checker's verdict and a graded attempt look like. Without one shared copy, things go wrong in specific ways.

From the owner's brief:

- Latticevine, Briarhedge and Twinseed each planned to build their own Parcel Desk and their own copy of the shared records. Three copies drift.
- A field renamed in one repository becomes a silent mismatch in another, found only when an end-to-end run fails.
- Briarhedge's checker and Latticevine's verifier must read the same checkout. Two copies of the application mean two different answers to "does the patch pass?".
- A duplicate preview must mean the same thing to the writer that refuses it and to the grader that counts it.
- Six sample applications, in different stacks, each describe the shop in their own words, so a reviewer reads six descriptions of one shop.

The same failures appear in comparable projects. The following are drawn from the research, for the owner to confirm at Gate 1:

- **RealWorld:** three copies of one API spec (the README, an OpenAPI file and a test collection) disagreed about the registration endpoint after one of them changed. [realworld#626](https://github.com/realworld-apps/realworld/issues/626)
- **RealWorld:** implementations copy the shared tests by hand, and "once the API spec evolves, there's really no way for me as an implementation maintainer to find out". [realworld#905](https://github.com/realworld-apps/realworld/issues/905)
- **RealWorld:** a shared test rejected valid data, in this case RFC 3339 timestamps with a `+00:00` offset. [realworld#832](https://github.com/realworld-apps/realworld/issues/832)
- **SWE-bench:** in the SWE-bench Verified review, 61.1% of the samples annotated were flagged for unit tests that "may unfairly mark valid solutions as incorrect". [Introducing SWE-bench Verified](https://openai.com/index/introducing-swe-bench-verified/)

## Users

Each user needs one or two things from Parcel Desk.

- **Coding agents** edit the application inside a Latticevine workflow or a Twinseed attempt. They need a checkout that holds only the application, small enough to understand, with tests that check what the task states and nothing it does not.
- **Project maintainers** of Latticevine, Briarhedge and Twinseed pin a tag. They need to verify their own conformance in their own CI: one command that checks their pinned copy, and a list of cases their own reader must accept or deny. They also need a change log that names each message a release changes, before they move their pin.
- **Sample-application authors** build Sproutmill's, Glass Canopy's and Rootloom's own sample applications in other stacks. They need one seed file and one glossary to check their data and wording against, readable without code from another project.
- **Reviewers**, including people reading the portfolio, need one description of the shop and one written rule for changing a shared message.

## Product model and scope

Parcel Desk is open source under the MIT license, released only as git tags of this repository and pinned by tag or commit. There is no package, registry or hosted service, and no editions.

`v1.0.0` includes:

- **The sample application:** a small Python pickup shop with orders, pickup locations and their time zones, collection, receipts and returns. It stores data in a single SQLite file and has an order API and a receipt.
- **The nickname fixture:** a base application without the collection nickname, a three-step plan (store the nickname, return it from the order API, show it on the receipt), one check per step, and a reference patch. The checks fail at the base and pass on the patch.
- **The five messages:** a JSON Schema and example files for each. Briarhedge decides the checker response and the preview request with its answers. Twinseed decides the preview listing, the attempt record and the governance case. This repository records each shape; the deciding project proposes every change.
- **The schema test,** which any repository runs against its pinned copy, and **a cases file** listing every example with the outcome a reader must give it, accept or deny, for each consumer's own reader.
- **The glossary** (Markdown) and **the seed file** (JSON) of locations and orders.
- **The dated pricing table** that Glass Canopy and Twinseed read, added in `v0.2.0`.
- **A change log** naming each affected message, and **conformance instructions** for consumers.

The road to `v1.0.0` follows the build guide:

- `v0.1.0`: the trio pins the first tag and passes the schema test.
- `v0.2.0`: the messages are revised against the first real path through Latticevine's adapter and Briarhedge's gateway, and the pricing table is added.
- `v1.0.0-rc.1`: the five messages are frozen once Twinseed's six cases pass against the real adapters.
- `v1.0.0`: tagged with the trio. A clean clone of each trio repository passes against the tag.

After `v1.0.0`, each of the following is a minor release under the same rules:

- Sproutmill's environment message, decided by Twinseed;
- the seed checks for the three extension applications.

A per-language reader library, a reusable CI action for consumers, and an HTTP server for the application are not planned. Each waits for a named consumer's need.

## Guarantees

These six hold at every tag. Each has a check in this repository's CI. Where a check cannot see everything (which fields grant permission, whether a field's meaning changed), the pull request template asks the reviewer.

1. **No message changes shape under its version marker.** Under one marker, compared with the previous tag:
   - no field is removed or renamed;
   - no field's type changes;
   - no field becomes required;
   - no listed value is removed.

   Every example released under the marker still validates, read strictly with undeclared properties rejected at every level, and every declared field appears in at least one example. A change that breaks any of these needs a new marker.
2. **An unknown field is ignored, and an unknown value never grants permission.**
   - Every accepted example still validates with an unknown property added at any level.
   - Each field that can grant permission has a deny example. It carries a reserved unknown value that no schema may ever list.
   - The cases file tells every reader to deny it.
3. **Every digest has one form.** Every digest in every schema, example and the seed is `sha256:` followed by 64 lowercase hexadecimal characters. A digest of bytes held in this repository matches those bytes.
4. **The nickname fixture proves itself.** Each of its three checks fails on the base application with a test failure, not an error, a skip or a missing report. Each passes once the reference patch is applied.
5. **An agent's checkout holds only the application, and the application runs from it alone.**
   - The export of the application directory at a tag contains no message schema, example, glossary, seed, or fixture plan, check or reference patch.
   - It installs from its own lock file and passes its own tests.
6. **The seeded receipt matches the example on any machine.**
   - Seeding the application at a tag from the seed file and rendering the receipt for the seeded order gives the receipt in the example Briarhedge reads, byte for byte.
   - Zone rules come from the application's pinned time zone data, not from the machine.

## Architecture and data model

The repository holds three parts side by side. Only the application is ever handed to an agent.

```mermaid
flowchart LR
    subgraph tag["parcel-desk at a tag"]
        App["app/<br>Parcel Desk application"]
        Contract["contract/<br>schemas, examples, cases file,<br>glossary, seed, schema test"]
        Fixture["fixtures/nickname/<br>plan, checks, reference patch"]
    end
    Contract -- "seeds it, renders the receipt" --> App
    Fixture -- "runs its checks against" --> App
    App -- "git archive &lt;tag&gt;:app" --> Agent["An agent's checkout"]
    Contract -- "pinned tag" --> Trio["Latticevine, Briarhedge and Twinseed CI"]
    Contract -- "pinned tag" --> Ext["Extension sample applications"]
```

- **`app/`, the application,** owns the shop's behaviour and its database. It imports nothing from `contract/` or `fixtures/`. It is complete when exported alone: its own project file and lock file, its own tests, and its migrations.
- **`contract/`, the contract,** owns:
  - the five message schemas with their examples;
  - the cases file;
  - the glossary and the seed file;
  - from `v0.2.0`, the dated pricing table;
  - the schema test, which consumers run without the application.

  This repository's own CI also seeds the application and renders the receipt, for guarantee 6.
- **`fixtures/nickname/`, the fixture,** owns the plan, the three checks and the reference patch. The checks run, with their own configuration, against an exported application; they are never in an agent's checkout.
- **A harness makes an agent's checkout by exporting `app/` from its own clone of the pinned tag.** The clone stays outside the agent's sandbox. The repository is public, so the fixture is demonstration material, never a held-out test.
- **This repository depends on no Grovework Labs project.** Every other project depends on a tag of it, recorded with the tag's commit.

### The application's data

The application keeps its data in one SQLite file of `STRICT` tables. The file changes only through numbered SQL migration files, each applied in one transaction together with the recorded migration number.

- `locations`: a pickup location, with its IANA time zone name.
- `orders`: an order for collection at one location, with its status and the times it was placed and became ready. Every time is stored in UTC and shown in the location's time zone.
- `collections`: the record that an order was collected, and when.
- `returns`: an order, or part of one, brought back, with its reason and time.
- **Receipts** are rendered from an order and its collection, not stored.

Amounts, where the application has them, are whole minor units, so that rounding is a rule written in code rather than a floating-point accident. The base has no collection nickname. The fixture's first step adds it as one new migration.

### The contract's data

- **Messages.** Each message has a directory per major version, holding:
  - its schema;
  - accepted examples, append-only once released;
  - deny examples, each setting a permission-bearing field to a reserved unknown value.

  `contract/cases.json` lists every example with the outcome a reader must give it.

  Each message carries a version marker naming the message and its major version. The marker changes only on an incompatible change. Additive changes ship in a minor release, and readers move their pin before a writer sends a new field.
- **Proposed conventions.** These are proposed defaults that each deciding project confirms or replaces in its first schema change:
  - snake_case field names;
  - a marker of the form `<message>/v<major>`;
  - timestamps in RFC 3339 UTC with `Z`.
- **What each message holds.** The deciding project settles the fields; the build guide fixes what is known so far:
  - the checker response carries a verdict, and an unrecognised verdict denies;
  - the preview listing publishes operation ID, preview ID and patch digest from committed state.
- **Identifiers.** Each identifier has one role. A trace ID is for inspection only and never controls a retry. An operation ID controls retries. Task and run IDs identify Twinseed's work, and one task may have several runs.
- **The seed** is one JSON file of locations and orders with invented names, and it has its own schema. The glossary defines every term the messages and the seed use.

## Non-goals for v1.0.0

- A real shop, a product, or a reusable commerce template. A feature is added to the application only when a named task or demo needs it.
- Twinseed's task patches, acceptance tests or reference solutions. They stay in Twinseed; only the nickname fixture's own reference patch lives here.
- Deciding a message's shape. The project named in the build guide decides it; this repository records it.
- A schema registry, or a package for any language, PyPI included.
- An HTTP server or web interface for the application. The order API is the application's Python interface and command line.
- A reusable CI action or a reader library for consumers. Consumers run the schema test from their pinned copy and feed the cases file to their own reader.
- Any service, account, network access or model at run time or in tests. Everything runs from a clone.
- Real personal data. Every name and order in the seed is invented.
