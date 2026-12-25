"""The positioners moved out of lineobj look as before to their users."""

import importlib
import pickle
from typing import Any

import pytest

from pyreadline3 import lineeditor
from pyreadline3.lineeditor import lineobj
from pyreadline3.lineeditor.lineobj import TextLine

OLD = "pyreadline3.lineeditor.lineobj"

# Names which lineobj binds to an instance of the class of the same name.
INSTANCES = {
    "NextChar": "pyreadline3.lineeditor.next_char",
    "PrevChar": "pyreadline3.lineeditor.prev_char",
    "NextWordStart": "pyreadline3.lineeditor.next_word_start",
    "NextWordEnd": "pyreadline3.lineeditor.next_word_end",
    "PrevWordStart": "pyreadline3.lineeditor.prev_word_start",
    "WordStart": "pyreadline3.lineeditor.word_start",
    "WordEnd": "pyreadline3.lineeditor.word_end",
    "PrevWordEnd": "pyreadline3.lineeditor.prev_word_end",
    "PrevSpace": "pyreadline3.lineeditor.prev_space",
    "StartOfLine": "pyreadline3.lineeditor.start_of_line",
    "EndOfLine": "pyreadline3.lineeditor.end_of_line",
    "Point": "pyreadline3.lineeditor.point",
    "CurrentWord": "pyreadline3.lineeditor.current_word",
    "PointSlice": "pyreadline3.lineeditor.point_slice",
}

# Names which lineobj binds to the class itself.
CLASSES = {
    "NotAWordError": "pyreadline3.errors",
    "LinePositioner": "pyreadline3.lineeditor.line_positioner",
    "Mark": "pyreadline3.lineeditor.mark",
    "LineSlice": "pyreadline3.lineeditor.line_slice",
}

SLICES = {"CurrentWord", "PointSlice"}


def moved(name: str) -> Any:
    """Return a moved name from its new module, which does not warn."""
    module = INSTANCES.get(name) or CLASSES[name]
    return getattr(importlib.import_module(module), name)


@pytest.mark.parametrize("name", sorted(INSTANCES))
def test_positioner_classes_name_their_old_module(name: str) -> None:
    cls = type(moved(name))
    assert cls.__module__ == OLD
    assert cls.__qualname__ == name
    assert repr(cls) == f"<class '{OLD}.{name}'>"
    assert cls.__doc__ is None
    base = moved("LineSlice") if name in SLICES else moved("LinePositioner")
    assert cls.__mro__ == (cls, base, object)


@pytest.mark.parametrize("name", sorted(CLASSES))
def test_classes_name_their_old_module(name: str) -> None:
    cls = moved(name)
    assert isinstance(cls, type)
    assert cls.__module__ == OLD
    assert cls.__qualname__ == name
    assert repr(cls) == f"<class '{OLD}.{name}'>"
    assert cls.__doc__ is None


def test_class_bases_are_kept() -> None:
    assert moved("NotAWordError").__mro__[1:] == IndexError.__mro__
    assert moved("LinePositioner").__mro__[1:] == (object,)
    assert moved("LineSlice").__mro__[1:] == (object,)
    assert moved("Mark").__mro__[1:] == (moved("LinePositioner"), object)


def test_not_a_word_error_survives_pickling() -> None:
    # Pickle finds the class under its old place, which warns.
    with pytest.warns(DeprecationWarning, match="NotAWordError is deprecated"):
        copy = pickle.loads(pickle.dumps(moved("NotAWordError")("text")))
    assert type(copy) is moved("NotAWordError")
    assert copy.args == ("text",)


def test_all_positioners_are_the_same() -> None:
    names = [name for name, _ in lineobj.all_positioners]
    assert names == sorted([*set(INSTANCES) - SLICES, "Mark"])
    for name, value in lineobj.all_positioners:
        expected = lineobj.k if name == "Mark" else moved(name)
        assert value is expected


def test_mark_slices_and_base_classes_still_work() -> None:
    line = TextLine("ab cd", point=1, mark=4)
    assert lineobj.k(line) == 4
    assert moved("PointSlice")(line) == slice(1, 2, None)
    assert line[moved("PointSlice")].get_line_text() == "b"
    assert moved("LinePositioner")()(line) is None
    assert moved("LineSlice")()(line) is None


@pytest.mark.parametrize("name", sorted(INSTANCES))
def test_positioners_are_the_same_in_both_modules(name: str) -> None:
    new = importlib.import_module(INSTANCES[name])
    with pytest.warns(DeprecationWarning, match=f"lineobj.{name} is deprecated"):
        assert getattr(new, name) is getattr(lineobj, name)


@pytest.mark.parametrize("name", sorted(CLASSES))
def test_classes_are_the_same_in_both_modules(name: str) -> None:
    new = importlib.import_module(CLASSES[name])
    with pytest.warns(DeprecationWarning, match=f"lineobj.{name} is deprecated"):
        assert getattr(new, name) is getattr(lineobj, name)


@pytest.mark.parametrize("name", sorted({**INSTANCES, **CLASSES}))
def test_the_package_exports_the_positioners(name: str) -> None:
    if name == "NotAWordError":  # exceptions import from pyreadline3.errors
        assert not hasattr(lineeditor, name)
    else:
        assert getattr(lineeditor, name) is moved(name)
