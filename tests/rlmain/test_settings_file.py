"""Which settings file ``import readline`` runs, in a program of its own."""

import os
import subprocess
import sys
from pathlib import Path

import pytest

PROGRAM = "import readline; print(readline.get_history_length())"


def run(folder: Path, environment: dict[str, str]) -> str:
    """Import readline in a folder, and return the length of the history."""
    env = {
        name: value
        for name, value in os.environ.items()
        if name not in ("USERPROFILE", "HOMEDRIVE", "HOMEPATH", "HOME")
    }
    result = subprocess.run(
        [sys.executable, "-c", PROGRAM],
        cwd=folder,
        env={**env, **environment},
        stdin=subprocess.DEVNULL,
        capture_output=True,
        text=True,
        check=False,
    )
    assert (result.returncode, result.stderr) == (0, "")
    return result.stdout.strip()


def write_settings(folder: Path) -> None:
    folder.mkdir(parents=True)
    settings = folder / "pyreadlineconfig.ini"
    settings.write_text("history_length(7)\n", encoding="utf-8")


def test_the_settings_of_the_home_folder_are_run(tmp_path: Path) -> None:
    home = tmp_path / "José 日本"
    write_settings(home)
    assert run(tmp_path, {"USERPROFILE": str(home)}) == "7"
    drive, path = os.path.splitdrive(home)
    assert run(tmp_path, {"HOMEDRIVE": drive, "HOMEPATH": path}) == "7"


@pytest.mark.parametrize("home", [None, "~", "home", ".", ""])
def test_the_settings_of_the_current_folder_are_not_run(
    tmp_path: Path, home: str | None
) -> None:
    current = tmp_path / "current"
    write_settings(current / (home or "~"))
    assert run(current, {} if home is None else {"USERPROFILE": home}) == "100"


def test_the_settings_of_a_home_folder_without_a_drive_are_not_run(
    tmp_path: Path,
) -> None:
    write_settings(tmp_path / "home")
    path = os.path.splitdrive(tmp_path / "home")[1]
    assert run(tmp_path, {"HOMEPATH": path}) == "100"
