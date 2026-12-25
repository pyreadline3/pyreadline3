"""The package imports none of its names from their deprecated old places.

``import readline`` must not warn, so every module of the package imports
moved names from their new modules. A fresh interpreter, which turns the
``DeprecationWarning`` into an error, imports every module.
"""

import subprocess
import sys
from pathlib import Path

from tests.test_public_names import module_names


def test_every_module_imports_without_a_deprecation_warning() -> None:
    script = "import importlib\nfor name in {!r}:\n    importlib.import_module(name)"
    result = subprocess.run(
        [
            sys.executable,
            "-W",
            "error::DeprecationWarning",
            "-c",
            script.format(module_names()),
        ],
        cwd=Path(__file__).parent.parent,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        check=False,
    )
    assert result.returncode == 0, result.stdout
