"""Keys with Ctrl or Alt in the vi mode."""

from typing import Any

import pytest

from pyreadline3.keysyms import KeyPress
from pyreadline3.modes import ViMode
from tests.modes.helpers import line_of, make_mode, press, type_text

from .command_mode import command_mode, state


@pytest.mark.parametrize(
    ("text", "left"),
    [
        ("abc def", "abc "),
        ("abc def  ", "abc "),
        ("abc.def", "abc."),
        ("abc def.", "abc def"),
        ("abc .. ", "abc"),
        ("a_b", "a_"),
        ("abc", ""),
    ],
)
def test_control_w_deletes_the_word_before_the_cursor(text: str, left: str) -> None:
    mode = make_mode(ViMode)
    type_text(mode, text)
    press(mode, "Control-w")
    assert state(mode) == (left, len(left))


def test_control_u_deletes_up_to_the_start() -> None:
    mode = command_mode("abc def", 4)
    type_text(mode, "i")
    press(mode, "Control-u")
    type_text(mode, "X")
    assert state(mode) == ("Xdef", 1)


def test_the_keys_delete_in_the_command_mode_too() -> None:
    mode = command_mode("abc def ghi", 6)
    press(mode, "Control-w")
    assert state(mode) == ("abc f ghi", 4)
    press(mode, "Control-u")
    assert state(mode) == ("f ghi", 0)
    type_text(mode, "Pu")
    assert line_of(mode) == "f ghi"


def test_control_w_changes_what_dot_repeats() -> None:
    mode = command_mode("Z")
    type_text(mode, "iabc def")
    press(mode, "Control-w")
    type_text(mode, "x")
    press(mode, "Escape")
    assert line_of(mode) == "abc xZ"
    type_text(mode, ".")
    assert line_of(mode) == "abc abc xxZ"


def test_control_h_is_backspace() -> None:
    mode = make_mode(ViMode)
    type_text(mode, "abc")
    press(mode, "Control-h")
    assert line_of(mode) == "ab"
    press(mode, "Escape", "Control-h")
    assert state(mode) == ("ab", 0)


def test_the_keys_leave_the_sign_of_a_search() -> None:
    mode = command_mode("abc")
    mode.add_history("one two")
    type_text(mode, "/xy")
    press(mode, "Control-w")
    assert line_of(mode) == "/"
    type_text(mode, "one")
    press(mode, "Return")
    assert line_of(mode) == "one two"


@pytest.mark.parametrize("command", [False, True])
@pytest.mark.parametrize("key", ["Control-x", "Alt-x", "Control-Shift-w"])
def test_other_chords_ring_the_bell_and_change_nothing(key: str, command: bool) -> None:
    mode = command_mode("abc") if command else make_mode(ViMode, "abc")
    before = state(mode)
    press(mode, key)
    assert state(mode) == before
    bell: Any = mode.rlobj._bell
    bell.assert_called_once()


def test_a_named_key_with_control_types_nothing() -> None:
    # The console gives the key code of Left, 37, as the character %.
    mode = make_mode(ViMode)
    mode.process_keyevent(KeyPress("%", control=True, key_name="left"))
    assert line_of(mode) == ""


@pytest.mark.parametrize("name", ["space", "backspace"])
def test_control_with_space_or_backspace_works_as_without(name: str) -> None:
    mode = make_mode(ViMode)
    type_text(mode, "ab")
    char = {"space": " ", "backspace": "\x08"}[name]
    mode.process_keyevent(KeyPress(char, control=True, key_name=name))
    assert line_of(mode) == {"space": "ab ", "backspace": "a"}[name]
