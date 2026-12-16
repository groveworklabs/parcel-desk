# Contributing & DevOps Conventions

Welcome to `Parcel Desk`! This document establishes the repository workflow, branch naming, commit conventions, and branch protection standards used to take `Parcel Desk` cleanly to `v1.0.0` and beyond.

---

## 1. Branch Protection (`main`)

Where GitHub offers rulesets to this repository, the `main` branch is protected by an active GitHub Repository Ruleset (**Protect main**) and these settings; `SECURITY.md` lists any protection GitHub does not offer it:

- **Pull Requests required:** Direct pushes to `main` are blocked; every change lands via a PR.
- **Linear history enforced:** Merge commits are disabled; **Squash & Merge** is the default (using the PR title as the commit subject), with Rebase & Merge available when multi-commit history is intentional.
- **Force pushes & deletions blocked:** `main` cannot be force-pushed or deleted.
- **Required status checks:** `PR Conventions` and `Secret scan` from the first session, and the `CI` workflow's `Lint`, `Test (Python 3.12)`, `Test (Python 3.15)`, `Test (Python 3.12, SQLite 3.37)`, `Build` and `Audit`. CodeQL runs on every pull request, on `main` and weekly, and reports to the Security tab; it is not a required check, so a CodeQL outage cannot block a merge.
- **Conversation resolution:** All PR review threads must be resolved prior to merge.
- **Auto-delete head branches:** Merged PR branches are deleted automatically on GitHub.

---

## 2. Branch Naming Convention

All feature and maintenance branches must follow:

```text
<type>/<issue-number>-<short-kebab-summary>
```

For small maintenance or documentation changes that have no sub-issue, and only for those, `<issue-number>-` is omitted:

```text
<type>/<short-kebab-summary>
```

A pull request from such a branch closes no issue.

### Allowed Prefixes (`<type>`)

| Prefix | Purpose |
| :--- | :--- |
| `feat/` | New user-facing feature or capability |
| `fix/` | Bug fix |
| `docs/` | Documentation-only changes |
| `chore/` | Tooling, dependencies, repo hygiene |
| `refactor/` | Code restructuring without behavior change |
| `test/` | Adding or improving tests / fixtures |
| `ci/` | GitHub Actions and automation workflows |
| `perf/` | Performance and throughput improvements |
| `security/` | Security fixes and hardening |
| `release/` | Release preparation branches |

> Automated dependency bots (`dependabot/*`, `renovate/*`) are automatically exempted by CI.

**Examples:**

- `chore/2-scaffold-repository-and-ci`: the scaffold sub-issue
- `feat/3-store-locations-and-orders`: the sub-issue "Store locations and orders in SQLite"
- `test/14-reference-patch-and-fixture-gate`: the sub-issue "Add the reference patch and the fixture gate"
- `fix/29-refuse-a-return-after-the-window`: a later bug fix with its own sub-issue
- `docs/clarify-conformance-instructions`: a documentation change with no sub-issue; its pull request closes no issue
- `release/16-release-v0.1.0`: the release sub-issue "Release v0.1.0 with its conformance instructions"

---

## 3. Commit Messages & PR Titles (Conventional Commits)

