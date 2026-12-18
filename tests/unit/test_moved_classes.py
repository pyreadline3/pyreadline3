"""Classes moved to modules of their own look as before to their users."""

import importlib
import pickle
from typing import Type

import pytest

from pyreadline3.console.ansi import AnsiState
from pyreadline3.error import GetSetError, ReadlineError
from pyreadline3.lineeditor.history import EscapeHistory

MOVED = [
    (ReadlineError, "pyreadline3.error"),
    (GetSetError, "pyreadline3.error"),
    (EscapeHistory, "pyreadline3.lineeditor.history"),
]


@pytest.mark.parametrize("cls, module", MOVED)
def test_the_class_names_its_old_module(cls: Type[Exception], module: str) -> None:
    assert cls.__module__ == module
    assert repr(cls) == f"<class '{module}.{cls.__name__}'>"
    assert cls.__doc__ is None


@pytest.mark.parametrize("cls, module", MOVED)
def test_an_error_survives_pickling(cls: Type[Exception], module: str) -> None:
    copy = pickle.loads(pickle.dumps(cls("text")))
    assert type(copy) is cls
    assert copy.args == ("text",)


def test_get_set_error_is_still_a_readline_error() -> None:
    assert issubclass(GetSetError, ReadlineError)


def test_ansi_state_names_its_old_module() -> None:
    assert AnsiState.__module__ == "pyreadline3.console.ansi"
    assert AnsiState.__qualname__ == "AnsiState"
    assert repr(AnsiState) == "<class 'pyreadline3.console.ansi.AnsiState'>"
    assert AnsiState.__doc__ is None
    assert AnsiState.__mro__ == (AnsiState, object)


def test_ansi_state_is_the_same_class_in_both_modules() -> None:
    ansi = importlib.import_module("pyreadline3.console.ansi")
    new = importlib.import_module("pyreadline3.console.ansi_state")
    assert new.AnsiState is ansi.AnsiState
    assert type(ansi.defaultstate) is ansi.AnsiState


def test_an_ansi_state_survives_pickling() -> None:
    state = AnsiState(True, False, "red", "blue", True)
    copy = pickle.loads(pickle.dumps(state))
    assert type(copy) is AnsiState
    assert repr(copy) == repr(state)
