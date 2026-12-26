"""The tests, and pytest itself, never run the settings file of the developer."""

import os
import subprocess
import sys
from pathlib import Path

from tests.temporary_home import HOME

ROOT = Path(__file__).resolve().parent.parent


def test_the_home_folder_is_a_temporary_one() -> None:
    assert os.path.expanduser("~") == HOME


def test_pytest_does_not_run_the_settings_of_the_home_folder(tmp_path: Path) -> None:
    ran = tmp_path / "ran"
    settings = tmp_path / "pyreadlineconfig.ini"
    settings.write_text(f"open({str(ran)!r}, 'w').close()\n", encoding="utf-8")
    env = dict(os.environ, USERPROFILE=str(tmp_path))
    program = [os.path.join(os.path.dirname(sys.executable), "pytest"), "-q"]
    if not os.path.exists(program[0] + ".exe"):
        program[:1] = [sys.executable, "-m", "pytest"]
    result = subprocess.run(
        [*program, "-p", "no:cacheprovider", "tests/test_typed.py"],
        cwd=ROOT,
        env=env,
        stdin=subprocess.DEVNULL,
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, result.stdout
    assert not ran.exists()
