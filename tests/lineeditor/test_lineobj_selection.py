from typing import List

import pytest

from pyreadline3 import clipboard
from pyreadline3.lineeditor.lineobj import ReadLineTextBuffer


def buf(text: str, point: int) -> ReadLineTextBuffer:
    return ReadLineTextBuffer(text, point=point)


def state(buffer: ReadLineTextBuffer) -> "tuple[str, int]":
    return buffer.get_line_text(), buffer.point


def test_selection_is_not_started_when_disabled() -> None:
    buffer = buf("abc", 1)
    buffer.enable_selection = False
    buffer.forward_char_extend_selection()
    assert buffer.selection_mark == -1


def test_plain_movement_cancels_selection() -> None:
    buffer = buf("abc", 1)
    buffer.forward_char_extend_selection()
    buffer.forward_char()
    assert buffer.selection_mark == -1


def test_delete_selection_removes_text_between_mark_and_point() -> None:
    buffer = buf("hello world", 8)
    buffer.selection_mark = 2
    assert buffer.delete_selection() is True
    assert state(buffer) == ("herld", 2)


def test_delete_selection_without_selection_returns_false() -> None:
    assert buf("abc", 1).delete_selection() is False


def test_delete_char_deletes_the_selection_instead() -> None:
    buffer = buf("hello", 4)
    buffer.selection_mark = 1
    buffer.delete_char()
    assert state(buffer) == ("ho", 1)


def test_mark_is_set_at_point() -> None:
    buffer = buf("abc", 2)
    buffer.set_mark()
    assert buffer.mark == 2


@pytest.mark.parametrize(
    ("method", "selection", "expected"),
    [
        ("copy_selection_to_clipboard", 1, ["bc"]),
        ("copy_selection_to_clipboard", -1, []),
        ("cut_selection_to_clipboard", 1, ["bc"]),
        ("copy_region_to_clipboard", -1, []),
    ],
)
def test_clipboard_commands_use_the_clipboard_function(
    monkeypatch: pytest.MonkeyPatch,
    method: str,
    selection: int,
    expected: List[str],
) -> None:
    sent: List[str] = []
    monkeypatch.setattr(clipboard, "set_clipboard_text", sent.append)
    buffer = buf("abcd", 3)
    buffer.selection_mark = selection
    getattr(buffer, method)()
    assert sent == expected


def test_cut_selection_removes_the_copied_text(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(clipboard, "set_clipboard_text", lambda text: None)
    buffer = buf("abcd", 3)
    buffer.selection_mark = 1
    buffer.cut_selection_to_clipboard()
    assert state(buffer) == ("ad", 1)


def test_copy_region_copies_between_mark_and_point(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    sent: List[str] = []
    monkeypatch.setattr(clipboard, "set_clipboard_text", sent.append)
    buffer = buf("abcd", 3)
    buffer.mark = 1
    buffer.copy_region_to_clipboard()
    assert sent == ["bc"]


def test_clipboard_is_not_used_when_disabled(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    sent: List[str] = []
    monkeypatch.setattr(clipboard, "set_clipboard_text", sent.append)
    buffer = buf("abcd", 3)
    buffer.enable_win32_clipboard = False
    buffer.to_clipboard()
    assert sent == []


def test_to_clipboard_sends_whole_line(monkeypatch: pytest.MonkeyPatch) -> None:
    sent: List[str] = []
    monkeypatch.setattr(clipboard, "set_clipboard_text", sent.append)
    buf("abcd", 3).to_clipboard()
    assert sent == ["abcd"]
