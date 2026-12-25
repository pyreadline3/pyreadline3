"""The motions of the vi mode, alone and after d, c or y."""

import pytest

from tests.modes.helpers import press, type_text

from .command_mode import command_mode, state


@pytest.mark.parametrize(
    ("keys", "expected"),
    [
        ("dFb", ("abcac", 4)),
        ("d2Fb", ("ac", 1)),
        ("dTb", ("abcabc", 5)),
        ("dTa", ("abcac", 4)),
        ("dFa", ("abcc", 3)),
        ("yFbP", ("abcabbc", 5)),
    ],
)
def test_a_backward_search_takes_the_text_up_to_its_character(
    keys: str, expected: "tuple[str, int]"
) -> None:
    mode = command_mode("abcabc", 5)
    type_text(mode, keys)
    assert state(mode) == expected


def test_change_back_to_a_character() -> None:
    mode = command_mode("abcabc", 5)
    type_text(mode, "cFbX")
    press(mode, "Escape")
    assert state(mode) == ("abcaXc", 4)
