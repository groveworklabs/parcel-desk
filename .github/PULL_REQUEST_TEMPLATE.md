## Summary
<!-- Briefly describe what this PR changes and why. -->

## Linked Issue
<!-- Use `Closes #<number>` for the sub-issue this PR completes, or `Refs #<number>` if a later PR will complete it. -->
Closes #

## Type of Change
- [ ] `feat` — New feature or capability
- [ ] `fix` — Bug fix
- [ ] `docs` — Documentation only
- [ ] `refactor` — Code change without behavior change
- [ ] `test` — Tests or fixtures
- [ ] `ci` / `chore` — Tooling, CI, or repo maintenance
- [ ] `security` — Security hardening or vulnerability fix

## Testing & Verification
<!-- Describe how you tested these changes (unit tests, integration tests, manual verification). -->
- [ ] Added/updated automated tests
- [ ] Verified locally

## Project Invariants (check all that apply)
- [ ] No released example changed; no field removed, renamed, retyped or made required under a marker (invariant 1)
- [ ] Every new field and listed value appears in an accepted example (invariant 2)
- [ ] Published schemas still accept unknown properties (invariant 3)
- [ ] Fields that can grant permission list their granting values and have an `x-unknown-` deny example (invariant 4)
- [ ] Digests and timestamps checked by pattern; digests still recompute (invariant 5)
- [ ] Each nickname check tests only its step; the fixture gate is no weaker (invariant 6)
- [ ] Nothing from `contract/` or `fixtures/` under `app/`; the export stands alone (invariant 7)
- [ ] Receipt output still deterministic (invariant 8)
- [ ] No message's meaning changed under its marker; deciding project's approval named; `CHANGELOG.md` updated
- [ ] No secrets or real personal data in code, fixtures or logs (invariant 9)
- [ ] N/A (docs or chore only)
