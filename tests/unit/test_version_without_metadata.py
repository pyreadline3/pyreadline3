"""A copy of the package without its metadata still imports."""

import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

import pyreadline3

SOURCE = Path(pyreadline3.__file__).resolve().parent


@pytest.mark.skipif(sys.platform != "win32", reason="Windows only")
def test_import_without_installed_metadata(tmp_path: Path) -> None:
    shutil.copytree(
        SOURCE, tmp_path / "pyreadline3", ignore=shutil.ignore_patterns("__pycache__")
    )
    shutil.copy(SOURCE.parent / "readline.py", tmp_path / "readline.py")
    code = (
        f"import sys; sys.path.insert(0, {str(tmp_path)!r});"
        " import readline, pyreadline3; print(pyreadline3.__version__)"
    )
    result = subprocess.run(
        [sys.executable, "-S", "-I", "-c", code],
        cwd=tmp_path,
        env={"USERPROFILE": str(tmp_path), "SYSTEMROOT": os.environ["SYSTEMROOT"]},
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stderr[-300:]
    assert result.stdout.strip() == "0+unknown"
