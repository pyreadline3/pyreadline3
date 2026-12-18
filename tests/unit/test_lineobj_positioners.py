from typing import Any, Callable

import pytest

from pyreadline3.errors import NotAWordError
from pyreadline3.lineeditor import lineobj
from pyreadline3.lineeditor.current_word import CurrentWord
from pyreadline3.lineeditor.end_of_line import EndOfLine
from pyreadline3.lineeditor.line_positioner import LinePositioner
from pyreadline3.lineeditor.lineobj import NextWord, PrevWord, TextLine
from pyreadline3.lineeditor.next_char import NextChar
from pyreadline3.lineeditor.next_word_end import NextWordEnd
from pyreadline3.lineeditor.next_word_start import NextWordStart
from pyreadline3.lineeditor.point import Point
from pyreadline3.lineeditor.prev_char import PrevChar
from pyreadline3.lineeditor.prev_space import PrevSpace
from pyreadline3.lineeditor.prev_word_end import PrevWordEnd
from pyreadline3.lineeditor.prev_word_start import PrevWordStart
from pyreadline3.lineeditor.start_of_line import StartOfLine
from pyreadline3.lineeditor.word_end import WordEnd
from pyreadline3.lineeditor.word_start import WordStart

Positioner = Callable[[TextLine], int]


def at(text: str, point: int) -> TextLine:
    return TextLine(text, point=point)


@pytest.mark.parametrize(
    ("positioner", "text", "point", "expected"),
    [
        (NextChar, "abc", 1, 2),
        (NextChar, "abc", 3, 3),
        (PrevChar, "abc", 2, 1),
        (PrevChar, "abc", 0, 0),
        (StartOfLine, "abc", 2, 0),
        (EndOfLine, "abc", 1, 3),
        (Point, "abc", 2, 2),
        (NextWordStart, "foo bar baz", 0, 4),
        (NextWordStart, "foo bar baz", 9, 11),
        (PrevWordStart, "foo bar baz", 11, 8),
        (PrevWordStart, "foo bar baz", 5, 4),
        (NextWordEnd, "foo bar baz", 0, 3),
        (PrevWordEnd, "foo bar baz", 11, 7),
        (PrevSpace, "foo bar baz", 11, 8),
        (PrevSpace, "foo bar  ", 9, 4),
    ],
)
def test_positioner_returns_expected_index(
    positioner: Positioner, text: str, point: int, expected: int
) -> None:
    assert positioner(at(text, point)) == expected


@pytest.mark.parametrize(
    ("positioner", "point", "expected"),
    [(WordStart, 6, 4), (WordStart, 4, 4), (WordEnd, 4, 7)],
)
def test_word_boundary_inside_a_word(
    positioner: Positioner, point: int, expected: int
) -> None:
    assert positioner(at("foo bar baz", point)) == expected


@pytest.mark.parametrize("positioner", [WordStart, WordEnd])
def test_word_boundary_between_words_raises(positioner: Positioner) -> None:
    with pytest.raises(NotAWordError):
        positioner(at("foo  bar", 4))


def test_not_a_word_error_is_an_index_error() -> None:
    assert issubclass(NotAWordError, IndexError)


def test_all_positioners_are_listed_by_name() -> None:
    names = [name for name, _ in lineobj.all_positioners]
    assert "NextChar" in names
    assert "WordEnd" in names
    assert names == sorted(names)


@pytest.mark.parametrize(
    ("line_slice", "point", "expected"),
    [
        (CurrentWord, 5, "bar"),
        (NextWord, 0, "bar"),
        (PrevWord, 7, "foo"),
    ],
)
def test_line_slice_selects_word(
    line_slice: Callable[[TextLine], slice], point: int, expected: str
) -> None:
    line = at("foo bar baz", point)
    assert line[line_slice].get_line_text() == expected


