import subprocess
import sys


def test_help_runs_from_the_module_entry_point() -> None:
    result = subprocess.run(
        [sys.executable, "-m", "parcel_desk", "--help"],
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0
    assert result.stdout.startswith("usage: parcel_desk")
    assert result.stderr == ""
