"""Classes moved to modules of their own look as before to their users."""

import importlib
import inspect
import pickle
from typing import Type

import pytest

from pyreadline3.console.ansi import AnsiState
from pyreadline3.error import GetSetError, ReadlineError
from pyreadline3.lineeditor.history import EscapeHistory
from pyreadline3.rlmain import MockConsole, MockConsoleError

MOVED = [
    (ReadlineError, "pyreadline3.error"),
    (GetSetError, "pyreadline3.error"),
    (EscapeHistory, "pyreadline3.lineeditor.history"),
    (MockConsoleError, "pyreadline3.rlmain"),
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


def test_mock_console_names_its_old_module() -> None:
    assert MockConsole.__module__ == "pyreadline3.rlmain"
    assert MockConsole.__qualname__ == "MockConsole"
    assert repr(MockConsole) == "<class 'pyreadline3.rlmain.MockConsole'>"
    # Python 3.13 removes the indentation of docstrings when it compiles them.
    assert inspect.cleandoc(MockConsole.__doc__ or "") == (
        "object used during refactoring. Should raise errors when someone tries\n"
        "to use it."
    )
    assert MockConsole.__mro__ == (MockConsole, object)


def test_mock_console_classes_are_the_same_in_both_modules() -> None:
    rlmain = importlib.import_module("pyreadline3.rlmain")
    console = importlib.import_module("pyreadline3.mock_console")
    error = importlib.import_module("pyreadline3.mock_console_error")
    assert console.MockConsole is rlmain.MockConsole
    assert error.MockConsoleError is rlmain.MockConsoleError
    assert console.MockConsoleError is rlmain.MockConsoleError
    with pytest.raises(rlmain.MockConsoleError):
        rlmain.MockConsole().size = 1
