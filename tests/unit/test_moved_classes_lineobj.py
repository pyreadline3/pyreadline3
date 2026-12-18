"""The positioners moved out of lineobj look as before to their users."""

import importlib
import pickle
from typing import Any

import pytest

from pyreadline3.lineeditor import lineobj
from pyreadline3.lineeditor.lineobj import TextLine

OLD = "pyreadline3.lineeditor.lineobj"

# Names which lineobj binds to an instance of the class of the same name.
INSTANCES = {
    "NextChar": "next_char",
    "PrevChar": "prev_char",
    "NextWordStart": "next_word_start",
    "NextWordEnd": "next_word_end",
    "PrevWordStart": "prev_word_start",
    "WordStart": "word_start",
    "WordEnd": "word_end",
    "PrevWordEnd": "prev_word_end",
    "PrevSpace": "prev_space",
    "StartOfLine": "start_of_line",
    "EndOfLine": "end_of_line",
    "Point": "point",
    "CurrentWord": "current_word",
    "PointSlice": "point_slice",
}

# Names which lineobj binds to the class itself.
CLASSES = {
    "NotAWordError": "not_a_word_error",
    "LinePositioner": "line_positioner",
    "Mark": "mark",
    "LineSlice": "line_slice",
}

SLICES = {"CurrentWord", "PointSlice"}


@pytest.mark.parametrize("name", sorted(INSTANCES))
def test_positioner_classes_name_their_old_module(name: str) -> None:
    cls = type(getattr(lineobj, name))
    assert cls.__module__ == OLD
    assert cls.__qualname__ == name
    assert repr(cls) == f"<class '{OLD}.{name}'>"
    assert cls.__doc__ is None
    base = lineobj.LineSlice if name in SLICES else lineobj.LinePositioner
    assert cls.__mro__ == (cls, base, object)


@pytest.mark.parametrize("name", sorted(CLASSES))
def test_classes_name_their_old_module(name: str) -> None:
    cls = getattr(lineobj, name)
    assert isinstance(cls, type)
    assert cls.__module__ == OLD
    assert cls.__qualname__ == name
    assert repr(cls) == f"<class '{OLD}.{name}'>"
    assert cls.__doc__ is None


def test_class_bases_are_kept() -> None:
    assert lineobj.NotAWordError.__mro__[1:] == IndexError.__mro__
    assert lineobj.LinePositioner.__mro__[1:] == (object,)
    assert lineobj.LineSlice.__mro__[1:] == (object,)
    assert lineobj.Mark.__mro__[1:] == (lineobj.LinePositioner, object)


def test_not_a_word_error_survives_pickling() -> None:
    copy = pickle.loads(pickle.dumps(lineobj.NotAWordError("text")))
    assert type(copy) is lineobj.NotAWordError
    assert copy.args == ("text",)


def test_all_positioners_are_the_same() -> None:
    names = [name for name, _ in lineobj.all_positioners]
    assert names == sorted([*set(INSTANCES) - SLICES, "Mark"])
    for name, value in lineobj.all_positioners:
        expected = lineobj.k if name == "Mark" else getattr(lineobj, name)
        assert value is expected


def test_mark_slices_and_base_classes_still_work() -> None:
    line = TextLine("ab cd", point=1, mark=4)
    assert lineobj.k(line) == 4
    # mypy takes the name for the class, which lineobj rebinds to an instance.
    point_slice: Any = lineobj.PointSlice
    assert point_slice(line) == slice(1, 2, None)
    assert line[lineobj.PointSlice].get_line_text() == "b"
    assert lineobj.LinePositioner()(line) is None
    assert lineobj.LineSlice()(line) is None


@pytest.mark.parametrize("name", sorted(INSTANCES))
def test_positioners_are_the_same_in_both_modules(name: str) -> None:
    new = importlib.import_module(f"pyreadline3.lineeditor.{INSTANCES[name]}")
    assert getattr(new, name) is getattr(lineobj, name)


@pytest.mark.parametrize("name", sorted(CLASSES))
def test_classes_are_the_same_in_both_modules(name: str) -> None:
    new = importlib.import_module(f"pyreadline3.lineeditor.{CLASSES[name]}")
    assert getattr(new, name) is getattr(lineobj, name)
