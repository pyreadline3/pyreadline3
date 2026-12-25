# *****************************************************************************
#       Copyright (C) 2003-2006 Gary Bishop.
#       Copyright (C) 2006-2020 Michael Graz. <mgraz@plan10.com>
#       Copyright (C) 2006-2020 Jorgen Stenarson. <jorgen.stenarson@bostream.nu>
#       Copyright (C) 2020 Bassem Girgis. <brgirgis@gmail.com>
#
#  Distributed under the terms of the BSD License.  The full license is in
#  the file COPYING, distributed as part of this software.
# *****************************************************************************

"""The keys of the vi mode which move the cursor."""

# The methods are moved unchanged from pyreadline3.modes.vi_command, which is a
# legacy file, and keep its exemptions here: pyproject.toml may not grow.
# ruff: noqa: D102, D400

from __future__ import annotations

from .vi_command_base import ViCommandBase
from .vi_event import ViEvent
from .vi_states import (
    VI_ACTION,
    VI_BEGIN,
    VI_END,
    VI_MOTION,
    VI_MOTION_ARGUMENT,
    VI_MULTI1,
    VI_MULTI2,
)

__all__ = ["ViMotionKeys"]


class ViMotionKeys(ViCommandBase):
    """The motions, alone or after d, c or y."""

    def key_dollar(self, char: str) -> None:
        self.motion = self.motion_end_in_line
        self.delete_right = 1
        self.state = VI_MOTION
        self.apply()

    def key_hat(self, char: str) -> None:
        self.motion = self.motion_beginning_of_line
        self.state = VI_MOTION
        self.apply()

    def key_0(self, char: str) -> None:
        if self.state in [VI_BEGIN, VI_ACTION]:
            self.key_hat(char)
        else:
            self.key_digit(char)

    def key_digit(self, char: str) -> None:
        if self.state in [VI_BEGIN, VI_MULTI1]:
            self.readline._vi_multiplier1 += char
            self.readline._vi_multiplier2 = ""
            self.state = VI_MULTI1
        elif self.state in [VI_ACTION, VI_MULTI2]:
            self.readline._vi_multiplier2 += char
            self.state = VI_MULTI2

    def key_w(self, char: str) -> None:
        if self.action == self.change:
            self.key_e(char)
            return
        self.motion = self.motion_word_short
        self.state = VI_MOTION
        self.apply()

    def key_W(self, char: str) -> None:
        if self.action == self.change:
            self.key_E(char)
            return
        self.motion = self.motion_word_long
        self.state = VI_MOTION
        self.apply()

    def key_e(self, char: str) -> None:
        self.motion = self.motion_end_short
        self.state = VI_MOTION
        self.delete_right = 1
        self.apply()

    def key_E(self, char: str) -> None:
        self.motion = self.motion_end_long
        self.state = VI_MOTION
        self.delete_right = 1
        self.apply()

    def key_b(self, char: str) -> None:
        self.motion = self.motion_back_short
        self.state = VI_MOTION
        self.apply()

    def key_B(self, char: str) -> None:
        self.motion = self.motion_back_long
        self.state = VI_MOTION
        self.apply()

    def key_f(self, char: str) -> None:
        self.readline._vi_key_find_direction = True
        self.motion = self.motion_find_char_forward
        self.delete_right = 1
        self.state = VI_MOTION_ARGUMENT

    def key_F(self, char: str) -> None:
        self.readline._vi_key_find_direction = False
        self.motion = self.motion_find_char_backward
        self.delete_left = 1
        self.state = VI_MOTION_ARGUMENT

    def key_t(self, char: str) -> None:
        self.motion = self.motion_to_char_forward
        self.delete_right = 1
        self.state = VI_MOTION_ARGUMENT

    def key_T(self, char: str) -> None:
        self.motion = self.motion_to_char_backward
        self.state = VI_MOTION_ARGUMENT

    def key_j(self, char: str) -> None:
        self.readline.vi_down(ViEvent(char))
        self.state = VI_END

    def key_k(self, char: str) -> None:
        self.readline.vi_up(ViEvent(char))
        self.state = VI_END

    def key_semicolon(self, char: str) -> None:
        if self.readline._vi_key_find_char is None:
            self.error()
            return
        if self.readline._vi_key_find_direction:
            self.motion = self.motion_find_char_forward
        else:
            self.motion = self.motion_find_char_backward
        self.set_motion_argument(self.readline._vi_key_find_char)

    def key_comma(self, char: str) -> None:
        if self.readline._vi_key_find_char is None:
            self.error()
            return
        if self.readline._vi_key_find_direction:
            self.motion = self.motion_find_char_backward
        else:
            self.motion = self.motion_find_char_forward
        self.set_motion_argument(self.readline._vi_key_find_char)

    def key_percent(self, char: str) -> None:
        """Find matching <([{}])>"""
        self.motion = self.motion_matching
        self.delete_right = 1
        self.state = VI_MOTION
        self.apply()

    def key_bar(self, char: str) -> None:
        self.motion = self.motion_column
        self.state = VI_MOTION
        self.apply()

    def key_h(self, char: str) -> None:
        self.motion = self.motion_left
        self.state = VI_MOTION
        self.apply()

    def key_l(self, char: str) -> None:
        self.motion = self.motion_right
        self.state = VI_MOTION
        self.apply()

    def set_motion_argument(self, char: str) -> None:
        self.motion_argument = char
        self.apply()
