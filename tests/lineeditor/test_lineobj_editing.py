import pytest

from pyreadline3 import clipboard
from pyreadline3.lineeditor import ReadLineTextBuffer, lineobj


def buf(text: str, point: int) -> ReadLineTextBuffer:
    return ReadLineTextBuffer(text, point=point)


def state(buffer: ReadLineTextBuffer) -> "tuple[str, int]":
    return buffer.get_line_text(), buffer.point


@pytest.mark.parametrize(
    ("method", "text", "point", "expected"),
    [
        ("forward_char", "abc", 0, 1),
        ("backward_char", "abc", 3, 2),
        ("beginning_of_line", "abc", 2, 0),
        ("end_of_line", "abc", 1, 3),
        ("forward_word", "foo bar", 0, 3),
        ("forward_word", "foo bar", 3, 7),
        ("backward_word", "foo bar", 7, 4),
        ("forward_word_end", "foo bar", 0, 3),
    ],
)
def test_movement_moves_point(
    method: str, text: str, point: int, expected: int
) -> None:
    buffer = buf(text, point)
    getattr(buffer, method)()
    assert buffer.point == expected


def test_movement_with_negative_argument_goes_the_other_way() -> None:
    buffer = buf("abcdef", 3)
    buffer.forward_char(-2)
    assert buffer.point == 1
    buffer.backward_char(-2)
    assert buffer.point == 3


def test_movement_stops_at_the_ends_of_the_line() -> None:
    buffer = buf("ab", 1)
    buffer.forward_char(10)
    assert buffer.point == 2
    buffer.backward_char(10)
    assert buffer.point == 0


def test_backward_word_end_moves_to_the_end_of_the_previous_word() -> None:
    buffer = buf("foo bar baz", 11)
    buffer.backward_word_end()
    assert buffer.point == 7


def test_insert_text_inserts_at_point_and_advances() -> None:
    buffer = buf("ac", 1)
    buffer.insert_text("b")
    assert state(buffer) == ("abc", 2)


def test_insert_text_repeats_with_argument() -> None:
    buffer = buf("", 0)
    buffer.insert_text("ab", 3)
    assert state(buffer) == ("ababab", 6)


def test_insert_text_replaces_selection() -> None:
    buffer = buf("hello world", 5)
    buffer.selection_mark = 0
    buffer.insert_text("X")
    assert state(buffer) == ("X world", 1)


def test_overwrite_replaces_characters_under_point() -> None:
    buffer = buf("abc", 1)
    buffer.overwrite = True
    buffer.insert_text("xy")
    assert state(buffer) == ("axy", 3)


def test_overwrite_at_end_of_line_appends() -> None:
    buffer = buf("abc", 3)
    buffer.overwrite = True
    buffer.insert_text("x")
    assert state(buffer) == ("abcx", 4)


def test_yank_in_overwrite_mode_goes_past_the_end_of_the_line() -> None:
    buffer = buf("foo bar", 4)
    buffer.kill_line()
    buffer.point = 3
    buffer.overwrite = True
    buffer.yank()
    assert state(buffer) == ("foobar", 6)


@pytest.mark.parametrize(
    ("method", "text", "point", "expected"),
    [
        ("delete_char", "abc", 1, ("ac", 1)),
        ("backward_delete_char", "abc", 2, ("ac", 1)),
        ("backward_delete_char", "abc", 0, ("abc", 0)),
        ("forward_delete_word", "foo bar", 0, ("bar", 0)),
        ("backward_delete_word", "foo bar", 7, ("foo ", 4)),
        ("delete_current_word", "foo bar baz", 5, ("foo  baz", 4)),
        ("delete_horizontal_space", "foo   bar", 4, ("foobar", 3)),
        ("kill_word", "foo bar baz", 4, ("foo  baz", 4)),
        ("forward_kill_word", "foo bar", 0, (" bar", 0)),
        ("backward_kill_word", "foo bar", 7, ("foo ", 4)),
        ("unix_word_rubout", "foo bar baz", 11, ("foo bar ", 8)),
        ("unix_line_discard", "foo bar", 4, ("bar", 0)),
        ("backward_kill_line", "foo bar", 4, ("bar", 0)),
        ("kill_line", "foo bar", 3, ("foo", 3)),
        ("kill_whole_line", "foo bar", 3, ("", 0)),
    ],
)
def test_delete_and_kill_commands(
    method: str, text: str, point: int, expected: "tuple[str, int]"
) -> None:
    buffer = buf(text, point)
    getattr(buffer, method)()
    assert state(buffer) == expected


def test_delete_char_with_argument_deletes_several() -> None:
    buffer = buf("abcdef", 1)
    buffer.delete_char(3)
    assert state(buffer) == ("aef", 1)


def test_delete_char_with_negative_argument_deletes_backward() -> None:
    buffer = buf("abcdef", 3)
    buffer.delete_char(-2)
    assert state(buffer) == ("adef", 1)


