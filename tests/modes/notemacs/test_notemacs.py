from types import SimpleNamespace
from typing import Any

import pytest

from pyreadline3.modes.not_emacs_mode import NotEmacsMode
from tests.modes.helpers import key_event, line_of, make_mode


def event(description: str) -> Any:
    key = key_event(description)
    return SimpleNamespace(keyinfo=key.tuple(), char=key.char)


def dispatch(mode: NotEmacsMode, description: str) -> Any:
    func = mode.key_dispatch.get(key_event(description).tuple(), mode.self_insert)
    return func(event(description))


def script(mode: NotEmacsMode, *descriptions: str) -> None:
    mode.rlobj.console.getkeypress.side_effect = [event(d) for d in descriptions]


def test_mode_is_named_notemacs() -> None:
    mode = make_mode(NotEmacsMode)
    assert mode.mode == "notemacs"
    assert repr(mode) == "<NotEmacsMode>"


@pytest.mark.parametrize(
    ("key", "point"),
    [("Home", 0), ("End", 5), ("Left", 4), ("Control-b", 4)],
)
def test_movement_keys(key: str, point: int) -> None:
    mode = make_mode(NotEmacsMode, "hello")
    dispatch(mode, key)
    assert mode.l_buffer.point == point


def test_right_arrow_moves_forward() -> None:
    mode = make_mode(NotEmacsMode, "hello")
    mode.l_buffer.point = 1
    dispatch(mode, "Right")
    assert mode.l_buffer.point == 2


@pytest.mark.parametrize(
    ("key", "point", "expected"),
    [("Delete", 1, "hllo"), ("Control-d", 1, "hllo"), ("BackSpace", 2, "hllo")],
)
def test_deleting_keys(key: str, point: int, expected: str) -> None:
    mode = make_mode(NotEmacsMode, "hello")
    mode.l_buffer.point = point
    dispatch(mode, key)
    assert line_of(mode) == expected


def test_return_finishes_the_line() -> None:
    assert dispatch(make_mode(NotEmacsMode), "Return") is True


def test_self_insert_inserts_a_character() -> None:
    mode = make_mode(NotEmacsMode)
    mode.self_insert(SimpleNamespace(char="x"))  # type: ignore[arg-type]
    assert line_of(mode) == "x"


@pytest.mark.xfail(
    strict=True,
    reason="readline raises AttributeError: the mode never sets next_meta",
)
def test_readline_returns_the_typed_line_with_newline() -> None:
    mode = make_mode(NotEmacsMode)
    script(mode, "h", "i", "Return")
    assert mode.readline("P> ") == "hi\n"
    assert mode._history.get_history_item(1) == "hi"
