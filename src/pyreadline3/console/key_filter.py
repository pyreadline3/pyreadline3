"""Which key presses of the console are keys of their own."""

from __future__ import annotations

import typing

from ..keysyms.win32_constants import VK_NUMPAD0, VK_NUMPAD9

if typing.TYPE_CHECKING:
    from .event import Event

__all__ = ["is_key", "key_modifiers"]

LEFT_OR_RIGHT_ALT = 0x0001 | 0x0002
LEFT_OR_RIGHT_CTRL = 0x0004 | 0x0008

# I don't want events for these keys, they are just a bother for my application
key_modifiers = {
    0x10: 1,  # shift key
    0x11: 1,  # control key
    0x12: 1,  # alt key
    0x5B: 1,  # windows key
}


def is_key(event: Event) -> bool:
    """Tell whether the event is a key, and not a part of another one.

    A digit of the number pad pressed with Alt is a part of the code of a
    character, which comes with the release of Alt.
    """
    if event.type != "KeyPress" or event.keycode in key_modifiers:
        return False
    is_digit = VK_NUMPAD0 <= event.keycode <= VK_NUMPAD9
    return not (
        is_digit
        and event.state & LEFT_OR_RIGHT_ALT
        and not event.state & LEFT_OR_RIGHT_CTRL
    )
