"""Modules renamed after their class look as before to their users.

The old module serves every name it had until 4.0, with a
``DeprecationWarning``; ``test_moved_classes`` checks each name. The class
and the functions keep their old ``__module__``, so that ``repr()`` and
pickles do not change.
"""

import importlib
import inspect
import pickle
import subprocess
import sys
from pathlib import Path
from typing import Dict, List, Tuple

import pytest

#: The old module, the new module and the class which names it.
RENAMED: List[Tuple[str, str, str]] = [
    ("pyreadline3.console.ansi", "pyreadline3.console.ansi_writer", "AnsiWriter"),
    (
        "pyreadline3.console.consolebase",
        "pyreadline3.console.baseconsole",
        "baseconsole",
    ),
    (
        "pyreadline3.lineeditor.history",
        "pyreadline3.lineeditor.line_history",
        "LineHistory",
    ),
    ("pyreadline3.modes.basemode", "pyreadline3.modes.base_mode", "BaseMode"),
    ("pyreadline3.modes.emacs", "pyreadline3.modes.emacs_mode", "EmacsMode"),
    (
        "pyreadline3.modes.notemacs",
        "pyreadline3.modes.not_emacs_mode",
        "NotEmacsMode",
    ),
]


@pytest.mark.parametrize("old, new, name", RENAMED)
def test_the_class_names_its_old_module(old: str, new: str, name: str) -> None:
    cls = getattr(importlib.import_module(new), name)
    assert cls.__module__ == old
    assert cls.__qualname__ == name
    assert repr(cls) == f"<class '{old}.{name}'>"


@pytest.mark.parametrize("old, new, name", RENAMED)
def test_the_functions_name_their_old_module(old: str, new: str, name: str) -> None:
    module = importlib.import_module(new)
    # Python 3.14 adds __annotate__ to a module with annotations.
    functions = [
        value
        for key, value in vars(module).items()
        if inspect.isfunction(value)
        and value.__module__ in (old, new)
        and not key.startswith("__")
    ]
    assert [f.__name__ for f in functions if f.__module__ != old] == []


@pytest.mark.parametrize("old, new, name", RENAMED)
def test_the_old_module_serves_every_name_of_the_new(
    old: str, new: str, name: str
) -> None:
    moved: Dict[str, str] = importlib.import_module(old)._MOVED
    assert set(importlib.import_module(new).__all__) <= set(moved)
    # A class which the package exports is imported from there.
    assert moved[name] in (new, new.rpartition(".")[0])


@pytest.mark.parametrize("old, new, name", RENAMED)
def test_a_star_import_of_the_old_module_gives_what_it_gave(
    old: str, new: str, name: str
) -> None:
    # The new module took the __all__ of the old one with it.
    assert importlib.import_module(old).__all__ == importlib.import_module(new).__all__


@pytest.mark.parametrize("old, new, name", RENAMED)
def test_the_class_pickles_by_its_old_module(old: str, new: str, name: str) -> None:
    cls = getattr(importlib.import_module(new), name)
    with pytest.warns(DeprecationWarning, match=f"{old}.{name} is deprecated"):
        assert pickle.loads(pickle.dumps(cls)) is cls


@pytest.mark.parametrize("old, new, name", RENAMED)
def test_importing_the_old_module_does_not_warn(old: str, new: str, name: str) -> None:
    result = subprocess.run(
        [sys.executable, "-W", "error::DeprecationWarning", "-c", f"import {old}"],
        cwd=Path(__file__).parent.parent,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        check=False,
    )
    assert result.returncode == 0, result.stdout


def test_the_old_modules_are_attributes_without_an_import_of_their_own() -> None:
    """``import pyreadline3`` alone gave them, such as pyreadline3.console.ansi."""
    code = (
        "import pyreadline3 as p; p.console.ansi, p.lineeditor.history, "
        "p.modes.basemode, p.modes.emacs, p.modes.notemacs"
    )
    result = subprocess.run(
        [sys.executable, "-W", "error::DeprecationWarning", "-c", code],
        cwd=Path(__file__).parent.parent,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        check=False,
    )
    assert result.returncode == 0, result.stdout
