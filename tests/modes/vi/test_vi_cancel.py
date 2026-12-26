"""Commands of the vi mode which are canceled or fail."""

from typing import Any

import pytest

from tests.modes.helpers import press, type_text

from .command_mode import command_mode, state


@pytest.mark.parametrize(
    "keys", ["d", "3d", "d3", "c", "y", "3", "f", "df", "r", "3r", "y2t"]
)
@pytest.mark.parametrize("key", ["Escape", "Left", "Home"])
def test_escape_or_another_key_cancels_a_command(key: str, keys: str) -> None:
    mode = command_mode("abc def")
    type_text(mode, keys)
    press(mode, key)
    assert state(mode) == ("abc def", 0)
    type_text(mode, "x")
    assert state(mode) == ("bc def", 0)


@pytest.mark.parametrize(
    "keys", ["fz", "dfz", "Tz", ";", "d%", "dQ", "3Q", "dy", "yd", "di", "3p", "*"]
)
def test_a_command_which_fails_is_over(keys: str) -> None:
    mode = command_mode("abc def")
    type_text(mode, keys)
    bell: Any = mode.rlobj._bell
    bell.assert_called_once()
    type_text(mode, "x")
    assert state(mode) == ("bc def", 0)


def test_a_canceled_command_is_not_repeated() -> None:
    mode = command_mode("abc def")
    type_text(mode, "xd")
    press(mode, "Escape")
    type_text(mode, "ldQ.")
    assert state(mode) == ("b def", 1)


@pytest.mark.parametrize("keys", ["²", "2²", "d²", "٣"])
def test_a_digit_outside_ascii_is_no_count(keys: str) -> None:
    mode = command_mode("abc def")
    type_text(mode, keys)
    bell: Any = mode.rlobj._bell
    bell.assert_called_once()
    type_text(mode, "x")
    assert state(mode) == ("bc def", 0)
