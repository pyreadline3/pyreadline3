"""The names which moved in 4.0 are served from their old place, with a warning."""

import importlib
import subprocess
import sys

import pytest

from tests.test_public_names import module_names

MOVED: list[tuple[str, str, str]] = [
    (old, name, new)
    for old in module_names()
    for name, new in getattr(importlib.import_module(old), "_MOVED", {}).items()
]


def test_the_moved_names_are_found() -> None:
    old = "pyreadline3.lineeditor.lineobj"
    assert (old, "TextLine", "pyreadline3.lineeditor") in MOVED


@pytest.mark.parametrize("old, name, new", MOVED)
def test_a_moved_name_warns_and_is_the_same_object(
    old: str, name: str, new: str
) -> None:
    module = importlib.import_module(old)
    message = f"^{old}.{name} is deprecated and will be removed in 5.0; .* {new}$"
    with pytest.warns(DeprecationWarning, match=message):
        value = getattr(module, name)
    assert value is getattr(importlib.import_module(new), name)
    assert name in dir(module)


@pytest.mark.parametrize("module", sorted({old for old, _, _ in MOVED}))
def test_an_unknown_name_is_an_attribute_error(module: str) -> None:
    with pytest.raises(AttributeError, match="has no attribute 'no_such_name'"):
        _ = importlib.import_module(module).no_such_name


@pytest.mark.parametrize("module", sorted({m for o, _, n in MOVED for m in (o, n)}))
def test_each_module_imports_first(module: str) -> None:
    """The modules import each other: any of them can be the first."""
    subprocess.run([sys.executable, "-c", f"import {module}"], check=True)
