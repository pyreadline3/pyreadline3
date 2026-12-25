from typing import Optional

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


def test_incremental_search_escape_restores_the_original_line() -> None:
    mode = with_history("one", "two")
    press(mode, "Control-r")
    type_text(mode, "tw")
    press(mode, "Escape")
    assert line_of(mode) == ""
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


@pytest.mark.xfail(
    strict=True,
    reason="Control-r shows the forward-i-search prompt because the history "
    "method is compared with the mode method",
)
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
    result: Optional[bool] = press(mode, "Return")
    assert result is False
    assert line_of(mode) == "two"
    assert mode.prompt == ">>> "


def test_non_incremental_search_escape_restores_the_line() -> None:
    mode = with_history("one", "two", text="draft")
    non_incremental(mode, "Alt-p", "tw")
    press(mode, "Escape")
    assert line_of(mode) == "draft"


@pytest.mark.xfail(
    strict=True,
    reason="Return with an empty query raises UnboundLocalError",
)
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
