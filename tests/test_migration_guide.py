"""The old places of the names which moved in 3.x are gone, the new ones work.

The tables of ``docs/project/migration-4.0.rst`` name every old and new place.
"""

import importlib
import re
from pathlib import Path

import pytest

GUIDE = Path(__file__).parent.parent / "docs" / "project" / "migration-4.0.rst"

if not GUIDE.exists():  # The source distribution has no docs.
    pytest.skip("the docs are not here", allow_module_level=True)

ROW = r"   \* - ``{0}``\n     - ``{0}``\n"
IMPORT = r"from (\S+) import (\w+)"
TEXT = GUIDE.read_text(encoding="utf-8")
MODULES: list[tuple[str, str]] = re.findall(ROW.format(r"(pyreadline3[\w.]+)"), TEXT)
NAMES: list[tuple[str, str, str, str]] = re.findall(ROW.format(IMPORT), TEXT)


def test_the_tables_are_found() -> None:
    assert ("pyreadline3.error", "pyreadline3.errors") in MODULES
    assert len(MODULES) == 5
    assert len(NAMES) == 75


@pytest.mark.parametrize("old, new", MODULES)
def test_an_old_module_is_gone(old: str, new: str) -> None:
    with pytest.raises(ModuleNotFoundError):
        importlib.import_module(old)
    importlib.import_module(new)


@pytest.mark.parametrize("old, name, new, new_name", NAMES)
def test_a_name_moved(old: str, name: str, new: str, new_name: str) -> None:
    with pytest.raises(ImportError):
        exec(f"from {old} import {name}", {})
    exec(f"from {new} import {new_name}", {})


@pytest.mark.parametrize(
    "module, name",
    [
        ("pyreadline3.clipboard", "obsolete"),
        ("pyreadline3", "get_doc"),
        ("pyreadline3.console", "baseconsole"),
        ("pyreadline3.console", "console_attributes"),
        ("pyreadline3.console.ansi_writer", "write_color_old"),
        ("pyreadline3.lineeditor.lineobj", "show_pos"),
        ("pyreadline3.lineeditor.lineobj", "test_positioner"),
    ],
)
def test_code_without_a_use_is_gone(module: str, name: str) -> None:
    assert f"``{name}``" in TEXT or f"``{module}.{name}``" in TEXT
    with pytest.raises(ImportError):
        exec(f"from {module} import {name}", {})


def test_the_renamed_classes() -> None:
    from pyreadline3.console import ConsoleEvent, Event, console, event
    from pyreadline3.modes import vi_list

    assert issubclass(ConsoleEvent, Event)
    assert not hasattr(console, "event")
    assert event.Event is Event  # the module, no longer the class
    assert not hasattr(vi_list, "vi_list")
