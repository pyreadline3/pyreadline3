# *****************************************************************************
#       Copyright (C) 2003-2006 Gary Bishop.
#       Copyright (C) 2006-2020 Michael Graz. <mgraz@plan10.com>
#       Copyright (C) 2006-2020 Jorgen Stenarson. <jorgen.stenarson@bostream.nu>
#       Copyright (C) 2020 Bassem Girgis. <brgirgis@gmail.com>
#
#  Distributed under the terms of the BSD License.  The full license is in
#  the file COPYING, distributed as part of this software.
# *****************************************************************************

"""What the keys of a command of the vi mode share."""

# The methods are moved unchanged from pyreadline3.modes.vi_command, which is a
# legacy file, and keep its exemptions here: pyproject.toml may not grow.
# ruff: noqa: D102

from __future__ import annotations

import typing

from .vi_motions import ViMotions
from .vi_states import VI_BEGIN, VI_END, VI_REPLACE_ONE, VI_SEARCH, VI_TEXT

if typing.TYPE_CHECKING:
    from .._types import Callable
    from .vi_mode import ViMode

__all__ = ["ViCommandBase"]


class ViCommandBase(ViMotions):
    """The state, the counts and the actions of a command."""

    def __init__(self, readline: ViMode) -> None:
        self.readline = readline
        self.lst_char: list[str] = []
        self.state = VI_BEGIN
        self.action = self.movement
        self.motion: Callable[..., int] | None = None
        self.motion_argument: str | None = None
        self.text: str | None = None
        # Every command which reads it moves first.
        self.pos_motion: int = None  # type: ignore[assignment]
        self.is_edit = False
        self.is_overwrite = False
        self.is_error = False
        self.is_star = False
        self.delete_right = 0
        self.readline._vi_multiplier1 = ""
        self.readline._vi_multiplier2 = ""
        self.set_override_multiplier(0)
        self.skip_multipler = False
        self.tabstop = 4

    def char_isprint(self, char: str) -> bool:
        # Everything but the control characters, chr(127) to chr(159) among them.
        return char >= " " and not "\x7f" <= char <= "\x9f"

    def error(self) -> None:
        self.readline._bell()
        self.is_error = True
        self.cancel()

    def cancel(self) -> None:
        # "." does not repeat it then.
        self.is_edit = False
        self.state = VI_END

    def state_is_pending(self) -> bool:
        return self.state not in (VI_BEGIN, VI_TEXT, VI_SEARCH, VI_END)

    is_pending = property(state_is_pending)

    def state_is_end(self) -> bool:
        return self.state == VI_END

    is_end = property(state_is_end)

    def state_is_search(self) -> bool:
        return self.state == VI_SEARCH

    is_search = property(state_is_search)

    def state_is_replace_one(self) -> bool:
        return self.state == VI_REPLACE_ONE

    is_replace_one = property(state_is_replace_one)

    def has_multiplier(self) -> int | str:
        return (
            self.override_multiplier
            or self.readline._vi_multiplier1
            or self.readline._vi_multiplier2
        )

    def get_multiplier(self) -> int:
        if self.override_multiplier:
            return int(self.override_multiplier)
        if self.readline._vi_multiplier1 == "":
            m1 = 1
        else:
            m1 = int(self.readline._vi_multiplier1)
        if self.readline._vi_multiplier2 == "":
            m2 = 1
        else:
            m2 = int(self.readline._vi_multiplier2)
        return m1 * m2

    def set_override_multiplier(self, count: int) -> None:
        self.override_multiplier = count

    def apply(self) -> None:
        if self.motion:
            self.pos_motion = self.motion(
                self.readline.l_buffer.line_buffer,
                self.readline.l_buffer.point,
                self.get_multiplier(),
                char=self.motion_argument,
            )
            if self.pos_motion < 0:
                self.error()
                return
        self.action()
        if self.state != VI_TEXT:
            self.end()

    def movement(self) -> None:
        end = len(self.readline.l_buffer.line_buffer)
        self.readline.l_buffer.point = min(self.pos_motion, end)

    def motion_range(self) -> tuple[int, int]:
        point = self.readline.l_buffer.point
        if self.pos_motion > point:
            return point, self.pos_motion + self.delete_right
        return max(0, self.pos_motion), point + self.delete_right

    def yank(self) -> None:
        start, end = self.motion_range()
        text = self.readline.l_buffer.line_buffer[start:end]
        if text:
            self.readline._vi_yank_buffer = text

    def delete(self) -> None:
        self.readline.vi_save_line()
        self.yank()
        start, end = self.motion_range()
        del self.readline.l_buffer.line_buffer[start:end]
        self.readline.l_buffer.point = start

    def delete_end_of_line(self) -> None:
        self.pos_motion = len(self.readline.l_buffer.line_buffer)
        self.delete()

    def delete_char(self) -> None:
        self.pos_motion = self.readline.l_buffer.point + self.get_multiplier()
        self.delete()
        end = max(0, len(self.readline.l_buffer) - 1)
        if self.readline.l_buffer.point > end:
            self.readline.l_buffer.point = end

    def delete_prev_char(self) -> None:
        self.pos_motion = self.readline.l_buffer.point - self.get_multiplier()
        self.delete()

    def change(self) -> None:
        self.readline.vi_set_insert_mode(True)
        self.delete()
        self.skip_multipler = True
        self.state = VI_TEXT

    def end(self) -> None:
        self.state = VI_END
        self.keep_on_a_character()

    def keep_on_a_character(self) -> None:
        last = max(0, len(self.readline.l_buffer.line_buffer) - 1)
        self.readline.l_buffer.point = min(self.readline.l_buffer.point, last)
