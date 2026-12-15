# `Parcel Desk` — Roadmap to `v1.0.0`

All work toward General Availability is tracked under the single [**`v1.0.0` GitHub Milestone**](https://github.com/groveworklabs/parcel-desk/milestone/1), organized into **3 vertical phases** (`v0.1.0` → `v1.0.0`) using GitHub Parent Issues (`epic`) and native Sub-Issues.

Each phase ships runnable, tested, documented software rather than disconnected horizontal layers.

```mermaid
flowchart LR
    M1["v0.1.0 (#1)\nThe shared shop, pinned"] --> M2["v0.2.0 (#17)\nRevised against the first real path"]
    M2 --> M3["v1.0.0 (#23)\nFrozen and released with the trio"]
```

---

## Phase 1 — `v0.1.0`: The shared shop, pinned ([#1](https://github.com/groveworklabs/parcel-desk/issues/1))

**Goal:** A trio maintainer pins v0.1.0, runs the schema test and feeds the cases file to their own reader, and a harness hands an agent the Parcel Desk application with the nickname plan (estimate: 10 to 12 weeks).

### Sub-Issues
- [#2](https://github.com/groveworklabs/parcel-desk/issues/2) — Scaffold the repository, dev environment and CI
- [#3](https://github.com/groveworklabs/parcel-desk/issues/3) — Store locations and orders in SQLite
- [#4](https://github.com/groveworklabs/parcel-desk/issues/4) — Return orders from the order API and command line
- [#5](https://github.com/groveworklabs/parcel-desk/issues/5) — Collect an order and render its receipt
- [#6](https://github.com/groveworklabs/parcel-desk/issues/6) — Record a return against a collected order
- [#7](https://github.com/groveworklabs/parcel-desk/issues/7) — Write the Parcel Desk glossary
- [#8](https://github.com/groveworklabs/parcel-desk/issues/8) — Seed the application from the shared seed file
- [#9](https://github.com/groveworklabs/parcel-desk/issues/9) — Record the checker response and the preview request
- [#10](https://github.com/groveworklabs/parcel-desk/issues/10) — Record the preview listing, attempt record and governance case
- [#11](https://github.com/groveworklabs/parcel-desk/issues/11) — Build the schema test and the cases file
- [#12](https://github.com/groveworklabs/parcel-desk/issues/12) — Check the seeded receipt against the example
- [#13](https://github.com/groveworklabs/parcel-desk/issues/13) — Write the nickname plan and its three checks
- [#14](https://github.com/groveworklabs/parcel-desk/issues/14) — Add the reference patch and the fixture gate
- [#15](https://github.com/groveworklabs/parcel-desk/issues/15) — Check that the application export holds only the application
- [#16](https://github.com/groveworklabs/parcel-desk/issues/16) — Release v0.1.0 with its conformance instructions

### Exit Criteria
- Latticevine, Briarhedge and Twinseed each pin v0.1.0 by tag and commit, and the schema test passes in each one's CI.
- In this repository's CI, each of the three nickname checks fails on the base application with a test failure and passes with the reference patch applied.
- The export of app/ at v0.1.0 contains no contract or fixture file, installs from its own lock file and passes its own tests.
- The receipt for the seeded order equals the receipt example byte for byte on Python 3.12 and on Python 3.15.
- Every accepted example validates as published, read strictly, and with an unknown property added at each level; every deny example fails; every digest matches `^sha256:[0-9a-f]{64}$`.
- A field renamed in a schema on a throwaway commit makes the schema test fail.

---

## Phase 2 — `v0.2.0`: Revised against the first real path ([#17](https://github.com/groveworklabs/parcel-desk/issues/17))

**Goal:** A trio maintainer moves to v0.2.0 and sees one approved preview from the first real path through Latticevine's adapter and Briarhedge's gateway validate against it, with the dated pricing table for cost (estimate: 3 to 4 weeks once that path exists).

### Sub-Issues
- [#18](https://github.com/groveworklabs/parcel-desk/issues/18) — Compare message shapes with the previous tag
- [#19](https://github.com/groveworklabs/parcel-desk/issues/19) — Revise the checker response and preview request against the real path
- [#20](https://github.com/groveworklabs/parcel-desk/issues/20) — Revise the preview listing, attempt record and governance case against the real path
- [#21](https://github.com/groveworklabs/parcel-desk/issues/21) — Add the dated pricing table
- [#22](https://github.com/groveworklabs/parcel-desk/issues/22) — Release v0.2.0

### Exit Criteria
- One approved preview and its listing, captured from the first real path, validate against the v0.2.0 schemas.
- A pull request that renames, removes or retypes a field under an existing marker fails the shape comparison.
- The dated pricing table validates against its schema, and Glass Canopy's and Twinseed's maintainers have confirmed its shape.
- CHANGELOG.md names each message that changed and each marker that was added or retired.

---

## Phase 3 — `v1.0.0`: Frozen and released with the trio ([#23](https://github.com/groveworklabs/parcel-desk/issues/23))

**Goal:** Each trio maintainer passes their conformance tests from a clean clone against a frozen v1.0.0 tag, released with the trio (estimate: 2 to 3 weeks once Twinseed's six cases pass against the real adapters).

### Sub-Issues
- [#24](https://github.com/groveworklabs/parcel-desk/issues/24) — Freeze the messages in v1.0.0-rc.1
- [#25](https://github.com/groveworklabs/parcel-desk/issues/25) — Review the six guarantees and the security policy
- [#26](https://github.com/groveworklabs/parcel-desk/issues/26) — Publish the final conformance instructions
- [#27](https://github.com/groveworklabs/parcel-desk/issues/27) — Tag v1.0.0 with the trio

### Exit Criteria
- v1.0.0-rc.1 is tagged after Twinseed's six cases pass against the real adapters.
- contract/ at v1.0.0 is identical to contract/ at v1.0.0-rc.1.
- A clean clone of each trio repository passes against the v1.0.0 tag.
- The release checklist is complete on the day v1.0.0 is tagged.

### `v1.0.0` GA Release Checklist
- [ ] Every reader in the trio accepts each accepted case in cases.json with an unknown property added at each level, and denies each deny case.
- [ ] Every digest in every example matches `^sha256:[0-9a-f]{64}$`.
- [ ] Rebuilding the seeded application at the tag gives the receipt example byte for byte, on Python 3.12 and 3.15.
- [ ] contract/ at the tag is identical to contract/ at v1.0.0-rc.1.
- [ ] The fixture gate passes at the tag: each nickname check fails at the base with a test failure and passes with the reference patch.
- [ ] The export of app/ at the tag holds only the application and passes its own tests.
- [ ] A clean clone of each trio repository passes against the tag, pinned by tag and commit.
- [ ] CHANGELOG.md names each message changed since v0.2.0, and the conformance instructions are published.
- [ ] CI is green on the tag's commit and pip-audit reports no known vulnerability.

---

## Post-`v1.0.0` Horizons (Future)
- Sproutmill's environment message, decided by Twinseed, as a minor release.
- Seed checks for Sproutmill's, Glass Canopy's and Rootloom's sample applications, as minor releases.
- App-only tags made with git commit-tree, if a consumer needs history in an agent's checkout.
- A reusable CI action for consumers, if a consumer asks for one.
- An HTTP interface for the application, if a trio or extension demo needs one.
- Splitting the application and the contract into two repositories, if application releases force contract pins to move without a contract change.
