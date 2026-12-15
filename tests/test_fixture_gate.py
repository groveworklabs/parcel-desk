"""The fixture gate passes, and counts only a real test failure at the base."""

import io
import subprocess
import tarfile
from pathlib import Path

import pytest
from gate import ROOT, export, gate, outcome
from run_check import NAMES, run_check

CHECK = "store-nickname"


def report(body: str, suite: str = CHECK) -> str:
    return (
        '<?xml version="1.0" encoding="utf-8"?><testsuites name="pytest tests">'
        f'<testsuite name="{suite}">{body}</testsuite></testsuites>'
    )


CASE = (
    '<testcase classname="test_store_nickname" name="test_store_nickname">{}</testcase>'
)
COLLECTION_ERROR = (
    '<testcase classname="" name="test_store_nickname">'
    '<error message="collection failure"/></testcase>'
)


@pytest.mark.parametrize(
    ("written", "expected"),
    [
        (report(CASE.format('<failure message="AssertionError"/>')), "failure"),
        (report(CASE.format("")), "passed"),
        # pytest's report when the check cannot even be collected
        (report(COLLECTION_ERROR), "error"),
        (
            report(CASE.format('<failure message="x"/><error message="teardown"/>')),
            "error",
        ),
        (report(CASE.format('<skipped message="no app"/>')), "skipped"),
        (report(CASE.format("") * 2), "2 test cases, not one"),
        (report(""), "0 test cases, not one"),
        (report(CASE.format(""), suite="pytest"), "not one suite named store-nickname"),
        ("", "no readable report"),
        ("<testsuites><testsuite", "no readable report"),
        (None, "no readable report"),
    ],
    ids=[
        "failure",
        "passed",
        "collection-error",
        "failure-and-error",
        "skipped",
        "two-cases",
        "no-case",
        "wrong-suite",
        "empty",
        "malformed",
        "missing",
    ],
)
def test_outcome_reads_each_kind_of_report(
    tmp_path: Path, written: str | None, expected: str
) -> None:
    path = tmp_path / "report.xml"
    if written is not None:
        path.write_text(written, encoding="utf-8")

    assert outcome(path, CHECK) == expected


def test_a_check_that_cannot_import_the_application_is_not_a_failure(
    tmp_path: Path,
) -> None:
    broken = tmp_path / "app"
    export(broken)
    package = broken / "src" / "parcel_desk" / "__init__.py"
    package.write_text('raise ImportError("broken on purpose")\n', encoding="utf-8")
    path = tmp_path / "report.xml"

    run_check(CHECK, broken, path)

    assert outcome(path, CHECK) == "error"
    assert outcome(path, CHECK) != "failure"


def test_the_gate_passes_on_the_base_and_the_reference_patch(tmp_path: Path) -> None:
    assert gate(tmp_path) == []


def test_the_gate_fails_when_a_check_passes_at_the_base(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Hand the gate a base that already has the patch: every check then
    # passes at the base, which the gate must refuse.
    def export_with_patch_as_base(destination: Path) -> None:
        export(destination)
        if destination.name == "base":
            subprocess.run(
                ["git", "apply", str(ROOT / "fixtures/nickname/reference.patch")],
                cwd=destination,
                check=True,
            )

    monkeypatch.setattr("gate.export", export_with_patch_as_base)

    assert gate(tmp_path) == [
        f"{name} on the base application: passed, where the gate needs failure"
        for name in NAMES
    ]


def test_the_reference_patch_applies_cleanly_at_the_root_of_the_export(
    tmp_path: Path,
) -> None:
    archive = subprocess.run(
        ["git", "archive", "--format=tar", "HEAD:app"],
        cwd=ROOT,
        capture_output=True,
        check=True,
    ).stdout
    with tarfile.open(fileobj=io.BytesIO(archive)) as tar:
        tar.extractall(tmp_path, filter="data")

    subprocess.run(
        ["git", "apply", "--check", "--whitespace=error"]
        + [str(ROOT / "fixtures/nickname/reference.patch")],
        cwd=tmp_path,
        check=True,
    )
