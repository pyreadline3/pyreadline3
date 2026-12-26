"""Helpers for tests of the command mode of vi."""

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
