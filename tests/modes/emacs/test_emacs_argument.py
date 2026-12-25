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


@pytest.mark.parametrize(
    ("keys", "argument"),
    [
        (("Alt-1", "Alt-2"), 12),
        (("Alt-1", "2", "Alt-0"), 120),
        (("Alt--", "2"), -2),
        (("Alt--", "Alt-1", "Alt-2"), -12),
    ],
)
def test_every_digit_is_added_to_the_argument(
    keys: "tuple[str, ...]", argument: int
) -> None:
    mode = new()
    press(mode, *keys)
    assert mode.argument == argument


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


def test_return_accepts_the_line_and_drops_the_argument() -> None:
    mode = new("abc")
    assert press(mode, "Alt-2", "Return") is True
    assert mode.prompt == ">>> "
    assert line_of(mode) == "abc"
    assert mode.argument == 0


@pytest.mark.parametrize(
    ("key", "expected"),
    [("Left", ("abcd", 2)), ("BackSpace", ("ab", 2)), ("space", ("abcd  ", 6))],
)
def test_a_key_with_a_name_gets_the_argument(
    key: str, expected: "tuple[str, int]"
) -> None:
    mode = new("abcd")
    press(mode, "Alt-2", key)
    assert (line_of(mode), mode.l_buffer.point) == expected
    assert mode.prompt == ">>> "
