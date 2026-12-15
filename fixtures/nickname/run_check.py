"""Run one nickname check against an application directory.

    python fixtures/nickname/run_check.py <check> <application directory> <report.xml>

The application is installed, non-editably, into a fresh environment, and the
check runs there with this fixture's own pytest configuration, from an empty
working directory. Nothing in the application directory can change how the
check runs or reports. The report is pytest's xunit2 JUnit XML, its suite
named after the check. The exit status is pytest's. Needs uv.
"""

import subprocess
import sys
import tempfile
from pathlib import Path

CHECKS = Path(__file__).resolve().parent / "checks"
NAMES = ("store-nickname", "return-nickname", "show-nickname")
# The checks' pytest, pinned to the version the repository locks.
PYTEST = "pytest==9.2.0"


def run_check(name: str, application: Path, report: Path) -> int:
    if name not in NAMES:
        raise SystemExit(
            f"run_check: no check {name!r}; choose from {', '.join(NAMES)}"
        )
    with tempfile.TemporaryDirectory() as scratch:
        environment = Path(scratch) / "environment"
        python = environment / "bin" / "python"
        try:
            subprocess.run(["uv", "venv", "--quiet", str(environment)], check=True)
            subprocess.run(
                ["uv", "pip", "install", "--quiet", "--python", str(python)]
                + [str(application.resolve()), PYTEST],
                check=True,
            )
        except subprocess.CalledProcessError as error:
            raise SystemExit(
                f"run_check: cannot install {application}: {error}"
            ) from None
        work = Path(scratch) / "work"
        work.mkdir()
        return subprocess.run(
            [str(python), "-P", "-m", "pytest", "-q"]
            + ["-c", str(CHECKS / "pytest.ini"), "--rootdir", str(CHECKS)]
            + ["-o", f"junit_suite_name={name}", f"--junitxml={report.resolve()}"]
            + [str(CHECKS / f"test_{name.replace('-', '_')}.py")],
            cwd=work,
            check=False,
        ).returncode


if __name__ == "__main__":
    if len(sys.argv) != 4:
        raise SystemExit(__doc__.strip().splitlines()[2].strip())
    raise SystemExit(run_check(sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3])))
