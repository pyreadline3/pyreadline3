# -*- coding: ISO-8859-1 -*-


from __future__ import annotations

import re
import typing

from .ansi_state import AnsiState as _AnsiState

if typing.TYPE_CHECKING:
    from .ansi_state import AnsiState

__all__ = ["AnsiWriter"]


terminal_escape = re.compile("(\001?\033\\[[0-9;]*m\002?)")
escape_parts = re.compile("\001?\033\\[([0-9;]*)m\002?")


defaultstate = _AnsiState(False, False, "white")

trtable = {
    0: "black",
    1: "red",
    2: "green",
    3: "yellow",
    4: "blue",
    5: "magenta",
    6: "cyan",
    7: "white",
}


class AnsiWriter:
    def __init__(self, default: int | AnsiState = defaultstate) -> None:
        if isinstance(default, _AnsiState):
            self.defaultstate: AnsiState = default
        else:
            self.defaultstate = _AnsiState()
            self.defaultstate.winattr = default

    def write_color(
        self, text: str, attr: int | AnsiState | None = None
    ) -> tuple[int, list[tuple[AnsiState, str]]]:
        """write text at current cursor position and interpret color escapes.

        return the number of characters written.
        """
        if isinstance(attr, _AnsiState):
            defaultstate = attr
        elif attr is None:  # use attribute form initial console
            attr = self.defaultstate.copy()
        else:
            defaultstate = _AnsiState()
            defaultstate.winattr = attr
            attr = defaultstate
        chunks = terminal_escape.split(text)
        n = 0  # count the characters we actually write, omitting the escapes
        res = []
        for chunk in chunks:
            m = escape_parts.match(chunk)
            if m:
                # An empty number is 0, and 01 is 1.
                parts = [part.lstrip("0") or "0" for part in m.group(1).split(";")]
                if len(parts) == 1 and parts[0] == "0":
                    attr = self.defaultstate.copy()
                    continue
                for part in parts:
                    if part == "0":  # No text attribute
                        attr = self.defaultstate.copy()
                        attr.bold = False
                    elif part == "7":  # switch on reverse
                        attr.inverse = True
                    # switch on bold (i.e. intensify foreground color)
                    elif part == "1":
                        attr.bold = True
                    elif len(part) == 2:
                        if part == "22":  # Normal foreground color
                            attr.bold = False
                        elif "30" <= part <= "37":  # set foreground color
                            attr.color = trtable[int(part) - 30]
                        elif part == "39":  # Default foreground color
                            attr.color = self.defaultstate.color
                        elif "40" <= part <= "47":  # set background color
                            attr.background = trtable[int(part) - 40]
                        elif part == "49":  # Default background color
                            attr.background = self.defaultstate.background
                continue
            n += len(chunk)

            res.append((attr.copy(), chunk))

        return n, res

    def parse_color(
        self, text: str, attr: int | AnsiState | None = None
    ) -> tuple[int, list[int]]:
        n, res = self.write_color(text, attr)
        return n, [attr.winattr for attr, text in res]


def write_color(
    text: str, attr: int | AnsiState | None = None
) -> tuple[int, list[tuple[AnsiState, str]]]:
    a = AnsiWriter(defaultstate)
    return a.write_color(text, attr)
