from typing import Any, List

import pytest

from pyreadline3.keysyms import make_key_press_from_key_description
from pyreadline3.modes.emacs_mode import EmacsMode
from pyreadline3.modes.not_emacs_mode import NotEmacsMode
from pyreadline3.modes.vi import ViMode
from tests.rlmain.rlmain_support import make_readline


@pytest.fixture
def readline(monkeypatch: pytest.MonkeyPatch) -> Any:
    return make_readline(monkeypatch)


def bound(readline: Any, key: str) -> Any:
    keyinfo = make_key_press_from_key_description(key).tuple()
    return readline.mode.key_dispatch.get(keyinfo)


def test_readline_has_one_object_per_editing_mode_and_starts_with_emacs(
    readline: Any,
) -> None:
    kinds = [type(mode) for mode in readline.editingmodes]
    assert kinds == [EmacsMode, NotEmacsMode, ViMode]
    assert readline.mode is readline.editingmodes[0]


def test_every_mode_has_default_key_bindings(readline: Any) -> None:
    assert all(mode.key_dispatch for mode in readline.editingmodes)


@pytest.mark.parametrize(
    ("line", "key", "name"),
    [
        ("tab: complete", "tab", "complete"),
        ("Control-a: end-of-line", "Control-a", "end_of_line"),
        ('"\\C-e": beginning-of-line', "Control-e", "beginning_of_line"),
        ("  Control-t  :  kill-whole-line  ", "Control-t", "kill_whole_line"),
    ],
)
def test_parse_and_bind_binds_a_key_to_a_named_function(
    readline: Any, line: str, key: str, name: str
) -> None:
    readline.parse_and_bind(line)
    assert bound(readline, key) == getattr(readline.mode, name)


@pytest.mark.parametrize(
    "line", ["# tab: complete", "", "garbage", "x: no-such-function", "set"]
)
def test_parse_and_bind_ignores_comments_and_unknown_input(
    readline: Any, line: str
) -> None:
    before = dict(readline.mode.key_dispatch)
    readline.parse_and_bind(line)
    assert readline.mode.key_dispatch == before


def test_parse_and_bind_reports_unknown_function_when_debugging(
    readline: Any, capsys: pytest.CaptureFixture[str]
) -> None:
    readline.debug = True
    readline.parse_and_bind("x: no-such-function")
    assert "unknown function to bind" in capsys.readouterr().out


@pytest.mark.parametrize(
    ("line", "attribute", "value"),
    [
        ("set show-all-if-ambiguous off", "show_all_if_ambiguous", "off"),
        ("set mark-directories off", "mark_directories", "off"),
        ("set completer-delims  ,;", "completer_delims", ",;"),
    ],
)
def test_parse_and_bind_sets_mode_variables(
    readline: Any, line: str, attribute: str, value: str
) -> None:
    readline.parse_and_bind(line)
    assert getattr(readline.mode, attribute) == value


@pytest.mark.xfail(
    strict=True,
    reason="set bell-style is ignored: the mode property has no setter",
)
def test_parse_and_bind_sets_the_bell_style(readline: Any) -> None:
    readline.parse_and_bind("set bell-style audible")
    assert readline.bell_style == "audible"


@pytest.mark.xfail(
    strict=True,
    reason="set editing-mode vi is ignored: only an attribute is created",
)
def test_parse_and_bind_switches_the_editing_mode(readline: Any) -> None:
    readline.parse_and_bind("set editing-mode vi")
    assert isinstance(readline.mode, ViMode)


@pytest.mark.xfail(
    strict=True,
    reason="read_init_file only logs; it never reads the file",
)
def test_read_init_file_applies_the_bindings_of_the_file(
    readline: Any, tmp_path: Any
) -> None:
    config = tmp_path / "inputrc"
    config.write_text("set mark-directories off\n")
    readline.read_init_file(str(config))
    assert readline.mode.mark_directories == "off"


def test_history_functions_forward_to_the_mode_history(readline: Any) -> None:
    for line in ("one", "one", "two"):
        readline.add_history(line)
    assert readline.get_current_history_length() == 2
    assert readline.get_history_item(1) == "one"
    readline.set_history_length(5)
    assert readline.get_history_length() == 5
    readline.clear_history()
    assert readline.get_current_history_length() == 0


@pytest.mark.xfail(
    strict=True,
    reason="get_history_item(0) returns the last item; CPython returns None",
)
def test_history_item_zero_is_none(readline: Any) -> None:
    readline.add_history("one")
    assert readline.get_history_item(0) is None


def test_completer_can_be_set_read_and_removed(readline: Any) -> None:
    def completer(text: str, state: int) -> None:
        return None

    readline.set_completer(completer)
    assert readline.get_completer() is completer
    readline.set_completer()
    assert readline.get_completer() is None


def test_completer_delimiters_can_be_changed(readline: Any) -> None:
    readline.set_completer_delims(" ,")
    assert readline.get_completer_delims() == " ,"


def test_completion_bounds_start_at_zero(readline: Any) -> None:
    assert (readline.get_begidx(), readline.get_endidx()) == (0, 0)


def test_completion_bounds_follow_the_last_completion(readline: Any) -> None:
    readline.set_completer(lambda text, state: None)
    readline.insert_text("run foo")
    readline.mode._get_completions()
    assert (readline.get_begidx(), readline.get_endidx()) == (4, 7)


def test_hooks_are_stored_in_the_mode(readline: Any) -> None:
    def hook() -> None:
        return None

    readline.set_startup_hook(hook)
    readline.set_pre_input_hook(hook)
    assert readline.mode.startup_hook is hook
    assert readline.mode.pre_input_hook is hook
    readline.set_startup_hook()
    assert readline.mode.startup_hook is None


def test_insert_text_and_line_buffer_use_the_mode_buffer(readline: Any) -> None:
    readline.insert_text("abc")
    assert readline.get_line_buffer() == "abc"


def test_prompt_is_read_and_written_through_the_mode(readline: Any) -> None:
    readline.prompt = "P> "
    assert readline.mode.prompt == "P> "
    assert readline.prompt == "P> "


def test_callback_interface_installs_and_removes_the_handler(readline: Any) -> None:
    received: List[str] = []
    readline.callback_handler_install("P> ", received.append)
    assert readline.callback == received.append
    assert readline.mode.prompt == "P> "
    readline.callback_handler_remove()
    assert readline.callback is None


def test_callback_read_char_delivers_the_finished_line(
    readline: Any, monkeypatch: pytest.MonkeyPatch
) -> None:
    received: List[str] = []
    readline.callback_handler_install("", received.append)
    readline.insert_text("abc")
    monkeypatch.setattr(readline, "keyboard_poll", lambda: True, raising=False)
    readline.callback_read_char()
    assert received == ["abc\n"]
    assert readline.get_history_item(1) == "abc"


def test_callback_read_char_does_nothing_until_a_line_is_finished(
    readline: Any, monkeypatch: pytest.MonkeyPatch
) -> None:
    received: List[str] = []
    readline.callback_handler_install("", received.append)
    monkeypatch.setattr(readline, "keyboard_poll", lambda: False, raising=False)
    readline.callback_read_char()
    assert received == []


def test_readline_of_the_base_class_is_not_implemented(readline: Any) -> None:
    with pytest.raises(NotImplementedError):
        readline.readline()


def test_base_class_bell_and_redisplay_do_nothing(readline: Any) -> None:
    assert readline._bell() is None
    assert readline.redisplay() is None
