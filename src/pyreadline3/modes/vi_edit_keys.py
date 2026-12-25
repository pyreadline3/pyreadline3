# *****************************************************************************
#       Copyright (C) 2003-2006 Gary Bishop.
#       Copyright (C) 2006-2020 Michael Graz. <mgraz@plan10.com>
#       Copyright (C) 2006-2020 Jorgen Stenarson. <jorgen.stenarson@bostream.nu>
#       Copyright (C) 2020 Bassem Girgis. <brgirgis@gmail.com>
#
#  Distributed under the terms of the BSD License.  The full license is in
#  the file COPYING, distributed as part of this software.
# *****************************************************************************

"""The keys of the vi mode which change, yank or put text."""

# The methods are moved unchanged from pyreadline3.modes.vi_command, which is a
# legacy file, and keep its exemptions here: pyproject.toml may not grow.
# ruff: noqa: B007, D102

from __future__ import annotations

import typing

from .vi_external_editor import ViExternalEditor
from .vi_motion_keys import ViMotionKeys
from .vi_states import VI_ACTION, VI_END, VI_REPLACE_ONE, VI_TEXT

if typing.TYPE_CHECKING:
    from .._types import Callable

__all__ = ["ViEditKeys"]


class ViEditKeys(ViMotionKeys):
    """The keys which start, or are, an edit of the line."""

    def replace_one(self, char: str) -> None:
        cursor = self.readline.l_buffer.point
        end = cursor + self.get_multiplier()
        end = min(end, len(self.readline.l_buffer.line_buffer))
        if not self.char_isprint(char) or cursor == end:
            self.error()
            return
        self.is_edit = True
        self.readline.vi_save_line()
        self.readline.l_buffer.line_buffer[cursor:end] = char * (end - cursor)
        self.readline.l_buffer.point = end - 1
        self.end()

    def key_tilde(self, char: str) -> None:
        self.is_edit = True
        self.readline.vi_save_line()
        for i in range(self.get_multiplier()):
            try:
                c = self.readline.l_buffer.line_buffer[self.readline.l_buffer.point]
                if c.isupper():
                    self.readline.l_buffer.line_buffer[self.readline.l_buffer.point] = (
                        c.lower()
                    )
                elif c.islower():
                    self.readline.l_buffer.line_buffer[self.readline.l_buffer.point] = (
                        c.upper()
                    )
                self.readline.l_buffer.point += 1
            except IndexError:
                break
        self.end()

    def key_i(self, char: str) -> None:
        self.is_edit = True
        self.state = VI_TEXT
        self.readline.vi_set_insert_mode(True)

    def key_I(self, char: str) -> None:
        self.is_edit = True
        self.state = VI_TEXT
        self.readline.vi_set_insert_mode(True)
        self.readline.l_buffer.point = 0

    def key_a(self, char: str) -> None:
        self.is_edit = True
        self.state = VI_TEXT
        self.readline.vi_set_insert_mode(True)
        if len(self.readline.l_buffer.line_buffer):
            self.readline.l_buffer.point += 1

    def key_A(self, char: str) -> None:
        self.is_edit = True
        self.state = VI_TEXT
        self.readline.vi_set_insert_mode(True)
        self.readline.l_buffer.point = len(self.readline.l_buffer.line_buffer)

    def start_action(self, action: Callable[[], None]) -> None:
        if self.action not in (self.movement, action):
            self.error()
            return
        if self.action != action:
            self.is_edit = action != self.yank
            self.state = VI_ACTION
            self.action = action
            return
        # The same key twice, as in dd: the whole line
        cursor = self.readline.l_buffer.point
        self.readline.l_buffer.point = 0
        self.pos_motion = len(self.readline.l_buffer.line_buffer)
        self.action()
        if self.state != VI_TEXT:
            self.readline.l_buffer.point = cursor if action == self.yank else 0
            self.end()

    def key_d(self, char: str) -> None:
        self.start_action(self.delete)

    def key_D(self, char: str) -> None:
        self.is_edit = True
        self.state = VI_ACTION
        self.action = self.delete_end_of_line
        self.apply()

    def key_x(self, char: str) -> None:
        self.is_edit = True
        self.state = VI_ACTION
        self.action = self.delete_char
        self.apply()

    def key_X(self, char: str) -> None:
        self.is_edit = True
        self.state = VI_ACTION
        self.action = self.delete_prev_char
        self.apply()

    def key_s(self, char: str) -> None:
        self.is_edit = True
        self.pos_motion = self.readline.l_buffer.point + self.get_multiplier()
        self.change()

    def key_S(self, char: str) -> None:
        self.key_c(char)
        self.key_c(char)

    def key_c(self, char: str) -> None:
        self.start_action(self.change)

    def key_C(self, char: str) -> None:
        self.is_edit = True
        self.pos_motion = len(self.readline.l_buffer.line_buffer)
        self.change()

    def key_r(self, char: str) -> None:
        self.state = VI_REPLACE_ONE

    def key_R(self, char: str) -> None:
        self.is_edit = True
        self.is_overwrite = True
        self.readline.vi_set_insert_mode(True)
        self.readline.l_buffer.overwrite = True
        self.state = VI_TEXT

    def key_y(self, char: str) -> None:
        self.start_action(self.yank)

    def key_Y(self, char: str) -> None:
        self.readline._vi_yank_buffer = self.readline.l_buffer.get_line_text()
        self.end()

    def key_p(self, char: str) -> None:
        if not self.readline._vi_yank_buffer:
            self.error()
            return
        self.is_edit = True
        self.readline.vi_save_line()
        if self.readline.l_buffer.line_buffer:
            self.readline.l_buffer.point += 1
        self.readline.l_buffer.insert_text(
            self.readline._vi_yank_buffer * self.get_multiplier()
        )
        self.readline.l_buffer.point -= 1
        self.state = VI_END

    def key_P(self, char: str) -> None:
        if not self.readline._vi_yank_buffer:
            self.error()
            return
        self.is_edit = True
        self.readline.vi_save_line()
        self.readline.l_buffer.insert_text(
            self.readline._vi_yank_buffer * self.get_multiplier()
        )
        self.readline.l_buffer.point -= 1
        self.state = VI_END

    def key_u(self, char: str) -> None:
        self.readline.vi_undo()
        self.state = VI_END

    def key_U(self, char: str) -> None:
        self.readline.vi_undo_all()
        self.state = VI_END

    def key_v(self, char: str) -> None:
        self.readline.vi_save_line()
        editor = ViExternalEditor(self.readline.l_buffer.line_buffer)
        self.readline.l_buffer.line_buffer = list(editor.result)
        self.readline.l_buffer.point = 0
        self.is_edit = True
        self.state = VI_END