@pytest.mark.parametrize(
    ("method", "killed"),
    [
        ("kill_word", "bar"),
        ("forward_kill_word", "bar"),
        ("backward_kill_word", "foo "),
        ("unix_word_rubout", "foo "),
        ("backward_kill_line", "foo "),
        ("unix_line_discard", "foo "),
    ],
)
def test_other_kills_save_text_on_the_kill_ring(method: str, killed: str) -> None:
    buffer = buf("foo bar", 4)
    getattr(buffer, method)()
    assert [text.get_line_text() for text in buffer.kill_ring] == [killed]


def test_kill_line_saves_text_on_the_kill_ring() -> None:
    buffer = buf("foo bar", 3)
    buffer.kill_line()
    assert buffer.kill_ring[0].get_line_text() == " bar"


def test_yank_inserts_the_killed_text() -> None:
    buffer = buf("foo bar", 3)
    buffer.kill_line()
    buffer.yank()
    assert state(buffer) == ("foo bar", 7)


def test_kill_ring_is_copied_to_clipboard_when_enabled(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    sent: list[str] = []
    monkeypatch.setattr(lineobj, "kill_ring_to_clipboard", True)
    monkeypatch.setattr(clipboard, "set_clipboard_text", sent.append)
    buf("foo bar", 3).kill_line()
    assert sent == [" bar"]


@pytest.mark.parametrize(
    ("method", "expected"),
    [
        ("upcase_word", "foo BAR baz"),
        ("downcase_word", "foo bar baz"),
        ("capitalize_word", "foo Bar baz"),
    ],
)
def test_case_commands_change_the_current_word_and_keep_point(
    method: str, expected: str
) -> None:
    buffer = buf("foo bAR baz", 5)
    getattr(buffer, method)()
    assert state(buffer) == (expected, 5)


@pytest.mark.parametrize(
    ("text", "point", "expected"), [("foo bar", 2, "FOO bar"), ("a b", 2, "a B")]
)
def test_case_command_on_the_last_letter_changes_the_whole_word(
    text: str, point: int, expected: str
) -> None:
    buffer = buf(text, point)
    buffer.upcase_word()
    assert state(buffer) == (expected, point)


def test_case_command_between_words_changes_nothing() -> None:
    buffer = buf("foo  bar", 4)
    buffer.upcase_word()
    assert state(buffer) == ("foo  bar", 4)


@pytest.mark.parametrize(
    ("method", "text", "point", "expected"),
    [
        ("transpose_chars", "foo bar", 4, ("foob ar", 5)),
        ("transpose_chars", "foo bar", 7, ("foo bra", 7)),
        ("transpose_chars", "foo bar", 0, ("foo bar", 0)),
        ("transpose_words", "foo bar baz", 3, ("bar foo baz", 7)),
        ("transpose_words", "foo bar", 7, ("bar foo", 7)),
    ],
)
def test_transpose(
    method: str, text: str, point: int, expected: "tuple[str, int]"
) -> None:
    buffer = buf(text, point)
    getattr(buffer, method)()
    assert state(buffer) == expected


@pytest.mark.parametrize(
    ("text", "point", "expected"),
    [
        ("foo bar baz", 4, ("bar foo baz", 7)),
        ("foo bar baz", 5, ("bar foo baz", 7)),
        ("one  three", 5, ("three  one", 10)),
        ("foo bar ", 8, ("bar foo ", 7)),
        ("  foo", 3, ("  foo", 3)),
    ],
)
def test_transpose_words_swaps_the_word_at_the_cursor_with_the_one_before(
    text: str, point: int, expected: "tuple[str, int]"
) -> None:
    buffer = buf(text, point)
    buffer.transpose_words()
    assert state(buffer) == expected


@pytest.mark.parametrize(
    ("method", "text", "point", "expected"),
    [
        ("forward_char_extend_selection", "abc", 1, (1, 2)),
        ("backward_char_extend_selection", "abc", 2, (2, 1)),
        ("end_of_line_extend_selection", "abc", 1, (1, 3)),
        ("beginning_of_line_extend_selection", "abc", 2, (2, 0)),
        ("forward_word_extend_selection", "foo bar", 0, (0, 4)),
        ("backward_word_extend_selection", "foo bar", 7, (7, 4)),
    ],
)
def test_extending_selection_marks_start_and_moves_point(
    method: str, text: str, point: int, expected: "tuple[int, int]"
) -> None:
    buffer = buf(text, point)
    getattr(buffer, method)()
    assert (buffer.selection_mark, buffer.point) == expected


@pytest.mark.parametrize("method", ["kill_line", "kill_whole_line"])
def test_killing_nothing_keeps_the_kill_ring_and_the_clipboard(
    monkeypatch: pytest.MonkeyPatch, method: str
) -> None:
    sent: list[str] = []
    buffer = buf("foo", 0)
    buffer.kill_line()
    monkeypatch.setattr(lineobj, "kill_ring_to_clipboard", True)
    monkeypatch.setattr(clipboard, "set_clipboard_text", sent.append)
    getattr(buffer, method)()
    buffer.yank()
    assert (buffer.get_line_text(), sent) == ("foo", [])
