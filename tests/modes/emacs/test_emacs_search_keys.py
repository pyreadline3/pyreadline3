"""Keys of the Emacs search and argument prompts which other tests skip."""

from pyreadline3.modes.emacs_mode import EmacsMode
from tests.modes.helpers import line_of, make_mode, press, type_text


def with_history(*lines: str, text: str = "") -> EmacsMode:
    mode = make_mode(EmacsMode, text)
    for line in lines:
        mode.add_history(line)
    return mode


def test_incremental_search_backspace_to_an_empty_query_clears_the_line() -> None:
    mode = with_history("one", "two")
    press(mode, "Control-r")
    type_text(mode, "t")
    press(mode, "BackSpace")
    assert mode.subsearch_query == ""
    assert line_of(mode) == ""
    mode.rlobj._bell.assert_called()  # type: ignore[attr-defined]


def test_incremental_search_ignores_named_and_control_keys() -> None:
    mode = with_history("one", "two")
    press(mode, "Control-r")
    type_text(mode, "tw")
    press(mode, "Left", "Control-x")
    assert mode.subsearch_query == "tw"
    assert line_of(mode) == "two"


def test_control_r_while_searching_searches_further_back() -> None:
    mode = with_history("two", "twin", "one")
    press(mode, "Control-r")
    type_text(mode, "tw")
    assert line_of(mode) == "twin"
    press(mode, "Control-r")
    assert line_of(mode) == "two"
    assert str(mode.prompt).startswith("reverse-i-search")


def test_control_s_while_searching_turns_to_a_forward_search() -> None:
    mode = with_history("one", "two")
    press(mode, "Control-r")
    type_text(mode, "o")
    press(mode, "Control-s")
    assert str(mode.prompt).startswith("forward-i-search")


def test_incremental_search_starts_from_the_text_before_the_cursor() -> None:
    mode = with_history("one", "two", text="tw")
    press(mode, "Control-r")
    assert mode.subsearch_query == "tw"
    assert line_of(mode) == "two"


def test_non_incremental_search_ignores_named_and_control_keys() -> None:
    mode = with_history("one", "two")
    press(mode, "Alt-p")
    type_text(mode, "tw")
    press(mode, "Left", "Control-x")
    assert mode.prompt == ">>> :tw"


def test_argument_prompt_ignores_named_keys_without_a_command() -> None:
    mode = make_mode(EmacsMode, "abc")
    press(mode, "Alt-2", "F5")
    assert mode.prompt == "(arg: 2) "
    assert mode.argument == 2
