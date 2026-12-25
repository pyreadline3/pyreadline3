"""A copy of the package without its metadata still imports."""

import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

import pyreadline3

SOURCE = Path(pyreadline3.__file__).resolve().parent


@pytest.mark.parametrize("zipped", [False, True])
def test_import_without_installed_metadata(tmp_path: Path, zipped: bool) -> None:
    folder = tmp_path / "copy"
    ignore = shutil.ignore_patterns("__pycache__")
    shutil.copytree(SOURCE, folder / "pyreadline3", ignore=ignore)
    shutil.copy(SOURCE.parent / "readline.py", folder / "readline.py")
    path = str(folder)
    if zipped:
        path = shutil.make_archive(path, "zip", path)
        shutil.rmtree(folder)
    code = (
        f"import sys; sys.path.insert(0, {path!r});"
        " import readline, pyreadline3; print(pyreadline3.__version__);"
        " print(pyreadline3.__file__)"
    )
    result = subprocess.run(
        [sys.executable, "-S", "-I", "-c", code],
        cwd=tmp_path,
        env={"USERPROFILE": str(tmp_path), "SYSTEMROOT": os.environ["SYSTEMROOT"]},
        stdin=subprocess.DEVNULL,
        capture_output=True,
        check=False,
        text=True,
    )
    assert result.returncode == 0, result.stderr[-300:]
    version, file = result.stdout.splitlines()
    assert version == "0+unknown"
    assert file.startswith(path)
