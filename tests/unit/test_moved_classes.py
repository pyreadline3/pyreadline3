"""Classes moved to modules of their own look as before to their users."""

import importlib
import inspect
import pickle
from typing import Type

import pytest

from pyreadline3.console.ansi import AnsiState
from pyreadline3.error import GetSetError, ReadlineError
from pyreadline3.lineeditor.history import EscapeHistory
from pyreadline3.modes.emacs import LeaveModeTryNext
from pyreadline3.rlmain import MockConsole, MockConsoleError

MOVED = [
    (ReadlineError, "pyreadline3.error"),
    (GetSetError, "pyreadline3.error"),
    (EscapeHistory, "pyreadline3.lineeditor.history"),
    (MockConsoleError, "pyreadline3.rlmain"),
    (LeaveModeTryNext, "pyreadline3.modes.emacs"),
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


EMACS_HELPERS = {
    "DigitArgumentMode": "digit_argument_mode",
    "IncrementalSearchPromptMode": "incremental_search_prompt_mode",
    "LeaveModeTryNext": "leave_mode_try_next",
    "SearchPromptMode": "search_prompt_mode",
}


@pytest.mark.parametrize("name", sorted(EMACS_HELPERS))
def test_emacs_helpers_name_their_old_module(name: str) -> None:
    cls = getattr(importlib.import_module("pyreadline3.modes.emacs"), name)
    assert cls.__module__ == "pyreadline3.modes.emacs"
    assert cls.__qualname__ == name
    assert repr(cls) == f"<class 'pyreadline3.modes.emacs.{name}'>"
    assert cls.__doc__ is None


@pytest.mark.parametrize("name", sorted(EMACS_HELPERS))
def test_emacs_helpers_are_the_same_in_both_modules(name: str) -> None:
    emacs = importlib.import_module("pyreadline3.modes.emacs")
    new = importlib.import_module("pyreadline3.modes." + EMACS_HELPERS[name])
    assert getattr(new, name) is getattr(emacs, name)


def test_emacs_mode_keeps_its_bases_and_mro() -> None:
    emacs = importlib.import_module("pyreadline3.modes.emacs")
    basemode = importlib.import_module("pyreadline3.modes.basemode")
    assert emacs.EmacsMode.__bases__ == (
        emacs.DigitArgumentMode,
        emacs.IncrementalSearchPromptMode,
        emacs.SearchPromptMode,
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
    assert emacs.DigitArgumentMode.__mro__ == (emacs.DigitArgumentMode, object)
    assert emacs.LeaveModeTryNext.__mro__ == (
        emacs.LeaveModeTryNext,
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
def test_vi_helpers_name_their_old_module(name: str) -> None:
    cls = getattr(importlib.import_module("pyreadline3.modes.vi"), name)
    assert cls.__module__ == "pyreadline3.modes.vi"
    assert cls.__qualname__ == name
    assert repr(cls) == f"<class 'pyreadline3.modes.vi.{name}'>"
    assert cls.__doc__ == VI_HELPERS[name][1]


@pytest.mark.parametrize("name", sorted(VI_HELPERS))
def test_vi_helpers_are_the_same_in_both_modules(name: str) -> None:
    vi = importlib.import_module("pyreadline3.modes.vi")
    new = importlib.import_module("pyreadline3.modes." + VI_HELPERS[name][0])
    assert getattr(new, name) is getattr(vi, name)


def test_vi_helpers_keep_their_bases() -> None:
    vi = importlib.import_module("pyreadline3.modes.vi")
    assert vi.ViEvent.__mro__ == (vi.ViEvent, object)
    assert vi.ViExternalEditor.__mro__ == (vi.ViExternalEditor, object)
    assert vi.vi_list.__mro__ == (vi.vi_list, list, object)
    assert vi.ViEvent("x").char == "x"
    assert vi.vi_list("ab")[1] == "b"
    with pytest.raises(IndexError):
        vi.vi_list("ab")[-1]
