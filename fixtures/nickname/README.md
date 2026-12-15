# Nickname fixture

A three-step plan to add an optional collection nickname to Parcel Desk, one check per step, and the reference patch that completes the plan.

- [`plan.md`](plan.md): each step, the behaviour it adds, and its check command.
- `checks/`: the three checks, with their own `pytest.ini`. Each tests only what its step states, and none inspects the database's tables or columns.
- [`run_check.py`](run_check.py): runs one check against an application directory. It installs the application non-editably into a fresh environment and writes one JUnit report:

  ```bash
  python fixtures/nickname/run_check.py <check> <application directory> <report.xml>
  ```

- [`reference.patch`](reference.patch): a solution to the whole plan, rooted at the application's export. It applies with `git apply` at the root of `git archive <tag>:app`, and it updates the application's own tests to match.
- [`gate.py`](gate.py), run by `make fixture-gate`: checks that each check fails at the base, as a test failure, and passes with the patch. It reads only the checks' reports.

The checks run against an exported application, never from inside `app/`, and nothing here is ever copied into `app/`. The repository is public, so this fixture is demonstration material, not a held-out test.
