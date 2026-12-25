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
