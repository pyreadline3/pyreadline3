from collections.abc import Callable

import pytest

from pyreadline3.lineeditor import wordmatcher as wm

TEXT = "ab  cd e"
Segmenter = Callable[[str, Callable[[str], bool]], list[int]]


def test_str_find_all_returns_every_start_index() -> None:
    assert wm.str_find_all("abcab", "ab") == [0, 3]


def test_str_find_all_returns_empty_list_without_match() -> None:
    assert wm.str_find_all("abc", "x") == []


def test_markwords_marks_word_characters_with_x() -> None:
    assert wm.markwords("a b", wm.is_word_token) == "xox"


def test_split_words_separates_runs() -> None:
    assert wm.split_words("ab cd", wm.is_word_token) == ["xx", "o", "xx"]


def test_segment_markers_show_start_and_end_of_each_word() -> None:
    assert wm.mark_start_segment("ab cd", wm.is_word_token) == "sxosx"
    assert wm.mark_end_segment("ab cd", wm.is_word_token) == "xsoxs"


def test_segment_indexes_are_start_and_exclusive_end() -> None:
    assert wm.mark_start_segment_index("ab cd", wm.is_word_token) == [0, 3]
    assert wm.mark_end_segment_index("ab cd", wm.is_word_token) == [2, 5]


@pytest.mark.parametrize(
    ("char", "expected"),
    [("a", True), ("7", True), (".", True), (" ", False), ("\t", False), ("", False)],
)
def test_is_word_token_treats_only_whitespace_as_separator(
    char: str, expected: bool
) -> None:
    assert wm.is_word_token(char) is expected
    assert wm.is_non_word_token(char) is (not expected)


def test_multi_character_string_is_not_a_word_token() -> None:
    assert wm.is_word_token("ab") is False


@pytest.mark.parametrize(
    ("segmenter", "expected"),
    [
        (wm.next_start_segment, [4, 4, 4, 4, 7, 7, 7, 8, 8]),
        (wm.next_end_segment, [2, 2, 6, 6, 6, 6, 8, 8, 8]),
        (wm.prev_start_segment, [0, 0, 0, 0, 0, 4, 4, 4, 7]),
        (wm.prev_end_segment, [0, 0, 0, 2, 2, 2, 2, 6, 6]),
    ],
)
def test_segment_tables_give_a_target_for_every_point(
    segmenter: Segmenter, expected: list[int]
) -> None:
    assert segmenter(TEXT, wm.is_word_token) == expected


def test_segment_tables_accept_a_list_of_characters() -> None:
    assert wm.next_start_segment(list(TEXT), wm.is_word_token)[0] == 4


def test_segment_tables_of_empty_text_have_one_entry() -> None:
    assert wm.next_start_segment("", wm.is_word_token) == [0]
