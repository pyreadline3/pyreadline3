import pytest

from pyreadline3.modes.emacs_mode import EmacsMode
from tests.modes.helpers import line_of, make_mode, press, type_text


def with_history(*lines: str, text: str = "") -> EmacsMode:
    mode = make_mode(EmacsMode, text)
    for line in lines:
        mode.add_history(line)
    return mode


def test_incremental_search_shows_the_latest_match_while_typing() -> None:
    mode = with_history("one", "two", "three")
    press(mode, "Control-r")
    type_text(mode, "tw")
    assert line_of(mode) == "two"


def test_incremental_search_return_accepts_the_match_and_restores_prompt() -> None:
    mode = with_history("one", "two", "three")
    press(mode, "Control-r")
    type_text(mode, "tw")
    press(mode, "Return")
    assert line_of(mode) == "two"
    assert mode.prompt == ">>> "
    assert mode._history.history_cursor == len(mode._history.history)


def test_incremental_search_control_g_restores_the_original_line() -> None:
    mode = with_history("one", "two", "three", text="tdraft")
    mode.l_buffer.point = 1
    press(mode, "Control-r")
    type_text(mode, "w")
    assert line_of(mode) == "two"
    assert press(mode, "Control-g") is False
    assert (line_of(mode), mode.l_buffer.point) == ("tdraft", 1)
    assert (mode.prompt, mode._history.history_cursor) == (">>> ", 3)
    mode.rlobj._bell.assert_called()  # type: ignore[attr-defined]


def test_incremental_search_backspace_shortens_the_query() -> None:
    mode = with_history("one", "two", "twin")
    press(mode, "Control-r")
    type_text(mode, "twi")
    assert line_of(mode) == "twin"
    press(mode, "BackSpace")
    assert mode.subsearch_query == "tw"


def test_incremental_search_prompt_shows_the_query() -> None:
    mode = with_history("one", "two")
    press(mode, "Control-r")
    type_text(mode, "tw")
    assert "`tw'" in mode.prompt


def test_reverse_search_prompt_says_reverse() -> None:
    mode = with_history("one", "two")
    press(mode, "Control-r")
    type_text(mode, "tw")
    assert str(mode.prompt).startswith("reverse-i-search")


def test_forward_search_prompt_says_forward() -> None:
    mode = with_history("one", "two")
    press(mode, "Control-s")
    type_text(mode, "o")
    assert str(mode.prompt).startswith("forward-i-search")


def non_incremental(mode: EmacsMode, key: str, query: str) -> None:
    press(mode, key)
    type_text(mode, query)


def test_non_incremental_search_collects_the_query_in_the_prompt() -> None:
    mode = with_history("one", "two")
    press(mode, "Alt-p")
    assert mode.prompt == ">>> :"
    type_text(mode, "tw")
    assert mode.prompt == ">>> :tw"
    press(mode, "BackSpace")
    assert mode.prompt == ">>> :t"


def test_non_incremental_reverse_search_return_loads_the_match() -> None:
    mode = with_history("one", "two", "three")
    non_incremental(mode, "Alt-p", "tw")
    result: bool | None = press(mode, "Return")
    assert result is False
    assert line_of(mode) == "two"
    assert mode.prompt == ">>> "


def test_non_incremental_search_escape_restores_the_line() -> None:
    mode = with_history("one", "two", text="draft")
    non_incremental(mode, "Alt-p", "tw")
    press(mode, "Escape")
    assert line_of(mode) == "draft"


def test_non_incremental_search_with_empty_query_keeps_the_line() -> None:
    mode = with_history("one", "two", text="draft")
    press(mode, "Alt-p", "Return")
    assert line_of(mode) == "draft"


def test_non_incremental_forward_search_starts_from_the_cursor() -> None:
    mode = with_history("one", "two", "twin")
    mode._history.history_cursor = 0
    non_incremental(mode, "Alt-n", "tw")
    press(mode, "Return")
    assert line_of(mode) == "two"


def test_incremental_search_without_a_match_keeps_the_line_shown() -> None:
    mode = with_history("one", "two", text="draft")
    mode.l_buffer.point = 0
    press(mode, "Control-r")
    type_text(mode, "x")
    assert line_of(mode) == "draft"
    press(mode, "BackSpace")
    type_text(mode, "tx")
    assert line_of(mode) == "two"


@pytest.mark.parametrize("key", ["Control-r", "Control-s"])
def test_search_for_the_typed_text_without_a_match_keeps_it(key: str) -> None:
    mode = with_history("one", "two", text="draft")
    press(mode, key, "F5")
    assert line_of(mode) == "draft"


@pytest.mark.parametrize("key", ["Alt-p", "Alt-n"])
@pytest.mark.parametrize("end", ["Return", "Escape"])
def test_non_incremental_search_without_a_match_keeps_the_line(
    key: str, end: str
) -> None:
    mode = with_history("one", "two", text="draft")
    mode.l_buffer.point = 2
    non_incremental(mode, key, "xyz")
    press(mode, end)
    assert (line_of(mode), mode.l_buffer.point) == ("draft", 2)
    assert mode.prompt == ">>> "


def test_non_incremental_search_keeps_the_kill_ring() -> None:
    mode = with_history("one", text="draft")
    press(mode, "Escape", "Alt-p", "Escape", "Control-y")
    assert line_of(mode) == "draft"


def test_repeated_non_incremental_search_goes_on_to_every_match() -> None:
    mode = with_history("tw1", "tw2", "one", "tw3", text="draft")
    seen = []
    for query in ("tw", "", ""):
        non_incremental(mode, "Alt-p", query)
        press(mode, "Return")
        seen.append(line_of(mode))
    assert seen == ["tw3", "tw2", "tw1"]
    press(mode, "Alt->")
    assert line_of(mode) == "draft"


@pytest.mark.parametrize("key", ["Escape", "Control-j"])
def test_incremental_search_can_be_left_to_edit_the_line_found(key: str) -> None:
    mode = with_history("one", "two", "three")
    press(mode, "Control-r")
    type_text(mode, "tw")
    assert press(mode, key) is False
    assert (line_of(mode), mode.prompt) == ("two", ">>> ")
    type_text(mode, "x")
    assert line_of(mode) == "twox"
    press(mode, "Control-z")
    assert line_of(mode) == "two"
    press(mode, "Control-n", "Control-n")
    assert line_of(mode) == ""


@pytest.mark.parametrize(
    ("key", "expected"),
    [("Left", ("two", 2)), ("BackSpace", None), ("Home", ("two", 0))],
)
def test_a_key_with_a_command_leaves_the_incremental_search(
    key: str, expected: "tuple[str, int] | None"
) -> None:
    mode = with_history("one", "two")
    press(mode, "Control-r")
    type_text(mode, "tw")
    press(mode, key)
    if expected is None:  # Backspace shortens the text searched for
        assert mode.subsearch_query == "t"
    else:
        assert (line_of(mode), mode.l_buffer.point) == expected
        assert mode.prompt == ">>> "


def test_control_g_leaves_the_non_incremental_search() -> None:
    mode = with_history("one", "two", text="draft")
    non_incremental(mode, "Alt-p", "tw")
    press(mode, "Control-g")
    assert (line_of(mode), mode.prompt) == ("draft", ">>> ")
