import pytest

from pyreadline3.lineeditor import ReadLineTextBuffer
from pyreadline3.lineeditor.line_history import LineHistory


def make(*lines: str) -> LineHistory:
    history = LineHistory()
    for line in lines:
        history.add_history(line)
    return history


def texts(history: LineHistory) -> list[str]:
    return [item.get_line_text() for item in history.history]


def test_add_history_skips_empty_lines_and_consecutive_duplicates() -> None:
    assert texts(make("one", "two", "two", "", "three")) == ["one", "two", "three"]


def test_add_history_moves_cursor_past_the_end() -> None:
    assert make("one", "two").history_cursor == 2


def test_add_history_decodes_bytes() -> None:
    history = LineHistory()
    history.add_history(b"bytes")
    assert texts(history) == ["bytes"]


def test_history_items_are_one_based() -> None:
    history = make("a", "b")
    assert history.get_history_item(1) == "a"
    assert history.get_history_item(2) == "b"
    assert history.get_current_history_length() == 2


@pytest.mark.xfail(
    strict=True,
    reason="get_history_item(0) returns the last item and an index past the "
    "end raises IndexError; readline.get_history_item returns None for both",
)
@pytest.mark.parametrize("index", [0, 3])
def test_history_item_out_of_range_is_none(index: int) -> None:
    assert make("a", "b").get_history_item(index) is None


def test_history_length_can_be_changed() -> None:
    history = LineHistory()
    assert history.history_length == 100
    history.set_history_length(5)
    assert history.get_history_length() == 5


def test_clear_history_empties_list_and_cursor() -> None:
    history = make("a", "b")
    history.clear_history()
    assert (history.history, history.history_cursor) == ([], 0)


def test_previous_history_walks_back_and_keeps_typed_line() -> None:
    history = make("one", "two", "three")
    current = ReadLineTextBuffer("cur")
    seen = []
    for _ in range(4):
        history.previous_history(current)
        seen.append(current.get_line_text())
    assert seen == ["three", "two", "one", "one"]
    assert current.point == len("one")


def test_next_history_walks_forward_to_the_typed_line() -> None:
    history = make("one", "two", "three")
    current = ReadLineTextBuffer("cur")
    for _ in range(3):
        history.previous_history(current)
    seen = []
    for _ in range(3):
        history.next_history(current)
        seen.append(current.get_line_text())
    assert seen == ["two", "three", "cur"]


def test_beginning_of_history_moves_cursor_to_first_entry() -> None:
    history = make("a", "b")
    history.beginning_of_history()
    assert history.history_cursor == 0


def test_previous_history_does_not_leave_the_typed_line_in_history() -> None:
    history = make("one")
    history.previous_history(ReadLineTextBuffer(""))
    assert texts(history) == ["one"]


def test_reverse_search_finds_latest_match_first() -> None:
    history = make("alpha", "beta", "alpine", "gamma")
    assert history.reverse_search_history("al") == "alpine"
    assert history.history_cursor == 2


def test_repeated_reverse_search_goes_to_the_next_older_match() -> None:
    history = make("alpha", "beta", "alpine", "gamma")
    history.reverse_search_history("al")
    assert history.reverse_search_history("al") == "alpha"


def test_repeated_search_stays_on_the_last_match_when_none_is_left() -> None:
    history = make("beta", "alpha", "gamma")
    assert history.reverse_search_history("al") == "alpha"
    assert history.reverse_search_history("al") == "alpha"
    assert history.forward_search_history("al") == "alpha"
    assert history.history_cursor == 1


def test_reverse_search_can_find_the_first_entry() -> None:
    assert make("alpha", "beta", "gamma").reverse_search_history("alp") == "alpha"


def test_search_without_a_match_keeps_the_position() -> None:
    history = make("alpha", "beta")
    assert history.reverse_search_history("x") == ""
    assert history.forward_search_history("x") == ""
    assert history.history_cursor == 2


def test_new_search_for_the_same_text_finds_the_newest_match_again() -> None:
    history = make("alpha", "beta", "alpine")
    history.reverse_search_history("al")
    history.add_history("gamma")
    assert history.reverse_search_history("al") == "alpine"


def test_reverse_search_of_empty_history_gives_empty_text() -> None:
    assert LineHistory().reverse_search_history("a") == ""


def test_forward_search_finds_first_match_at_or_after_cursor() -> None:
    history = make("alpha", "beta", "alpine", "gamma")
    history.history_cursor = 1
    assert history.forward_search_history("al") == "alpine"


def test_forward_search_of_empty_history_gives_empty_text() -> None:
    assert LineHistory().forward_search_history("a") == ""


def test_prefix_search_backward_walks_matching_entries() -> None:
    history = make("foo1", "bar", "foo2")
    partial = ReadLineTextBuffer("fo", point=2)
    assert history.history_search_backward(partial).get_line_text() == "foo2"
    history.lastcommand = history.history_search_backward
    assert history.history_search_backward(partial).get_line_text() == "foo1"
    history.lastcommand = history.history_search_backward
    assert history.history_search_forward(partial).get_line_text() == "foo2"


def test_prefix_search_with_empty_prefix_steps_through_every_entry() -> None:
    history = make("a", "b")
    result = history.history_search_backward(ReadLineTextBuffer(""))
    assert result.get_line_text() == "b"


def test_prefix_search_in_empty_history_keeps_the_typed_line() -> None:
    result = LineHistory().history_search_backward(ReadLineTextBuffer("ab", point=2))
    assert (result.get_line_text(), result.point) == ("ab", 2)


def test_prefix_search_forward_returns_to_the_typed_line() -> None:
    history = make("foo1", "bar", "foo2")
    typed = ReadLineTextBuffer("foxy", point=2)
    found = history.history_search_backward(typed)
    history.lastcommand = history.history_search_backward
    found = history.history_search_forward(found)
    assert (found.get_line_text(), found.point) == ("foxy", 2)
    assert history.history_cursor == 3


def test_prefix_search_forward_from_the_typed_line_keeps_it() -> None:
    typed = ReadLineTextBuffer("foo", point=0)
    found = make("one").history_search_forward(typed)
    assert (found.get_line_text(), found.point) == ("foo", 0)


def test_prefix_search_in_empty_history_keeps_the_text_after_the_cursor() -> None:
    found = LineHistory().history_search_backward(ReadLineTextBuffer("abc", point=2))
    assert (found.get_line_text(), found.point) == ("abc", 2)


def test_add_history_copies_the_line_which_the_caller_goes_on_editing() -> None:
    history = LineHistory()
    line = ReadLineTextBuffer("one")
    history.add_history(line)
    line.reset_line()
    line.insert_text("two")
    history.add_history(line)
    assert texts(history) == ["one", "two"]
