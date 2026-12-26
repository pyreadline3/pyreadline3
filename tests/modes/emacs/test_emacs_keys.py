import pytest

from pyreadline3.keysyms import KeyPress
from pyreadline3.modes.emacs_mode import EmacsMode
from tests.modes.helpers import key_event, line_of, make_mode, press, type_text


def new(text: str = "", point: int | None = None) -> EmacsMode:
    mode = make_mode(EmacsMode, text)
    if point is not None:
        mode.l_buffer.point = point
    return mode


def history(mode: EmacsMode) -> list[str]:
    return [item.get_line_text() for item in mode._history.history]


def test_typed_characters_are_inserted() -> None:
    mode = new()
    type_text(mode, "hello world")
    assert (line_of(mode), mode.l_buffer.point) == ("hello world", 11)


def test_return_accepts_the_line_and_stores_it_in_history() -> None:
    mode = new()
    type_text(mode, "abc")
    assert press(mode, "Return") is True
    assert history(mode) == ["abc"]


def test_other_keys_do_not_finish_the_line() -> None:
    assert press(new("abc"), "Control-a") is False


@pytest.mark.parametrize(
    ("keys", "point"),
    [
        (("Control-a",), 0),
        (("Home",), 0),
        (("Control-a", "Control-e"), 7),
        (("End",), 7),
        (("Control-a", "Right"), 1),
        (("Control-b",), 6),
        (("Left", "Left"), 5),
        (("Control-a", "Control-f", "Control-f"), 2),
        (("Control-a", "Control-Right"), 3),
        (("Control-Left",), 4),
        (("Control-a", "Alt-b"), 0),
    ],
)
def test_movement_keys(keys: "tuple[str, ...]", point: int) -> None:
    mode = new("foo bar")
    press(mode, *keys)
    assert mode.l_buffer.point == point


@pytest.mark.xfail(
    strict=True,
    reason="Alt-f moves to the start of the next word; GNU readline and the "
    "docstring move to the end of the current word",
)
def test_alt_f_moves_to_the_end_of_the_word() -> None:
    mode = new("foo bar baz")
    press(mode, "Control-a", "Alt-f")
    assert mode.l_buffer.point == 3


@pytest.mark.parametrize(
    ("keys", "point", "expected", "start"),
    [
        (("Control-d",), 1, "ac", 1),
        (("Delete",), 0, "bc", 0),
        (("BackSpace",), 2, "ac", 1),
        (("Control-h",), 3, "ab", 2),
        (("Control-k",), 1, "a", 1),
        (("Control-w",), 3, "", 0),
        (("Control-BackSpace",), 3, "", 0),
        (("Control-Delete",), 0, "", 0),
        (("Escape",), 2, "", 0),
    ],
)
def test_deleting_keys(
    keys: "tuple[str, ...]", point: int, expected: str, start: int
) -> None:
    mode = new("abc", point)
    press(mode, *keys)
    assert (line_of(mode), mode.l_buffer.point) == (expected, start)


def test_meta_d_kills_the_next_word() -> None:
    mode = new("foo bar baz", 4)
    press(mode, "Meta-d")
    assert line_of(mode) == "foo  baz"


def test_control_d_on_an_empty_line_signals_end_of_file() -> None:
    with pytest.raises(EOFError):
        press(new(), "Control-d")


def test_control_z_on_an_empty_line_signals_end_of_file() -> None:
    with pytest.raises(EOFError):
        press(new(), "Control-z")


def test_kill_line_then_yank_restores_the_text() -> None:
    mode = new("foo bar", 3)
    press(mode, "Control-k", "Control-y")
    assert line_of(mode) == "foo bar"


def test_undo_removes_the_last_typed_character() -> None:
    mode = new()
    type_text(mode, "ab")
    press(mode, "Control-z")
    assert line_of(mode) == "a"


@pytest.mark.parametrize(
    "key", ["Control-t", "Alt-t", "Control-u", "Alt-u", "Alt-l", "Alt-c"]
)
@pytest.mark.xfail(
    strict=True,
    reason="the readline default binding is missing from init_editing_mode",
)
def test_readline_default_edit_keys_are_bound(key: str) -> None:
    mode = new("foo bar")
    assert key_event(key).tuple() in mode.key_dispatch


def test_selection_keys_select_and_typing_replaces_the_selection() -> None:
    mode = new("hello", 0)
    press(mode, "Shift-Right", "Shift-Right")
    type_text(mode, "J")
    assert line_of(mode) == "Jllo"


