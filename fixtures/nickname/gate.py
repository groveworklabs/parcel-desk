"""The fixture gate: each nickname check fails at the base and passes with the patch.

    python fixtures/nickname/gate.py        (or: make fixture-gate)

The gate exports the committed application with `git archive HEAD:app` twice
and applies reference.patch to the second copy. It then runs each check
against both copies through run_check.py and reads the check's JUnit report,
never its exit status.

- At the base, a report must hold exactly one test case, and that case must
  fail. An error (such as an application that cannot be imported), a skip,
  or an empty, malformed or missing report fails the gate.
- With the patch, a report must hold exactly one test case, and it must pass.
"""

import io
import subprocess
import sys
import tarfile
import tempfile
import xml.etree.ElementTree as ElementTree
from pathlib import Path

from run_check import NAMES, run_check

FIXTURE = Path(__file__).resolve().parent
ROOT = FIXTURE.parent.parent
PATCH = FIXTURE / "reference.patch"


def outcome(report: Path, check: str) -> str:
    """What a check's report says of its one test case.

    "passed", "failure", "error" or "skipped", or why the report says
    nothing the gate can use.
    """
    try:
        suites = list(ElementTree.parse(report).getroot().iter("testsuite"))
    except (OSError, ElementTree.ParseError):
        return "no readable report"
    if [suite.get("name") for suite in suites] != [check]:
        return f"not one suite named {check}"
    cases = list(suites[0].iter("testcase"))
    if len(cases) != 1:
        return f"{len(cases)} test cases, not one"
    tags = {child.tag for child in cases[0]}
    return next(
        (tag for tag in ("error", "skipped", "failure") if tag in tags), "passed"
    )


def export(destination: Path) -> None:
    archive = subprocess.run(
        ["git", "archive", "--format=tar", "HEAD:app"],
        cwd=ROOT,
        capture_output=True,
        check=True,
    ).stdout
    with tarfile.open(fileobj=io.BytesIO(archive)) as tar:
        tar.extractall(destination, filter="data")


def gate(scratch: Path) -> list[str]:
    """Run the gate in an empty scratch folder and return its problems."""
    base, patched = scratch / "base", scratch / "patched"
    export(base)
    export(patched)
    applied = subprocess.run(
        ["git", "apply", "--whitespace=error", str(PATCH)],
        cwd=patched,
        capture_output=True,
        text=True,
        check=False,
    )
    if applied.returncode != 0:
        return [f"the reference patch does not apply cleanly: {applied.stderr.strip()}"]

    problems = []
    for name in NAMES:
        for application, expected in ((base, "failure"), (patched, "passed")):
            report = scratch / f"{name}.{application.name}.xml"
            try:
                run_check(name, application, report)
            except SystemExit as error:  # the application could not be installed
                print(error, file=sys.stderr)
            found = outcome(report, name)
            print(f"{name:16} {application.name:8} {found}")
            if found != expected:
                problems.append(
                    f"{name} on the {application.name} application:"
                    f" {found}, where the gate needs {expected}"
                )
    return problems


def main() -> int:
    with tempfile.TemporaryDirectory() as scratch:
        problems = gate(Path(scratch))
    for problem in problems:
        print(f"fixture gate: {problem}", file=sys.stderr)
    print("fixture gate: " + ("FAILED" if problems else "passed"))
    return 1 if problems else 0


if __name__ == "__main__":
    raise SystemExit(main())
