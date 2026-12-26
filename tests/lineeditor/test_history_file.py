"""The history file: what is saved, and what is read back."""

import cProfile
import importlib
import sys
from pathlib import Path
from types import SimpleNamespace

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
    assert path.read_bytes() == saved.encode()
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


@pytest.mark.parametrize("end", [b"\n", b"\r\n"])
def test_lines_are_read_with_either_end(tmp_path: Path, end: bytes) -> None:
    path = tmp_path / "history"
    path.write_bytes(b"one" + end + b"two" + end)
    history = LineHistory()
    history.read_history_file(str(path))
    assert [history.get_history_item(index + 1) for index in range(2)] == ["one", "two"]
    assert history.get_current_history_length() == 2


@pytest.mark.skipif(
    sys.version_info < (3, 13), reason="Python's own prompt is new in 3.13"
)
def test_python_s_own_prompt_reads_and_writes_the_same_file(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Python's own prompt takes a line ending in \r for part of a multi-line entry.
    wrapper = importlib.import_module("_pyrepl.readline")._ReadlineWrapper()
    reader = SimpleNamespace(history=[], get_trimmed_history=lambda length: ["c = 3"])
    monkeypatch.setattr(type(wrapper), "get_reader", lambda self: reader)  # no console
    path = tmp_path / "history"
    filled("a = 1", "b = 2").write_history_file(str(path))
    wrapper.read_history_file(str(path))
    assert reader.history == ["a = 1", "b = 2"]
    wrapper.write_history_file(str(path))
    history = LineHistory()
    history.read_history_file(str(path))
    assert history.get_current_history_length() == 1
    assert history.get_history_item(1) == "c = 3"


ODD_FILES = [
    b"",
    b"\n\n \n",
    b"no newline at the end",
    b"twice\ntwice\n\ntwice\nother\ntwice",
    b"a\r\nb\rc\n",
    b"cannot be \x81 decoded \xff\n\x81\n",
    "\u4e2d\u6587 \U0001f600\ne\u0301\n\u3000\n".encode(),
    b"nul \x00\nform\x0cfeed\nseparator\x1c\n",
]


@pytest.mark.parametrize("content", ODD_FILES)
@pytest.mark.parametrize("before", [(), ("one", "twice")])
def test_a_file_gives_what_adding_its_lines_gives(
    tmp_path: Path, content: bytes, before: tuple[str, ...]
) -> None:
    (tmp_path / "history").write_bytes(content)
    history, expected = filled(*before), filled(*before)
    history.read_history_file(str(tmp_path / "history"))
    for data in content.splitlines():
        try:
            line = data.decode("utf-8")
        except UnicodeDecodeError:
            line = data.decode("mbcs", "replace")
        expected.add_history(line.rstrip())
    assert list(map(repr, history.history)) == list(map(repr, expected.history))
    assert history.history_cursor == expected.history_cursor


@pytest.mark.parametrize("content, cursor", [(b"", 1), (b"\n", 3), (b"four", 4)])
def test_the_cursor_moves_to_the_end_if_the_file_has_a_line(
    tmp_path: Path, content: bytes, cursor: int
) -> None:
    (tmp_path / "history").write_bytes(content)
    history = filled("one", "two", "three")
    history.history_cursor = 1
    history.read_history_file(str(tmp_path / "history"))
    assert history.history_cursor == cursor


def test_loading_a_file_does_not_work_character_by_character(tmp_path: Path) -> None:
    """Count the calls, which do not depend on how busy the machine is."""
    path = tmp_path / "history"
    path.write_text("".join(f"{number:060}\n" for number in range(200)))
    history = LineHistory()
    profile = cProfile.Profile()
    profile.runcall(history.read_history_file, str(path))
    assert history.get_current_history_length() == 200
    calls = sum(entry.callcount for entry in profile.getstats())
    assert calls < 200 * 60
