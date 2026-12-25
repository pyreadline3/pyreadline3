import pytest

from pyreadline3.modes import ViMode
from tests.modes.helpers import line_of, make_mode, press, type_text


def command_mode(text: str, point: int = 0) -> ViMode:
    """Type text in insert mode, leave it with Escape and go to point."""
    mode = make_mode(ViMode)
    type_text(mode, text)
    press(mode, "Escape")
    mode.l_buffer.point = point
    return mode


def state(mode: ViMode) -> tuple[str, int]:
    return line_of(mode), mode.l_buffer.point


def test_mode_starts_in_insert_mode_and_inserts_typed_text() -> None:
    mode = make_mode(ViMode)
    type_text(mode, "hello world")
    assert mode.vi_is_insert_mode
    assert state(mode) == ("hello world", 11)


def test_escape_leaves_insert_mode_and_steps_back_one_character() -> None:
    mode = make_mode(ViMode)
    type_text(mode, "abc")
    press(mode, "Escape")
    assert not mode.vi_is_insert_mode
    assert mode.l_buffer.point == 2


def test_escape_in_command_mode_rings_the_bell() -> None:
    mode = command_mode("abc")
    press(mode, "Escape")
    mode.rlobj._bell.assert_called_once()  # type: ignore[attr-defined]


@pytest.mark.parametrize(
    ("keys", "start", "point"),
    [
        ("w", 0, 6),
        ("b", 6, 0),
        ("$", 0, 10),
        ("0", 5, 0),
        ("^", 5, 0),
        ("l", 0, 1),
        ("h", 3, 2),
        ("e", 0, 4),
        ("W", 0, 6),
        ("B", 8, 6),
        ("fo", 0, 4),
        ("to", 0, 3),
        ("%", 0, 0),
    ],
)
def test_motions_move_the_cursor(keys: str, start: int, point: int) -> None:
    mode = command_mode("hello world", start)
    type_text(mode, keys)
    assert mode.l_buffer.point == point


@pytest.mark.parametrize(
    ("keys", "expected"),
    [
        ("x", ("ello world", 0)),
        ("3x", ("lo world", 0)),
        ("dw", ("world", 0)),
        ("d$", ("", 0)),
        ("dl", ("ello world", 0)),
        ("D", ("", 0)),
        ("rJ", ("Jello world", 0)),
        ("~", ("Hello world", 1)),
        ("cwbye", ("bye world", 3)),
    ],
)
def test_edit_commands(keys: str, expected: tuple[str, int]) -> None:
    mode = command_mode("hello world")
    type_text(mode, keys)
    if keys.startswith("cw"):
        press(mode, "Escape")
        expected = ("bye world", 2)
    assert state(mode) == expected


def test_insert_commands_enter_insert_mode_at_the_right_place() -> None:
    mode = command_mode("abc", 1)
    type_text(mode, "aX")
    assert state(mode) == ("abXc", 3)
    press(mode, "Escape")
    type_text(mode, "IY")
    assert line_of(mode) == "YabXc"
    press(mode, "Escape")
    type_text(mode, "AZ")
    assert line_of(mode) == "YabXcZ"


@pytest.mark.parametrize("keys", ["y4w", "4yw", "2y2w"])
def test_counts_of_a_yank_are_multiplied(keys: str) -> None:
    mode = command_mode("1 2 3 4 5 6")
    type_text(mode, keys + "P")
    assert line_of(mode) == "1 2 3 4 1 2 3 4 5 6"


@pytest.mark.parametrize("keys", ["5|", "5l", "$", "w", "e"])
def test_motions_on_an_empty_line_stay_at_its_start(keys: str) -> None:
    mode = command_mode("")
    type_text(mode, keys)
    assert state(mode) == ("", 0)
    type_text(mode, "iX")
    assert line_of(mode) == "X"


def test_undo_restores_the_text_before_the_last_change() -> None:
    mode = command_mode("hello", 0)
    type_text(mode, "xu")
    assert line_of(mode) == "hello"


def test_yank_and_paste_put_the_deleted_word_back() -> None:
    mode = command_mode("hello world")
    type_text(mode, "dwP")
    assert line_of(mode) == "hello world"


@pytest.mark.parametrize(
    ("keys", "left", "deleted"),
    [
        ("D", "abc ", "def ghi"),
        ("C", "abc ", "def ghi"),
        ("s", "abc ef ghi", "d"),
        ("2s", "abc f ghi", "de"),
        ("S", "", "abc def ghi"),
    ],
)
def test_deleted_text_is_kept_for_paste(keys: str, left: str, deleted: str) -> None:
    mode = command_mode("abc def ghi", 4)
    type_text(mode, keys)
    press(mode, "Escape")
    assert line_of(mode) == left
    mode.l_buffer.set_line("")
    type_text(mode, "P")
    assert line_of(mode) == deleted


