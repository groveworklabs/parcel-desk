"""Released examples are append-only: invariant 1, guarantee 1.

An example released under a marker that is still live is never changed or
removed. "Released" means present at the latest v* tag this commit contains.
A marker is live while its schema.json exists; retiring one is a deliberate,
reviewed change that removes its whole version folder.
"""

import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def git(*args: str) -> bytes:
    return subprocess.run(
        ["git", *args], cwd=ROOT, capture_output=True, check=True
    ).stdout


def latest_release() -> str | None:
    tags = git("tag", "--merged", "HEAD", "--list", "v*", "--sort=-version:refname")
    return next(iter(tags.decode("utf-8").split()), None)


def released_examples(tag: str) -> dict[str, bytes]:
    listed = git("ls-tree", "-r", "-z", "--name-only", tag, "--", "contract/messages")
    names = [
        name for name in listed.decode("utf-8").split("\0") if "/examples/" in name
    ]
    return {name: git("show", f"{tag}:{name}") for name in names}


def append_only_problems(released: dict[str, bytes], root: Path) -> list[str]:
    problems = []
    for name, data in sorted(released.items()):
        version = name.split("/examples/")[0]
        if not (root / version / "schema.json").exists():
            continue  # its marker was retired
        current = root / name
        if not current.exists():
            problems.append(f"{name} was released and has been removed")
        elif current.read_bytes() != data:
            problems.append(f"{name} was released and has been changed")
    return problems


def test_no_released_example_is_changed_or_removed() -> None:
    # A shallow clone has no tags, and would pass for the wrong reason.
    shallow = git("rev-parse", "--is-shallow-repository").decode().strip()
    assert shallow == "false", "this test needs the full history and its tags"

    tag = latest_release()
    released = released_examples(tag) if tag else {}

    assert append_only_problems(released, ROOT) == []


def test_a_changed_or_removed_example_is_reported_unless_retired(
    tmp_path: Path,
) -> None:
    live = "contract/messages/sample/v1"
    retired = "contract/messages/sample/v0"
    (tmp_path / live / "examples/accept").mkdir(parents=True)
    (tmp_path / live / "schema.json").write_text("{}", encoding="utf-8")
    (tmp_path / live / "examples/accept/kept.json").write_text("{}", encoding="utf-8")
    (tmp_path / live / "examples/accept/edited.json").write_text("[]", encoding="utf-8")
    released = {
        f"{live}/examples/accept/kept.json": b"{}",
        f"{live}/examples/accept/edited.json": b"{}",
        f"{live}/examples/deny/gone.json": b"{}",
        f"{retired}/examples/accept/old.json": b"{}",
    }

    assert append_only_problems(released, tmp_path) == [
        f"{live}/examples/accept/edited.json was released and has been changed",
        f"{live}/examples/deny/gone.json was released and has been removed",
    ]
