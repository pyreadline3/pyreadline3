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
    [
        (2, "two\nthree\n"),
        (3, "one\ntwo\nthree\n"),
        (9, "one\ntwo\nthree\n"),
        (0, ""),
        (-1, "one\ntwo\nthree\n"),
        (-5, "one\ntwo\nthree\n"),
    ],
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


def test_any_character_is_saved_and_read_in_utf_8(tmp_path: Path) -> None:
    # Python's own prompt of 3.13 and later reads and writes UTF-8 too.
    lines = ["caf\u00e9", "\u4e2d\u6587", "\U0001f40d = 1"]
    path = tmp_path / "history"
    filled(*lines).write_history_file(str(path))
    assert path.read_bytes().decode("utf-8").splitlines() == lines
    history = LineHistory()
    history.read_history_file(str(path))
    count = history.get_current_history_length()
    assert [history.get_history_item(index + 1) for index in range(count)] == lines


def test_a_file_of_an_older_version_is_read(tmp_path: Path) -> None:
    # Older versions wrote the code page of Windows; a line may be in either.
    path = tmp_path / "history"
    path.write_bytes("caf\u00e9\r\n".encode("mbcs") + "\u4e2d\n".encode())
    history = LineHistory()
    history.read_history_file(str(path))
    items = [history.get_history_item(index + 1) for index in range(2)]
    assert items == ["caf\u00e9", "\u4e2d"]