PR titles and squash commit messages must follow [Conventional Commits](https://www.conventionalcommits.org/):

```text
<type>(<optional-scope>): <concise imperative summary>
```

Allowed types: `feat`, `fix`, `docs`, `chore`, `refactor`, `test`, `ci`, `perf`, `security`, `build`, `revert`.
Use `!` before `:` (e.g., `feat(api)!: ...`) for breaking changes.

> **Enforced automatically:** The `PR Conventions` GitHub Actions workflow validates both the branch name and PR title on every pull request.

**Examples:**

- `feat(app): store locations and orders in SQLite`
- `feat(messages): add the schema test and the cases file`
- `fix(fixture): count an import error at the base as an error, not a failure`
- `docs: add the product specification and the roadmap to v1.0.0`
- `ci(devops): run the fixture gate on every pull request`
- `feat(messages)!: move the checker response to marker v2`

---

## 4. Issue & Milestone Workflow

All pre-GA work is tracked under the single **`v1.0.0`** GitHub Milestone:

- **`[v0.N.0]` Parent Issues (`epic`):** Track each vertical release phase and its exit criteria.
- **Sub-Issues:** Linked natively under their parent phase issue.
- **Linking PRs:** The pull request that completes a sub-issue uses `Closes #<number>` in its description, so merging it closes the sub-issue and updates its parent's progress; when a sub-issue needs a second pull request, the earlier one uses `Refs #<number>`.

Each sub-issue is sized for one or two focused pull requests. Each sub-issue owns one branch, named `<type>/<issue-number>-<short-kebab-summary>`. No branch carries work for two issues. Each pull request addresses exactly one sub-issue. The pull request that completes it uses `Closes #<number>`; when a sub-issue needs a second pull request, the earlier one uses `Refs #<number>`.

---

## 5. Pull Request Checklist

Before requesting review or merging a PR, verify:

1. Branch name and PR title pass the `PR Conventions` check.
2. PR links its one sub-issue with `Closes #N`, or `Refs #N` if a later PR will complete it.
3. Tests cover both happy paths and failure/edge cases, and `make lint` and `make test` pass (section 7).

4. **Parcel Desk invariants** (when the change touches `app/`, `contract/` or `fixtures/`):
   - No released example is changed or deleted. Under each marker, no field is removed, renamed, retyped or made required and no listed value is removed; otherwise the change brings a new marker (`AGENTS.md` invariant 1).
   - Each new field or listed value appears in an accepted example (invariant 2).
   - No published schema restricts unknown properties (invariant 3).
   - Each field that can grant permission lists the values that grant it and has a deny example with an `x-unknown-` value (invariant 4).
   - Digests and timestamps are checked by pattern, never by `format`, and every digest of bytes held here still recomputes (invariant 5).
   - Each nickname check tests only what its plan step states, and the fixture gate is no weaker (invariant 6).
   - Nothing from `contract/` or `fixtures/` is under `app/`, and the export of `app/` installs and passes its tests on its own (invariant 7).
   - Receipt output stays deterministic: zones from the pinned `tzdata`, times in UTC, no locale formatting, explicit `ORDER BY`, UTF-8 with LF (invariant 8).
   - Every added name, order and location is invented (invariant 9).
   - A changed message keeps its meaning under its marker, names its deciding project's approval, and has a `CHANGELOG.md` entry.

---

## 6. Versioning & Releases

`Parcel Desk` follows [Semantic Versioning 2.0.0](https://semver.org/):

- `v0.1.0` – `v0.N.0`: Vertical pre-GA phases leading to feature completion, as planned in `docs/ROADMAP.md`.
- `v1.0.0-rc.1`: Feature-complete release candidate for final testing and sign-off.
- `v1.0.0`: General Availability release with the backwards-compatibility guarantees below.

From `v1.0.0`, within each major version:

- **Messages:** each of the five messages keeps its marker's shape and meaning. No field is removed, renamed, retyped or made required, and no listed value is removed. New optional fields and new listed values arrive only in minor releases.
- **Cases file and schema test:** `contract/cases.json` keeps its format, and the documented schema-test command keeps working against a pinned copy.
- **Seed and glossary:** seed entries keep their identifiers and fields, and glossary terms keep their meaning.
- **Pricing table:** keeps its shape under the same rules as the messages.
- **Application interfaces:** the order API's JSON output, the command line's commands and options, and the receipt for the seeded order keep their shape. Briarhedge's checker and Twinseed's tasks rely on them.
- **Export and fixture:** `git archive <tag>:app` stays the way to get an agent's checkout. The nickname checks keep their names and their reports of one JUnit test case each.

A change that breaks any of these waits for the next major version and is marked with `!` in its pull request title.

---

## 7. Local Development

The repository is two uv projects: the root, for the contract and fixture tooling, and `app/`, the application. You need [uv](https://docs.astral.sh/uv/); it fetches a Python 3.12 or later if you have none. From the repository root:

| Command | What it does |
| :--- | :--- |
| `make setup` | `uv sync --locked` for the root and for `app/`. Run it once. |
| `make lint` | `uv lock --check` for both projects, then `ruff format --check`, `ruff check` and strict `mypy`. |
| `make format` | Applies ruff's formatting and safe fixes. |
| `make test` | pytest in strict mode, for the root and for `app/`. |
| `make build` | `uv build` of `app/`. |
| `make audit` | `pip-audit` of both lock files. It needs network access to PyPI. |
| `make fixture-gate` | Each nickname check against the exported base, where it must fail, and with the reference patch, where it must pass. `make test` runs it too. |

The `CI` workflow runs `make lint`, `make test` on Python 3.12 and 3.15, `make build` and `make audit` on every pull request and on `main`. It also runs `make test` on Ubuntu 22.04's SQLite 3.37.2, the oldest SQLite the application accepts. To test on 3.12 locally, run `UV_PYTHON=3.12 make test`.

**The schema test,** `contract/tests`, runs within `make test`. Consumers run it against their pinned copy with only pytest and `jsonschema` installed: `python -m pytest <pinned copy>/contract/tests`. It applies the seven checks of ADR-0001 to every schema and example. List each new example in `contract/cases.json`, under the outcome its folder names, or the test fails.

**The shape comparison,** `tests/test_message_shapes.py`, runs within `make test` but not in consumers' runs. It compares each schema with the same marker's schema at the latest `v*` tag your branch contains. It fails if a property path is removed or renamed, a type changes, a property becomes required (always, or under a condition where it never was) or a listed value is removed. Like the check that released examples stay unchanged, it needs the full history and tags, never a shallow clone.

**The fixture gate** reads each check's JUnit report, never its exit status. At the base, a check must report exactly one test case, failed: an error (such as an application that cannot be imported), a skip, or an empty or missing report fails the gate. With the patch applied, it must report exactly one test case, passed. Change a check or `fixtures/nickname/reference.patch` only so that the gate still holds.

The application's only setting is its database file path, `PARCEL_DESK_DB`; `app/.env.example` shows it. Never commit a real `.env` file.
