from types import SimpleNamespace
from typing import List

import pytest

from pyreadline3 import clipboard
from pyreadline3.errors import ReadlineError
from pyreadline3.keysyms import KeyPress
from pyreadline3.modes.base_mode import BaseMode
from pyreadline3.modes.emacs_mode import EmacsMode
from tests.modes.helpers import line_of, make_mode, make_rlobj


def set_clipboard(monkeypatch: pytest.MonkeyPatch, text: str) -> List[bool]:
    asked: List[bool] = []

    def get(paste_list: bool = False) -> str:
        asked.append(paste_list)
        return text

    monkeypatch.setattr(clipboard, "get_clipboard_text_and_convert", get)
    return asked


def test_base_mode_cannot_process_key_events() -> None:
    with pytest.raises(NotImplementedError):
        BaseMode(make_rlobj()).process_keyevent(KeyPress("a"))


def test_base_mode_cannot_initialize_editing_mode() -> None:
    with pytest.raises(NotImplementedError):
        BaseMode(make_rlobj()).init_editing_mode(None)


def test_mode_reads_console_and_bell_from_the_readline_object() -> None:
    rlobj = make_rlobj()
    mode = BaseMode(rlobj)
    assert mode.console is rlobj.console
    assert mode.bell_style == "none"
    assert mode.allow_ctrl_c is False


def test_settings_that_the_mode_forwards_are_written_to_the_readline_object() -> None:
    rlobj = make_rlobj()
    mode = BaseMode(rlobj)
    mode.allow_ctrl_c = True
    assert rlobj.allow_ctrl_c is True


def test_numeric_argument_is_consumed_once() -> None:
    mode = make_mode(EmacsMode)
    mode.argument = 3
    assert mode.argument_reset == 3
    assert mode.argument_reset == 1


def test_self_insert_inserts_the_character() -> None:
    mode = make_mode(EmacsMode)
    mode.self_insert(SimpleNamespace(char="x"))  # type: ignore[arg-type]
    assert line_of(mode) == "x"


@pytest.mark.parametrize("char", ["\0", ""])
def test_self_insert_ignores_null_and_empty_characters(char: str) -> None:
    mode = make_mode(EmacsMode, "a")
    mode.self_insert(SimpleNamespace(char=char))  # type: ignore[arg-type]
    assert line_of(mode) == "a"


def test_insert_text_repeats_with_the_numeric_argument() -> None:
    mode = make_mode(EmacsMode)
    mode.argument = 3
    mode.insert_text("ab")
    assert line_of(mode) == "ababab"
    assert mode.argument == 0


def test_accept_line_reports_the_line_as_final() -> None:
    assert make_mode(EmacsMode).accept_line(None) is True


def test_add_history_stores_text() -> None:
    mode = make_mode(EmacsMode)
    mode.add_history("one")
    assert mode._history.get_history_item(1) == "one"


