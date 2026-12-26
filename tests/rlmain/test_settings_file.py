"""Which settings file ``import readline`` runs, in a program of its own."""

import os
import subprocess
import sys
import warnings
from pathlib import Path

import pytest

from pyreadline3.settings_file import settings_file

PROGRAM = "import readline; print(readline.get_history_length())"


def run(folder: Path, environment: dict[str, str], *options: str) -> str:
    """Import readline in a folder, and return the length of the history."""
    env = {
        name: value
        for name, value in os.environ.items()
        if name not in ("USERPROFILE", "HOMEDRIVE", "HOMEPATH", "HOME")
    }
    result = subprocess.run(
        [sys.executable, *options, "-c", PROGRAM],
        cwd=folder,
        env={**env, **environment},
        stdin=subprocess.DEVNULL,
        capture_output=True,
        text=True,
        check=False,
    )
    assert (result.returncode, result.stderr) == (0, "")
    return result.stdout.strip()


def write_settings(
    folder: Path, name: str = "pyreadlineconfig.ini", length: int = 7
) -> None:
    folder.mkdir(parents=True, exist_ok=True)
    (folder / name).write_text(f"history_length({length})\n", encoding="utf-8")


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


def test_pyreadlinerc_goes_before_the_old_name(tmp_path: Path) -> None:
    write_settings(tmp_path / "home", "pyreadlinerc.py", 8)
    environment = {"USERPROFILE": str(tmp_path / "home")}
    assert run(tmp_path, environment) == "8"
    write_settings(tmp_path / "home")
    assert run(tmp_path, environment) == "8"


def test_the_variable_names_the_only_settings_file(tmp_path: Path) -> None:
    write_settings(tmp_path / "home", "pyreadlinerc.py", 8)
    write_settings(tmp_path / "José 日本", "mine.txt", 9)
    home = {"USERPROFILE": str(tmp_path / "home")}
    named = str(tmp_path / "José 日本" / "mine.txt")
    assert run(tmp_path, {**home, "PYREADLINERC": named}) == "9"
    assert run(tmp_path, {**home, "PYREADLINERC": named + ".missing"}) == "100"
    assert run(tmp_path, {**home, "PYREADLINERC": ""}) == "8"


def test_the_variable_can_name_the_home_folder(tmp_path: Path) -> None:
    write_settings(tmp_path / "home" / "settings", "mine.py", 9)
    environment = {"PYREADLINERC": "~/settings/mine.py"}
    assert run(tmp_path, {**environment, "USERPROFILE": str(tmp_path / "home")}) == "9"


@pytest.mark.parametrize("named", ["mine.py", ".\\mine.py", "~\\mine.py", "C:mine.py"])
def test_a_relative_path_in_the_variable_is_not_run(tmp_path: Path, named: str) -> None:
    write_settings(tmp_path, "mine.py")
    write_settings(tmp_path / "~", "mine.py")
    assert run(tmp_path, {"PYREADLINERC": named}) == "100"


def test_the_old_name_is_deprecated(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("USERPROFILE", str(tmp_path))
    write_settings(tmp_path)
    with pytest.warns(DeprecationWarning, match="rename it to pyreadlinerc.py"):
        assert settings_file() == os.path.expanduser("~/pyreadlineconfig.ini")
    write_settings(tmp_path, "pyreadlinerc.py")
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        assert settings_file() == os.path.expanduser("~/pyreadlinerc.py")


def test_import_readline_goes_on_when_warnings_are_errors(tmp_path: Path) -> None:
    write_settings(tmp_path / "home")
    environment = {"USERPROFILE": str(tmp_path / "home")}
    assert run(tmp_path, environment, "-W", "error::DeprecationWarning") == "7"