def test_shift_end_selects_to_the_end_of_the_line() -> None:
    mode = new("hello", 2)
    press(mode, "Shift-End", "BackSpace")
    assert line_of(mode) == "he"


def test_unbound_special_keys_are_ignored() -> None:
    mode = new("abc")
    assert press(mode, "F5") is False
    assert line_of(mode) == "abc"


def test_unbound_control_chords_are_ignored() -> None:
    mode = new("abc")
    press(mode, "Control-j")
    assert line_of(mode) == "abc"


def test_history_keys_walk_through_previous_lines() -> None:
    mode = new()
    mode.add_history("one")
    mode.add_history("two")
    press(mode, "Control-p")
    assert line_of(mode) == "two"
    press(mode, "Control-p")
    assert line_of(mode) == "one"
    press(mode, "Control-n")
    assert line_of(mode) == "two"


def test_alt_less_and_alt_greater_jump_to_the_ends_of_the_history() -> None:
    mode = new()
    for entry in ("one", "two", "three"):
        mode.add_history(entry)
    press(mode, "Alt->")
    assert mode._history.history_cursor == 3
    press(mode, "Alt-<")
    assert mode._history.history_cursor == 0


def test_up_arrow_recalls_lines_starting_with_the_typed_prefix() -> None:
    mode = new()
    for entry in ("foo1", "bar", "foo2"):
        mode.add_history(entry)
    type_text(mode, "fo")
    press(mode, "Up")
    assert line_of(mode) == "foo2"
    press(mode, "Up")
    assert line_of(mode) == "foo1"
    press(mode, "Down")
    assert line_of(mode) == "foo2"


def test_walking_the_history_does_not_add_the_unfinished_line() -> None:
    mode = new()
    mode.add_history("one")
    press(mode, "Control-p", "Return")
    assert history(mode) == ["one"]


def test_quoted_insert_inserts_the_next_key_verbatim() -> None:
    mode = new()
    mode.quoted_insert(None)
    mode.process_keyevent(KeyPress(char="\x11", control=True))
    assert line_of(mode) == "\x11"


def test_prefix_meta_turns_the_next_key_into_a_meta_key() -> None:
    mode = new("foo bar", 0)
    mode.prefix_meta(None)
    press(mode, "d")
    assert line_of(mode) == " bar"


def test_tab_insert_inserts_spaces_up_to_the_next_tab_stop() -> None:
    mode = new("ab")
    mode.tab_insert(None)
    assert line_of(mode) == "ab  "


def test_abort_rings_the_bell() -> None:
    mode = new("ab")
    mode.abort(None)
    mode.rlobj._bell.assert_called_once()  # type: ignore[attr-defined]


def test_key_logger_receives_the_dispatched_function_and_buffer() -> None:
    mode = new()
    seen = []
    mode.add_key_logger(lambda func, buffer: seen.append(func.__name__))
    type_text(mode, "a")
    assert seen == ["self_insert"]


def test_representation_names_the_mode() -> None:
    assert repr(new()) == "<EmacsMode>"


def test_up_keeps_the_kill_ring_and_the_settings_of_the_line() -> None:
    mode = new("foo bar", 3)
    mode.add_history("one")
    mode.l_buffer.enable_selection = False
    press(mode, "Control-k", "Escape", "Up", "Control-y")
    assert line_of(mode) == "onefoo"
    assert mode.l_buffer.enable_selection is False


def test_up_drops_the_selection() -> None:
    mode = new("ab", 0)
    mode.add_history("abc")
    press(mode, "Shift-Right", "Shift-Left", "Up")
    type_text(mode, "x")
    assert line_of(mode) == "abcx"


@pytest.mark.parametrize("keys", [("Up", "Down"), ("Control-p", "Alt->")])
def test_going_back_down_the_history_gives_the_typed_line(
    keys: "tuple[str, ...]",
) -> None:
    mode = new()
    mode.add_history("one")
    mode.add_history("two")
    type_text(mode, "t")
    press(mode, keys[0])
    assert line_of(mode) == "two"
    press(mode, keys[1])
    assert line_of(mode) == "t"
    assert history(mode) == ["one", "two"]


def test_alt_greater_keeps_the_line_when_the_history_is_empty() -> None:
    mode = new("foo")
    press(mode, "Alt->")
    assert line_of(mode) == "foo"


def test_alt_less_shows_the_first_line_of_the_history() -> None:
    mode = new()
    mode.add_history("one")
    mode.add_history("two")
    type_text(mode, "draft")
    press(mode, "Alt-<")
    assert (line_of(mode), mode.l_buffer.point) == ("one", 3)
    press(mode, "Alt->")
    assert line_of(mode) == "draft"
