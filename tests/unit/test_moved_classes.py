"""Classes moved to modules of their own look as before to their users.

Their old places serve them until 4.0, with a ``DeprecationWarning``.
"""

import importlib
import inspect
import pickle
import warnings
from typing import Dict, List, Tuple, Type

import pytest

from pyreadline3.console.ansi_state import AnsiState
from pyreadline3.errors import (
    EscapeHistory,
    GetSetError,
    LeaveModeTryNext,
    MockConsoleError,
    ReadlineError,
)
from pyreadline3.mock_console import MockConsole
from tests.test_public_names import module_names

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
    # Pickle finds the class under its old place, which warns.
    with pytest.warns(DeprecationWarning, match="is deprecated"):
        copy = pickle.loads(pickle.dumps(cls("text")))
    assert type(copy) is cls
    assert copy.args == ("text",)


def test_get_set_error_is_still_a_readline_error() -> None:
    assert issubclass(GetSetError, ReadlineError)


def moved_names() -> List[Tuple[str, str, str]]:
    """Return the old module, the name and the new module of each moved name."""
    found: List[Tuple[str, str, str]] = []
    for name in module_names():
        moved: Dict[str, str] = getattr(importlib.import_module(name), "_MOVED", {})
        found.extend((name, attribute, new) for attribute, new in moved.items())
    return found


MOVED_NAMES = moved_names()


def test_the_moved_names_are_found() -> None:
    assert ("pyreadline3.error", "ReadlineError", "pyreadline3.errors") in (MOVED_NAMES)


@pytest.mark.parametrize("old, name, new", MOVED_NAMES)
def test_the_old_place_warns_once(old: str, name: str, new: str) -> None:
    message = f"^{old}.{name} is deprecated and will be removed in 4.0; "
    message += f"import it from {new}$"
    with pytest.warns(DeprecationWarning, match=message.replace(".", r"\.")) as got:
        value = getattr(importlib.import_module(old), name)
    assert len(got) == 1
    assert got[0].filename == __file__
    assert value is getattr(importlib.import_module(new), name)
    assert name in dir(importlib.import_module(old))


@pytest.mark.parametrize("old, name, new", MOVED_NAMES)
def test_the_new_place_does_not_warn(old: str, name: str, new: str) -> None:
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        exec(f"from {new} import {name}", {})


@pytest.mark.parametrize("old", sorted({old for old, _, _ in MOVED_NAMES}))
def test_an_unknown_name_is_still_missing(old: str) -> None:
    module = importlib.import_module(old)
    with pytest.raises(AttributeError, match=f"^module '{old}' has no attribute 'x'$"):
        module.x  # noqa: B018


def test_ansi_state_names_its_old_module() -> None:
    assert AnsiState.__module__ == "pyreadline3.console.ansi"
    assert AnsiState.__qualname__ == "AnsiState"
    assert repr(AnsiState) == "<class 'pyreadline3.console.ansi.AnsiState'>"
    assert AnsiState.__doc__ is None
    assert AnsiState.__mro__ == (AnsiState, object)


def test_ansi_state_is_the_same_class_in_both_modules() -> None:
    ansi = importlib.import_module("pyreadline3.console.ansi")
    new = importlib.import_module("pyreadline3.console.ansi_state")
    with pytest.warns(DeprecationWarning, match="ansi.AnsiState is deprecated"):
        assert new.AnsiState is ansi.AnsiState
    writer = importlib.import_module("pyreadline3.console.ansi_writer")
    assert type(writer.defaultstate) is new.AnsiState


def test_an_ansi_state_survives_pickling() -> None:
    state = AnsiState(True, False, "red", "blue", True)
    with pytest.warns(DeprecationWarning, match="is deprecated"):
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
    error = importlib.import_module("pyreadline3.errors")
    with pytest.warns(DeprecationWarning, match="rlmain.MockConsole is deprecated"):
        assert console.MockConsole is rlmain.MockConsole
    with pytest.warns(DeprecationWarning, match="MockConsoleError is deprecated"):
        assert error.MockConsoleError is rlmain.MockConsoleError
    assert console.MockConsoleError is error.MockConsoleError
    with pytest.raises(error.MockConsoleError):
        console.MockConsole().size = 1


EMACS_HELPERS = {
    "DigitArgumentMode": "pyreadline3.modes.digit_argument_mode",
    "IncrementalSearchPromptMode": "pyreadline3.modes.incremental_search_prompt_mode",
    "LeaveModeTryNext": "pyreadline3.errors",
    "SearchPromptMode": "pyreadline3.modes.search_prompt_mode",
}


@pytest.mark.parametrize("name", sorted(EMACS_HELPERS))
def test_emacs_helpers_name_their_old_module(name: str) -> None:
    cls = getattr(importlib.import_module(EMACS_HELPERS[name]), name)
    assert cls.__module__ == "pyreadline3.modes.emacs"
    assert cls.__qualname__ == name
    assert repr(cls) == f"<class 'pyreadline3.modes.emacs.{name}'>"
    assert cls.__doc__ is None


@pytest.mark.parametrize("name", sorted(EMACS_HELPERS))
def test_emacs_helpers_are_the_same_in_both_modules(name: str) -> None:
    emacs = importlib.import_module("pyreadline3.modes.emacs")
    new = importlib.import_module(EMACS_HELPERS[name])
    with pytest.warns(DeprecationWarning, match=f"emacs.{name} is deprecated"):
        assert getattr(new, name) is getattr(emacs, name)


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
def test_vi_helpers_name_their_old_module(name: str) -> None:
    cls = getattr(
        importlib.import_module("pyreadline3.modes." + VI_HELPERS[name][0]), name
    )
    assert cls.__module__ == "pyreadline3.modes.vi"
    assert cls.__qualname__ == name
    assert repr(cls) == f"<class 'pyreadline3.modes.vi.{name}'>"
    assert cls.__doc__ == VI_HELPERS[name][1]


@pytest.mark.parametrize("name", sorted(VI_HELPERS))
def test_vi_helpers_are_the_same_in_both_modules(name: str) -> None:
    vi = importlib.import_module("pyreadline3.modes.vi")
    new = importlib.import_module("pyreadline3.modes." + VI_HELPERS[name][0])
    with pytest.warns(DeprecationWarning, match=f"vi.{name} is deprecated"):
        assert getattr(new, name) is getattr(vi, name)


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
