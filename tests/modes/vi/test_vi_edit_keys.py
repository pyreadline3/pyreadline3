"""The keys of the vi mode which change the line."""

import pytest

from tests.modes.helpers import press, type_text

from .command_mode import command_mode, state


@pytest.mark.parametrize(
    ("keys", "expected"),
    [
        ("x", ("abdef", 1)),
        ("2x", ("abef", 1)),
        ("dl", ("abdef", 1)),
        ("rX", ("abXdef", 1)),
        ("~", ("abCdef", 2)),
        ("P", ("abcdef", 1)),
    ],
)
def test_backspace_after_a_command_moves_to_the_left(
    keys: str, expected: "tuple[str, int]"
) -> None:
    mode = command_mode("abcdef", 2)
    type_text(mode, keys)
    press(mode, "BackSpace")
    assert state(mode) == expected


def test_backspace_with_a_count_and_after_d() -> None:
    mode = command_mode("abcdef", 5)
    type_text(mode, "2")
    press(mode, "BackSpace")
    assert state(mode) == ("abcdef", 3)
    type_text(mode, "xd")
    press(mode, "BackSpace")
    assert state(mode) == ("abef", 2)


@pytest.mark.parametrize(
    ("text", "start", "keys", "expected"),
    [
        ("a bc de", 0, "cw", "X bc de"),
        ("a bc de", 0, "cW", "X bc de"),
        ("a bc de", 0, "2cw", "X de"),
        ("a bc de", 0, "c2w", "X de"),
        ("ab cd", 1, "cw", "aX cd"),
        ("ab cd", 0, "cw", "X cd"),
        ("ab cd", 0, "3cw", "X"),
        ("a.b c", 1, "cw", "aXb c"),
        ("a.b c", 1, "cW", "aX c"),
        ("a.b c", 0, "cw", "X.b c"),
        ("a  bc de", 1, "cw", "aX bc de"),
        ("a  bc de", 1, "cW", "aX bc de"),
        ("a  bc de", 1, "2cw", "aX de"),
        ("a  bc de", 1, "2cW", "aX de"),
        ("", 0, "cw", "X"),
        ("a bc", 0, "ce", "X"),
    ],
)
def test_cw_changes_up_to_the_end_of_the_word(
    text: str, start: int, keys: str, expected: str
) -> None:
    mode = command_mode(text, start)
    type_text(mode, keys + "X")
    assert state(mode)[0] == expected
