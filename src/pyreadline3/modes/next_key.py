"""What the commands which take the next key make of it."""

from __future__ import annotations

import typing

if typing.TYPE_CHECKING:
    from ..keysyms import KeyPress

__all__ = ["quoted_text"]


def quoted_text(keyinfo: KeyPress) -> str:
    """Return the character of the key, chr(1) for Ctrl+A; empty without one."""
    char = keyinfo.char
    if keyinfo.control and "@" <= char <= "_":
        char = chr(ord(char) - 64)  # the console gives Ctrl+A as A
    return char.strip("\0")