def test_paste_inserts_only_the_first_clipboard_line(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    asked = set_clipboard(monkeypatch, "first\r\nsecond\r\n")
    mode = make_mode(EmacsMode)
    mode.paste(None)
    assert line_of(mode) == "first"
    assert asked == [False]


def test_paste_does_nothing_when_clipboard_support_is_off(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    set_clipboard(monkeypatch, "text")
    mode = make_mode(EmacsMode)
    mode.enable_win32_clipboard = False
    mode.paste(None)
    assert line_of(mode) == ""


def test_paste_multiline_code_inserts_first_line_and_queues_the_rest(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    set_clipboard(monkeypatch, "a = 1\r\n\r\nb = 2\r\nc = 3")
    mode = make_mode(EmacsMode)
    assert mode.paste_mulitline_code(None) is True
    assert line_of(mode) == "a = 1"
    assert mode.paste_line_buffer == ["b = 2", "c = 3"]
    assert mode._history.get_history_item(1) == "a = 1"


@pytest.mark.xfail(
    strict=True,
    reason="a clipboard of only blank lines raises IndexError instead of "
    "returning False",
)
@pytest.mark.parametrize("clipboard", ["", "\r\n \r\n"])
def test_paste_multiline_code_of_blank_clipboard_returns_false(
    monkeypatch: pytest.MonkeyPatch, clipboard: str
) -> None:
    set_clipboard(monkeypatch, clipboard)
    assert make_mode(EmacsMode).paste_mulitline_code(None) is False


@pytest.mark.parametrize(
    ("clipboard", "expected"),
    [
        ("C:\\my dir\\file", "C:/my\\ dir/file"),
        ("a\tb", "a\tb"),
        ("x" * 298 + "\\", "x" * 298 + "/"),
        ("y" * 300 + "\\", "y" * 300 + "\\"),
    ],
)
def test_ipython_paste_rewrites_short_paths(
    monkeypatch: pytest.MonkeyPatch, clipboard: str, expected: str
) -> None:
    set_clipboard(monkeypatch, clipboard)
    mode = make_mode(EmacsMode)
    mode.ipython_paste(None)
    assert line_of(mode) == expected


def test_ipython_paste_leaves_text_alone_when_path_rewriting_is_off(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    asked = set_clipboard(monkeypatch, "a b\\c")
    mode = make_mode(EmacsMode)
    mode.enable_ipython_paste_for_paths = False
    mode.ipython_paste(None)
    assert line_of(mode) == "a b\\c"
    assert asked == [True]


def test_bind_key_dispatches_the_function_for_the_key() -> None:
    mode = make_mode(EmacsMode)
    mode._bind_key("Control-t", mode.kill_whole_line)
    key = KeyPress(char="t", control=True).tuple()
    assert mode.key_dispatch[key] == mode.kill_whole_line


def test_bind_key_rejects_something_that_is_not_callable(
    capsys: pytest.CaptureFixture[str],
) -> None:
    mode = make_mode(EmacsMode)
    with pytest.raises(ReadlineError):
        mode._bind_key("Control-t", "not callable")  # type: ignore[arg-type]
    assert "Trying to bind non method" in capsys.readouterr().out


def test_bind_exit_key_registers_the_key_without_a_function() -> None:
    mode = make_mode(EmacsMode)
    mode._bind_exit_key("Control-q")
    assert mode.exit_dispatch[KeyPress(char="q", control=True).tuple()] is None


def test_settings_listing_names_each_bound_function() -> None:
    lines = make_mode(EmacsMode).rl_settings_to_string()
    assert lines[0].startswith("show all if ambigous")
    assert any("accept_line" in line for line in lines)
    assert any(line.startswith("-" * 13) for line in lines)


def test_dump_functions_prints_the_settings_and_the_prompt(
    capsys: pytest.CaptureFixture[str],
) -> None:
    mode = make_mode(EmacsMode)
    mode.dump_functions(None)
    assert "key bindings" in capsys.readouterr().out
    mode.rlobj._print_prompt.assert_called_once()  # type: ignore[attr-defined]


def test_forward_word_end_extends_the_selection() -> None:
    mode = make_mode(EmacsMode, "foo bar baz")
    mode.l_buffer.point = 3
    mode.forward_word_end_extend_selection(None)
    assert (mode.l_buffer.selection_mark, mode.l_buffer.point) == (3, 7)


@pytest.mark.xfail(
    strict=True,
    reason="backward_word_end_extend_selection calls the forward variant",
)
def test_backward_word_end_extends_the_selection_backward() -> None:
    mode = make_mode(EmacsMode, "foo bar baz")
    mode.l_buffer.point = 7
    mode.backward_word_end_extend_selection(None)
    assert (mode.l_buffer.selection_mark, mode.l_buffer.point) == (7, 3)


def test_readline_setup_runs_startup_hook_only_for_the_first_prompt() -> None:
    mode = make_mode(EmacsMode, "stale")
    calls: List[str] = []
    mode.startup_hook = lambda: calls.append("startup")
    mode.pre_input_hook = lambda: calls.append("pre")
    mode.readline_setup("P> ")
    mode.readline_setup("P> ")
    assert calls == ["startup", "pre", "pre"]
    assert (mode.prompt, line_of(mode)) == ("P> ", "")
