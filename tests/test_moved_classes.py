"""Classes moved to modules of their own look as before to their users.

Their old places serve them until 4.0, with a ``DeprecationWarning``.
"""

import importlib
import inspect
import pickle
import warnings
from typing import Type

import pytest

from pyreadline3.console import AnsiState, MockConsole
from pyreadline3.errors import (
    EscapeHistory,
    GetSetError,
    LeaveModeTryNext,
    MockConsoleError,
    ReadlineError,
)

MOVED = [
    (ReadlineError, "pyreadline3.errors.readline_error"),
    (GetSetError, "pyreadline3.errors.get_set_error"),
    (EscapeHistory, "pyreadline3.errors.escape_history"),
    (MockConsoleError, "pyreadline3.errors.mock_console_error"),
    (LeaveModeTryNext, "pyreadline3.errors.leave_mode_try_next"),
]


@pytest.mark.parametrize("cls, module", MOVED)
def test_the_class_names_its_module(cls: Type[Exception], module: str) -> None:
    assert cls.__module__ == module
    assert repr(cls) == f"<class '{module}.{cls.__name__}'>"
    assert cls.__doc__ is None


@pytest.mark.parametrize("cls, module", MOVED)
def test_an_error_survives_pickling(cls: Type[Exception], module: str) -> None:
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        copy = pickle.loads(pickle.dumps(cls("text")))
    assert type(copy) is cls
    assert copy.args == ("text",)


def test_get_set_error_is_still_a_readline_error() -> None:
    assert issubclass(GetSetError, ReadlineError)


def test_ansi_state_names_its_module() -> None:
    assert AnsiState.__module__ == "pyreadline3.console.ansi_state"
    assert AnsiState.__qualname__ == "AnsiState"
    assert repr(AnsiState) == "<class 'pyreadline3.console.ansi_state.AnsiState'>"
    assert AnsiState.__doc__ is None
    assert AnsiState.__mro__ == (AnsiState, object)


def test_the_default_state_is_an_ansi_state() -> None:
    writer = importlib.import_module("pyreadline3.console.ansi_writer")
    assert type(writer.defaultstate) is AnsiState


def test_an_ansi_state_survives_pickling() -> None:
    state = AnsiState(True, False, "red", "blue", True)
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        copy = pickle.loads(pickle.dumps(state))
    assert type(copy) is AnsiState
    assert repr(copy) == repr(state)


def test_mock_console_names_its_module() -> None:
    assert MockConsole.__module__ == "pyreadline3.console.mock_console"
    assert MockConsole.__qualname__ == "MockConsole"
    assert repr(MockConsole) == "<class 'pyreadline3.console.mock_console.MockConsole'>"
    # Python 3.13 removes the indentation of docstrings when it compiles them.
    assert inspect.cleandoc(MockConsole.__doc__ or "") == (
        "object used during refactoring. Should raise errors when someone tries\n"
        "to use it."
    )
    assert MockConsole.__mro__ == (MockConsole, object)


def test_mock_console_raises_the_error_of_the_errors_package() -> None:
    with pytest.raises(MockConsoleError):
        MockConsole().size = 1


EMACS_HELPERS = {
    "DigitArgumentMode": "pyreadline3.modes.digit_argument_mode",
    "IncrementalSearchPromptMode": "pyreadline3.modes.incremental_search_prompt_mode",
    "LeaveModeTryNext": "pyreadline3.errors.leave_mode_try_next",
    "SearchPromptMode": "pyreadline3.modes.search_prompt_mode",
}


@pytest.mark.parametrize("name", sorted(EMACS_HELPERS))
def test_emacs_helpers_name_their_module(name: str) -> None:
    cls = getattr(importlib.import_module(EMACS_HELPERS[name]), name)
    assert cls.__module__ == EMACS_HELPERS[name]
    assert cls.__qualname__ == name
    assert repr(cls) == f"<class '{EMACS_HELPERS[name]}.{name}'>"
    assert cls.__doc__ is None


def test_emacs_mode_keeps_its_bases_and_mro() -> None:
    emacs = importlib.import_module("pyreadline3.modes.emacs_mode")
    digit = importlib.import_module("pyreadline3.modes.digit_argument_mode")
    isearch = importlib.import_module(
        "pyreadline3.modes.incremental_search_prompt_mode"
    )
    search = importlib.import_module("pyreadline3.modes.search_prompt_mode")
    leave = importlib.import_module("pyreadline3.errors")
    basemode = importlib.import_module("pyreadline3.modes.base_mode")
    assert emacs.EmacsMode.__bases__ == (
        digit.DigitArgumentMode,
        isearch.IncrementalSearchPromptMode,
        search.SearchPromptMode,
        basemode.BaseMode,
    )
    assert [c.__name__ for c in emacs.EmacsMode.__mro__] == [
        "EmacsMode",
        "DigitArgumentMode",
        "IncrementalSearchPromptMode",
        "SearchPromptMode",
        "BaseMode",
        "object",
    ]
    assert digit.DigitArgumentMode.__mro__ == (digit.DigitArgumentMode, object)
    assert leave.LeaveModeTryNext.__mro__ == (
        leave.LeaveModeTryNext,
        Exception,
        BaseException,
        object,
    )


VI_HELPERS = {
    "ViEvent": ("vi_event", None),
    "ViExternalEditor": ("vi_external_editor", None),
    "vi_list": ("vi_list", "This is a list that cannot have a negative index"),
}


@pytest.mark.parametrize("name", sorted(VI_HELPERS))
def test_vi_helpers_name_their_module(name: str) -> None:
    module = "pyreadline3.modes." + VI_HELPERS[name][0]
    cls = getattr(importlib.import_module(module), name)
    assert cls.__module__ == module
    assert cls.__qualname__ == name
    assert repr(cls) == f"<class '{module}.{name}'>"
    assert cls.__doc__ == VI_HELPERS[name][1]


def test_vi_helpers_keep_their_bases() -> None:
    vi_event = importlib.import_module("pyreadline3.modes.vi_event")
    vi_external_editor = importlib.import_module("pyreadline3.modes.vi_external_editor")
    vi_list = importlib.import_module("pyreadline3.modes.vi_list")
    assert vi_event.ViEvent.__mro__ == (vi_event.ViEvent, object)
    assert vi_external_editor.ViExternalEditor.__mro__ == (
        vi_external_editor.ViExternalEditor,
        object,
    )
    assert vi_list.vi_list.__mro__ == (vi_list.vi_list, list, object)
    assert vi_event.ViEvent("x").char == "x"
    assert vi_list.vi_list("ab")[1] == "b"
    with pytest.raises(IndexError):
        vi_list.vi_list("ab")[-1]