@pytest.mark.parametrize("keys", ["x", "D", "dd", "dh", "yy"])
def test_a_deletion_of_nothing_keeps_the_yanked_text(keys: str) -> None:
    mode = command_mode("abc")
    type_text(mode, "dw" + keys + "P")
    assert line_of(mode) == "abc"


def test_paste_after_an_overwrite_inserts() -> None:
    mode = command_mode("abc def")
    type_text(mode, "ywRxy")
    press(mode, "Escape")
    type_text(mode, "$P")
    assert line_of(mode) == "xyc deabc f"


def test_an_overwrite_ends_with_the_line() -> None:
    mode = command_mode("abc")
    type_text(mode, "Rxy")
    press(mode, "Return")
    assert not mode.l_buffer.overwrite


def test_paste_after_the_cursor() -> None:
    mode = command_mode("hello world")
    type_text(mode, "dwp")
    assert line_of(mode) == "whello orld"


def test_paste_into_an_empty_line_inserts_the_yanked_text() -> None:
    mode = command_mode("ab")
    type_text(mode, "dwp")
    assert state(mode) == ("ab", 1)


@pytest.mark.parametrize("key", ["End", "Right"])
@pytest.mark.parametrize(
    ("keys", "expected"),
    [("", "abc"), ("p", "abca"), ("aX", "abcX"), ("iX", "abXc"), ("x", "ab")],
)
def test_the_cursor_of_the_command_mode_stays_on_the_line(
    keys: str, expected: str, key: str
) -> None:
    mode = command_mode("abc")
    type_text(mode, "yl$")
    press(mode, key)
    assert mode.l_buffer.point == 2
    type_text(mode, keys)
    assert line_of(mode) == expected


@pytest.mark.parametrize("text", ["hello world", "x", ""])
@pytest.mark.parametrize("keys", ["dd", "3dd", "d2d"])
def test_dd_deletes_the_whole_line(keys: str, text: str) -> None:
    mode = command_mode(text)
    type_text(mode, keys)
    assert state(mode) == ("", 0)


def test_dd_keeps_the_line_for_undo_and_paste() -> None:
    mode = command_mode("hello world", 4)
    type_text(mode, "ddP")
    assert line_of(mode) == "hello world"
    type_text(mode, "ddu")
    assert line_of(mode) == "hello world"


def test_dd_is_repeated_by_dot() -> None:
    mode = command_mode("hello world")
    type_text(mode, "dduw.")
    assert state(mode) == ("", 0)


@pytest.mark.parametrize("keys", ["yy", "2yy", "y2y"])
def test_yy_yanks_the_whole_line_and_leaves_the_cursor(keys: str) -> None:
    mode = command_mode("abc", 1)
    type_text(mode, keys)
    assert state(mode) == ("abc", 1)
    type_text(mode, "P")
    assert line_of(mode) == "aabcbc"


@pytest.mark.parametrize("keys", ["cc", "3cc"])
def test_cc_changes_the_whole_line(keys: str) -> None:
    mode = command_mode("abc", 1)
    type_text(mode, keys)
    assert mode.vi_is_insert_mode
    type_text(mode, "X")
    press(mode, "Escape")
    assert state(mode) == ("X", 0)
    type_text(mode, "P")
    assert line_of(mode) == "abcX"


def test_return_accepts_the_line_into_history() -> None:
    mode = make_mode(ViMode)
    type_text(mode, "abc")
    assert press(mode, "Return") is True
    assert mode._history.get_history_item(1) == "abc"


def test_control_d_on_an_empty_line_signals_end_of_file() -> None:
    with pytest.raises(EOFError):
        press(make_mode(ViMode), "Control-d")


@pytest.mark.parametrize("key", ["Control-d", "Control-z"])
def test_end_of_file_keys_accept_a_line_with_text(key: str) -> None:
    # GNU readline does so with Ctrl+D.
    mode = make_mode(ViMode)
    type_text(mode, "abc")
    assert press(mode, key) is True
    assert line_of(mode) == "abc"
    assert mode._history.get_history_item(1) == "abc"


def test_control_d_in_command_mode() -> None:
    assert press(command_mode("abc"), "Control-d") is True
    with pytest.raises(EOFError):
        press(command_mode(""), "Control-d")


def test_backspace_in_insert_mode_deletes_the_previous_character() -> None:
    mode = make_mode(ViMode)
    type_text(mode, "abc")
    press(mode, "BackSpace")
    assert line_of(mode) == "ab"


def test_history_keys_recall_older_lines() -> None:
    mode = make_mode(ViMode)
    mode.add_history("one")
    mode.add_history("two")
    press(mode, "Control-p")
    assert line_of(mode) == "two"
    press(mode, "Control-p")
    assert line_of(mode) == "one"
    press(mode, "Control-n")
    assert line_of(mode) == "two"


def test_unknown_command_key_rings_the_bell() -> None:
    mode = command_mode("abc")
    type_text(mode, "Q")
    mode.rlobj._bell.assert_called()  # type: ignore[attr-defined]


def test_representation_names_the_mode() -> None:
    assert repr(make_mode(ViMode)) == "<ViMode>"
