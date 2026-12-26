"""What the commands which take the next key make of it."""

from __future__ import annotations

from ..keysyms import KeyPress

__all__ = ["quoted_text", "typed_text", "with_meta"]


def quoted_text(keyinfo: KeyPress) -> str:
    """Return the character of the key, chr(1) for Ctrl+A; empty without one."""
    char = keyinfo.char
    if keyinfo.control and "@" <= char <= "_":
        char = chr(ord(char) - 64)  # the console gives Ctrl+A as A
    return char.strip("\0")


def with_meta(keyinfo: KeyPress) -> KeyPress:
    """Return the same key with Meta."""
    k = keyinfo
    return KeyPress(k.char, k.shift, k.control, True, k.key_name)


def typed_text(keyinfo: KeyPress) -> str:
    """Return the character which a key types, or an empty text."""
    char = keyinfo.char
    if keyinfo.control or keyinfo.meta or not char or char < " ":
        return ""
    return char
