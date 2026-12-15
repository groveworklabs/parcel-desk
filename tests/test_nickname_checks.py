"""The nickname checks run as the plan says, and fail on the base application.

Each check runs through fixtures/nickname/run_check.py against `git archive
HEAD:app`, installed non-editably. Its report must name one suite after the
check and hold exactly one test case, and at the base that case must fail
with a test failure, not an error or a skip.
"""

import io
import subprocess
import sys
import tarfile
import xml.etree.ElementTree as ElementTree
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
FIXTURE = ROOT / "fixtures" / "nickname"
CHECKS = ["store-nickname", "return-nickname", "show-nickname"]


@pytest.fixture(scope="module")
def base(tmp_path_factory: pytest.TempPathFactory) -> Path:
    """The committed application, exported as a harness exports it."""
    export = tmp_path_factory.mktemp("base") / "app"
    archive = subprocess.run(
        ["git", "archive", "--format=tar", "HEAD:app"],
        cwd=ROOT,
        capture_output=True,
        check=True,
    ).stdout
    with tarfile.open(fileobj=io.BytesIO(archive)) as tar:
        tar.extractall(export, filter="data")
    return export


def test_the_plan_names_each_step_and_its_check_command() -> None:
    plan = (FIXTURE / "plan.md").read_text(encoding="utf-8")

    for check in CHECKS:
        assert f"## Step {CHECKS.index(check) + 1}: `{check}`" in plan
        command = f"python fixtures/nickname/run_check.py {check} <application"
        assert command in plan
        assert (FIXTURE / "checks" / f"test_{check.replace('-', '_')}.py").is_file()


def test_no_check_names_a_database_column() -> None:
    # The plan fixes behaviour, not storage: a check that inspected the
    # schema would reject a valid solution that stores the nickname elsewhere.
    for path in sorted((FIXTURE / "checks").glob("*.py")):
        source = path.read_text(encoding="utf-8")
        assert "sqlite_schema" not in source and "table_info" not in source, path
        assert "execute(" not in source, path


@pytest.mark.parametrize("check", CHECKS)
def test_each_check_fails_at_the_base_with_one_test_case(
    base: Path, tmp_path: Path, check: str
) -> None:
    report = tmp_path / f"{check}.xml"

    result = subprocess.run(
        [sys.executable, str(FIXTURE / "run_check.py"), check, str(base), str(report)],
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 1, result.stdout + result.stderr
    [suite] = ElementTree.parse(report).getroot().iter("testsuite")
    assert suite.get("name") == check
    [case] = suite.iter("testcase")
    assert [child.tag for child in case] == ["failure"]
