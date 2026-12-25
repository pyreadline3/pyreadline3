"""Characters outside the first 65536, which Windows splits into two halves."""

from __future__ import annotations

import typing

from ..keysyms import KeyPress

if typing.TYPE_CHECKING:
    from .event import Event

__all__ = ["join_surrogates", "utf16_length"]


def utf16_length(text: str) -> int:
    """Return the length which Windows counts, two for such a character."""
    return len(text) + sum(char > "\uffff" for char in text)


def join_surrogates(event: Event, lead: str) -> str:
    """Give the key of a second half the whole character.

    ``lead`` is the first half, from the key before, or empty. Return the
    first half when this key is one, and an empty text when it is complete.
    """
    if "\ud800" <= event.char <= "\udbff":
        return event.char
    if lead and "\udc00" <= event.char <= "\udfff":
        pair = (lead + event.char).encode("utf-16-le", "surrogatepass")
        event.char = pair.decode("utf-16-le")
        event.keyinfo = KeyPress(event.char)
    return ""
