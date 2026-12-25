from typing import Any

import pytest

from pyreadline3.modes import ViMode
from pyreadline3.modes.emacs_mode import EmacsMode
from tests.rlmain.rlmain_support import make_readline


@pytest.fixture
def readline(monkeypatch: pytest.MonkeyPatch) -> Any:
    return make_readline(monkeypatch)


@pytest.mark.parametrize(
    "line", ["set editing-mode vi", "set  editing-mode  VI ", "set Editing-Mode vi"]
)
def test_the_editing_mode_can_be_vi(readline: Any, line: str) -> None:
    readline.parse_and_bind(line)
    assert isinstance(readline.mode, ViMode)


def test_the_editing_mode_can_be_emacs_again(readline: Any) -> None:
    readline.parse_and_bind("set editing-mode vi")
    readline.parse_and_bind("set editing-mode emacs")
    assert isinstance(readline.mode, EmacsMode)


def test_an_unknown_editing_mode_is_ignored(readline: Any) -> None:
    before = readline.mode
    readline.parse_and_bind("set editing-mode nano")
    assert readline.mode is before


def test_keys_are_bound_in_the_selected_mode(readline: Any) -> None:
    emacs = readline.mode
    before = dict(emacs.key_dispatch)
    readline.parse_and_bind("set editing-mode vi")
    readline.parse_and_bind("Control-t: vi-undo-all")
    assert readline.mode.vi_undo_all in readline.mode.key_dispatch.values()
    assert emacs.key_dispatch == before


def test_history_completer_and_hooks_stay_as_in_gnu_readline(readline: Any) -> None:
    def completer(text: str, state: int) -> None:
        return None

    def hook() -> None:
        return None

    readline.add_history("one")
    readline.set_history_length(7)
    readline.set_completer(completer)
    readline.set_completer_delims(" ,")
    readline.set_startup_hook(hook)
    readline.set_pre_input_hook(hook)
    readline.insert_text("abc")
    readline.parse_and_bind("set mark-directories off")
    readline.parse_and_bind("set editing-mode vi")
    assert readline.get_history_item(1) == "one"
    assert readline.get_history_length() == 7
    assert readline.get_completer() is completer
    assert readline.get_completer_delims() == " ,"
    assert readline.mode.startup_hook is hook
    assert readline.mode.pre_input_hook is hook
    assert readline.get_line_buffer() == "abc"
    assert readline.mode.mark_directories == "off"

    readline.add_history("two")
    readline.parse_and_bind("set editing-mode emacs")
    assert readline.get_history_item(2) == "two"


def test_a_startup_hook_can_select_the_mode(readline: Any) -> None:
    readline.prompt = "old> "
    readline.set_startup_hook(lambda: readline.parse_and_bind("set editing-mode vi"))
    readline.readline_setup("new> ")
    assert isinstance(readline.mode, ViMode)
    assert readline.prompt == "new> "
