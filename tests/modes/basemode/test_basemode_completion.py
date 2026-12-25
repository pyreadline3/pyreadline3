import os
from pathlib import Path
from typing import Any

import pytest

from pyreadline3.modes import base_mode
from pyreadline3.modes.emacs_mode import EmacsMode
from tests.modes.helpers import line_of, make_mode


def completer_for(words: list[str]) -> Any:
    def completer(text: str, state: int) -> Any:
        matches = [word for word in words if word.startswith(text)]
        return matches[state] if state < len(matches) else None

    return completer


def mode_with(text: str, words: list[str]) -> EmacsMode:
    mode = make_mode(EmacsMode, text)
    mode.completer = completer_for(words)
    return mode


def written(mode: EmacsMode) -> str:
    return "".join(call.args[0] for call in mode.rlobj.console.write.call_args_list)


@pytest.mark.parametrize(
    ("words", "expected"),
    [
        ([], ""),
        (["abc"], "abc"),
        (["abcd", "abxy"], "ab"),
        (["Abc", "abd"], "Ab"),
        (["abc", "xyz"], ""),
    ],
)
def test_commonprefix_is_case_insensitive(words: list[str], expected: str) -> None:
    assert base_mode.commonprefix(words) == expected


def test_get_completions_sets_word_bounds_and_collects_matches() -> None:
    mode = mode_with("run foo", ["foobar", "foobaz", "other"])
    assert mode._get_completions() == ["foobar", "foobaz"]
    assert (mode.begidx, mode.endidx) == (4, 7)


def test_get_completions_without_completer_is_empty() -> None:
    assert make_mode(EmacsMode, "abc")._get_completions() == []


def test_get_completions_ignores_duplicates_and_empty_strings() -> None:
    def completer(text: str, state: int) -> Any:
        return ["a1", "", "a1", "a2", None][state]

    mode = make_mode(EmacsMode, "a")
    mode.completer = completer
    assert mode._get_completions() == ["a1", "a2"]


def test_get_completions_stops_when_completer_raises_index_error() -> None:
    def completer(text: str, state: int) -> str:
        return ["only"][state]

    mode = make_mode(EmacsMode, "o")
    mode.completer = completer
    assert mode._get_completions() == ["only"]


def test_complete_with_one_match_completes_the_word() -> None:
    mode = mode_with("run foo", ["foobar"])
    mode.complete(None)
    assert (line_of(mode), mode.l_buffer.point) == ("run foobar", 10)


def test_complete_with_several_matches_inserts_common_prefix_and_lists() -> None:
    mode = mode_with("foo", ["foobar", "foobaz"])
    mode.complete(None)
    assert line_of(mode) == "fooba"
    assert "foobar foobaz" in written(mode)
    mode.rlobj._print_prompt.assert_called_once()  # type: ignore[attr-defined]


def test_complete_lists_matches_in_columns_that_fit_the_width() -> None:
    mode = mode_with("f", ["f1", "f2", "f3", "f4"])
    mode.rlobj.console.size.return_value = (7, 25)
    mode.complete(None)
    assert written(mode) == "\nf1 f3 \nf2 f4 \n"


def test_complete_rings_bell_when_listing_is_off() -> None:
    mode = mode_with("foo", ["foobar", "foobaz"])
    mode.show_all_if_ambiguous = "off"
    mode.complete(None)
    assert line_of(mode) == "fooba"
    mode.rlobj._bell.assert_called_once()  # type: ignore[attr-defined]
    mode.rlobj.console.write.assert_not_called()


def test_complete_rings_bell_without_matches() -> None:
    mode = mode_with("zzz", ["foo"])
    mode.complete(None)
    assert line_of(mode) == "zzz"
    mode.rlobj._bell.assert_called_once()  # type: ignore[attr-defined]


def test_complete_resets_the_numeric_argument() -> None:
    mode = mode_with("foo", ["foobar"])
    mode.argument = 5
    mode.complete(None)
    assert mode.argument == 0


def test_possible_completions_lists_without_changing_the_line() -> None:
    mode = mode_with("foo", ["foobar", "foobaz"])
    mode.possible_completions(None)
    assert line_of(mode) == "foo"
    assert "foobar foobaz" in written(mode)


def test_insert_completions_inserts_every_match_followed_by_space() -> None:
    mode = mode_with("x foo", ["foobar", "foobaz"])
    mode.insert_completions(None)
    assert line_of(mode) == "x foobar foobaz "


def test_menu_complete_leaves_the_line_alone() -> None:
    mode = mode_with("foo", ["foobar"])
    mode.menu_complete(None)
    assert line_of(mode) == "foo"


@pytest.fixture
def files(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    (tmp_path / "notes.txt").write_text("")
    (tmp_path / "notes_dir").mkdir()
    monkeypatch.chdir(tmp_path)
    return tmp_path


def test_filesystem_completion_marks_directories(files: Path) -> None:
    mode = make_mode(EmacsMode, "cat notes")
    mode.complete_filesystem = "on"
    assert sorted(mode._get_completions()) == ["notes.txt", "notes_dir" + os.sep]


def test_filesystem_completion_does_not_mark_directories_when_off(
    files: Path,
) -> None:
    mode = make_mode(EmacsMode, "cat notes_")
    mode.complete_filesystem = "on"
    mode.mark_directories = "off"
    assert mode._get_completions() == ["notes_dir"]


def test_filesystem_completion_is_skipped_when_completer_matches(
    files: Path,
) -> None:
    mode = mode_with("cat notes", ["notes_custom"])
    mode.complete_filesystem = "on"
    assert mode._get_completions() == ["notes_custom"]


def test_get_completions_stops_at_something_other_than_text() -> None:
    results: list[Any] = ["a1", 5, "a2"]
    mode = make_mode(EmacsMode, "a")
    mode.completer = lambda text, state: results[state]
    assert mode._get_completions() == ["a1"]