@pytest.mark.parametrize(
    ("key", "expected"),
    [
        (slice(1, 3), "bc"),
        (slice(None, 2), "ab"),
        (slice(2, None), "cd"),
        (slice(Point, EndOfLine), "cd"),
        (slice(StartOfLine, Point), "ab"),
    ],
)
def test_slicing_returns_text_line(key: slice, expected: str) -> None:
    result = at("abcd", 2)[key]
    assert isinstance(result, TextLine)
    assert result.get_line_text() == expected


def test_slicing_with_step_is_rejected() -> None:
    with pytest.raises(RuntimeError):
        at("abcd", 0)[::2]


def test_indexing_by_position_and_positioner() -> None:
    line = at("abcd", 1)
    assert line[2] == "c"
    assert line[Point] == "b"
    assert line[NextChar] == "c"


def test_indexing_with_a_tuple_is_rejected() -> None:
    with pytest.raises(IndexError):
        at("abcd", 0)[1, 2]


def test_point_can_be_set_with_a_positioner() -> None:
    line = at("foo bar", 0)
    line.point = EndOfLine
    assert line.point == len("foo bar")


def test_copy_is_independent_and_keeps_point_and_mark() -> None:
    line = TextLine("abc", point=2, mark=1)
    clone = line.copy()
    clone.set_line("x")
    assert (line.get_line_text(), line.point, line.mark) == ("abc", 2, 1)
    assert clone.get_line_text() == "x"


def test_text_line_from_text_line_can_override_point_and_mark() -> None:
    clone = TextLine(TextLine("abc", point=1), point=3, mark=2)
    assert (clone.point, clone.mark) == (3, 2)


def test_visible_width_counts_tabs_as_eight_columns() -> None:
    assert TextLine("a\tb", point=0).visible_line_width(3) == 10


def test_visible_width_counts_wide_characters_twice() -> None:
    assert TextLine("a中", point=0).visible_line_width(2) == 3


def test_text_line_helpers() -> None:
    line = TextLine("Hello", point=0)
    assert line.startswith("He")
    assert line.endswith("lo")
    assert "ell" in line
    assert len(line) == 5
    assert line.upper().get_line_text() == "HELLO"
    assert line.lower().get_line_text() == "hello"


def test_repr_names_the_text_point_and_mark() -> None:
    assert "point=1,mark=-1" in repr(TextLine("a", point=1))


def test_delete_by_slice_moves_point_back() -> None:
    line = at("foo bar", 6)
    del line[1:3]
    assert (line.get_line_text(), line.point) == ("f bar", 4)


def test_assigning_to_a_slice_replaces_text() -> None:
    line = at("foo bar", 0)
    line[0:3] = "xy"
    assert line.get_line_text() == "xy bar"


def test_undo_restores_earlier_text() -> None:
    line = TextLine("abc", point=1)
    line.push_undo()
    line.set_line("abXc", 3)
    line.push_undo()
    line.pop_undo()
    assert (line.get_line_text(), line.point) == ("abc", 1)


def test_undo_with_one_entry_clears_the_line() -> None:
    line = TextLine("abc", point=1)
    line.push_undo()
    line.pop_undo()
    assert line.get_line_text() == ""


@pytest.mark.xfail(
    strict=True,
    reason="quoted_text() raises TypeError for a NUL character in the line",
)
def test_quoted_text_survives_a_nul_character() -> None:
    assert TextLine("a\0b").quoted_text() is not None


@pytest.mark.xfail(
    strict=True,
    reason="the base positioner builds NotImplementedError but never raises it",
)
def test_base_positioner_is_abstract() -> None:
    with pytest.raises(NotImplementedError):
        LinePositioner()(at("a", 0))


@pytest.mark.xfail(
    strict=True,
    reason="WordEnd gives the last character on the last letter of a word, "
    "but the end of the word from any other letter",
)
def test_word_end_is_the_same_from_every_letter_of_a_word() -> None:
    end_of_word: Any = WordEnd
    assert end_of_word(at("foo bar baz", 6)) == end_of_word(at("foo bar baz", 4))
