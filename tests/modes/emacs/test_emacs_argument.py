import pytest

from pyreadline3.modes.emacs_mode import EmacsMode
from tests.modes.helpers import line_of, make_mode, press, type_text


def new(text: str = "") -> EmacsMode:
    return make_mode(EmacsMode, text)


def test_meta_digit_sets_the_argument_for_the_next_command() -> None:
    mode = new("abcdef")
    press(mode, "Alt-3", "Control-b")
    assert mode.l_buffer.point == 3
    assert mode.prompt == ">>> "


def test_meta_digit_shows_the_argument_in_the_prompt() -> None:
    mode = new()
    press(mode, "Alt-4")
    assert mode.prompt == "(arg: 4) "


def test_further_digits_extend_the_argument() -> None:
    mode = new("abcdefghijklmnopqrstuvwxyz")
    press(mode, "Alt-1")
    type_text(mode, "2")
    press(mode, "Control-b")
    assert mode.l_buffer.point == 26 - 12


@pytest.mark.xfail(
    strict=True,
    reason="a second Meta-digit starts a new argument instead of adding "
    "its digit (M-1 M-2 gives 2, GNU readline gives 12)",
)
def test_two_meta_digits_make_a_two_digit_argument() -> None:
    mode = new()
    press(mode, "Alt-1", "Alt-2")
    assert mode.argument == 12


def test_argument_repeats_a_typed_character() -> None:
    mode = new()
    press(mode, "Alt-3")
    type_text(mode, "x")
    assert line_of(mode) == "xxx"


def test_meta_minus_starts_a_negative_argument() -> None:
    mode = new("abc")
    press(mode, "Alt--")
    assert mode.argument == -1
    assert mode.prompt == "(arg: -1) "


def test_return_ends_the_argument_without_running_a_command() -> None:
    mode = new("abc")
    press(mode, "Alt-2", "Return")
    assert mode.prompt == ">>> "
    assert line_of(mode) == "abc"
