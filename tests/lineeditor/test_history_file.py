"""The history file: what is saved, and what is read back."""

from pathlib import Path

import pytest

from pyreadline3.lineeditor.line_history import LineHistory


def filled(*lines: str) -> LineHistory:
    history = LineHistory()
    for line in lines:
        history.add_history(line)
    return history


@pytest.mark.parametrize(
    "length, saved",
    [(2, "two\nthree\n"), (3, "one\ntwo\nthree\n"), (9, "one\ntwo\nthree\n")],
)
def test_the_newest_lines_are_saved(tmp_path: Path, length: int, saved: str) -> None:
    history = filled("one", "two", "three")
    history.set_history_length(length)
    path = tmp_path / "history"
    history.write_history_file(str(path))
    assert path.read_text() == saved
    assert history.get_current_history_length() == 3


def test_lines_are_read_without_the_space_at_their_end(tmp_path: Path) -> None:
    path = tmp_path / "history"
    path.write_text("  one \t\n\ntwo\n")
    history = filled("before")
    history.read_history_file(str(path))
    count = history.get_current_history_length()
    items = [history.get_history_item(index + 1) for index in range(count)]
    assert items == ["before", "  one", "two"]


def test_a_missing_file_empties_the_history(tmp_path: Path) -> None:
    history = filled("before")
    history.read_history_file(str(tmp_path / "missing"))
    assert history.get_current_history_length() == 0
