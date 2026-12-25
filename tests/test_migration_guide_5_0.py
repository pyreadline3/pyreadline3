"""The old places of the names which moved in 4.0 are gone, the new ones work.

The table of ``docs/project/migration-5.0.rst`` names every old and new place.
"""

import importlib
import re
import subprocess
import sys
from pathlib import Path

import pytest

GUIDE = Path(__file__).parent.parent / "docs" / "project" / "migration-5.0.rst"

if not GUIDE.exists():  # The source distribution has no docs.
    pytest.skip("the docs are not here", allow_module_level=True)

IMPORT = r"``from (\S+) import (\w+)``"
ROW = rf"   \* - {IMPORT}\n     - {IMPORT}\n"
NAMES: list[tuple[str, str, str, str]] = re.findall(
    ROW, GUIDE.read_text(encoding="utf-8")
)


def test_the_table_is_found() -> None:
    assert len(NAMES) == 21


@pytest.mark.parametrize("old, name, new, new_name", NAMES)
def test_a_name_moved(old: str, name: str, new: str, new_name: str) -> None:
    assert name == new_name
    assert not hasattr(importlib.import_module(old), name)
    assert hasattr(importlib.import_module(new), name)


@pytest.mark.parametrize("module", sorted({m for o, _, n, _ in NAMES for m in (o, n)}))
def test_each_module_imports_first(module: str) -> None:
    """The modules import each other: any of them can be the first."""
    subprocess.run([sys.executable, "-c", f"import {module}"], check=True)


def test_what_startup_files_use_stays() -> None:
    from pyreadline3 import rlmain
    from pyreadline3.lineeditor import lineobj

    assert rlmain.default_prompt == ""
    assert lineobj.kill_ring_to_clipboard is False
