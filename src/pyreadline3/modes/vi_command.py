# *****************************************************************************
#       Copyright (C) 2003-2006 Gary Bishop.
#       Copyright (C) 2006-2020 Michael Graz. <mgraz@plan10.com>
#       Copyright (C) 2006-2020 Jorgen Stenarson. <jorgen.stenarson@bostream.nu>
#       Copyright (C) 2020 Bassem Girgis. <brgirgis@gmail.com>
#
#  Distributed under the terms of the BSD License.  The full license is in
#  the file COPYING, distributed as part of this software.
# *****************************************************************************

"""A command of the vi mode, read key by key."""

from __future__ import annotations

import typing

# Not used here, but other projects may import them from this module.
from .vi import vi_pos_back_long as vi_pos_back_long
from .vi import vi_pos_back_short as vi_pos_back_short
from .vi import vi_pos_end_long as vi_pos_end_long
from .vi import vi_pos_end_short as vi_pos_end_short
from .vi import vi_pos_find_char_backward as vi_pos_find_char_backward
from .vi import vi_pos_find_char_forward as vi_pos_find_char_forward
from .vi import vi_pos_matching as vi_pos_matching
from .vi import vi_pos_to_char_backward as vi_pos_to_char_backward
from .vi import vi_pos_to_char_forward as vi_pos_to_char_forward
from .vi import vi_pos_word_long as vi_pos_word_long
from .vi import vi_pos_word_short as vi_pos_word_short
from .vi_edit_keys import ViEditKeys
from .vi_event import ViEvent as ViEvent
from .vi_external_editor import ViExternalEditor as ViExternalEditor
from .vi_states import (
    VI_AFTER_ACTION,
    VI_BEGIN,
    VI_END,
    VI_MOTION_ARGUMENT,
    VI_REPLACE_ONE,
    VI_SEARCH,
    VI_TEXT,
)

if typing.TYPE_CHECKING:
    from .._types import Callable
    from .vi_mode import ViMode

__all__ = ["ViCommand"]


class ViCommand(ViEditKeys):
    def __init__(self, readline: ViMode) -> None:
        super().__init__(readline)
        self.dct_fcn = {
            ord("$"): self.key_dollar,
            ord("^"): self.key_hat,
            ord(";"): self.key_semicolon,
            ord(","): self.key_comma,
            ord("%"): self.key_percent,
            ord("."): self.key_dot,
            ord("/"): self.key_slash,
            ord("*"): self.key_star,
            ord("|"): self.key_bar,
            ord("~"): self.key_tilde,
            8: self.key_backspace,
        }

    def add_char(self, char: str) -> None:
        self.lst_char.append(char)
        if self.state == VI_BEGIN and self.readline.vi_is_insert_mode:
            self.readline.vi_save_line()
            self.state = VI_TEXT
        if self.state == VI_SEARCH:
            if char == "\x08":  # backspace
                self.key_backspace(char)
            else:
                self.set_text(char)
            return
        if self.state == VI_TEXT:
            if char == "\x1b":  # escape
                self.escape(char)
            elif char == "\x09":  # tab
                ts = self.tabstop
                ws = " " * (ts - (self.readline.l_buffer.point % ts))
                self.set_text(ws)
            elif char == "\x08":  # backspace
                self.key_backspace(char)
            else:
                self.set_text(char)
            return
        if self.state == VI_MOTION_ARGUMENT:
            self.readline._vi_key_find_char = char
            self.set_motion_argument(char)
            return
        if self.state == VI_REPLACE_ONE:
            self.replace_one(char)
            return
        if self.action != self.movement and not (
            char in VI_AFTER_ACTION or "0" <= char <= "9"
        ):
            self.error()
            return
        try:
            fcn_instance: Callable[[str], None] | None = self.dct_fcn[ord(char)]
        except BaseException:
            fcn_instance = getattr(self, "key_%s" % char, None)
        if fcn_instance:
            fcn_instance(char)
            return
        if "0" <= char <= "9":
            self.key_digit(char)
            return
        # Here: could not process key
        self.error()

    def set_text(self, text: str) -> None:
        if self.text is None:
            self.text = text
        else:
            self.text += text
        self.set_buffer(text)

    def set_buffer(self, text: str) -> None:
        buffer = self.readline.l_buffer
        for char in filter(self.char_isprint, text):
            if self.is_overwrite and buffer.point < len(buffer.line_buffer):
                buffer.line_buffer[buffer.point] = char
            else:
                buffer.line_buffer.insert(buffer.point, char)
            buffer.point += 1

    def char_isprint(self, char: str) -> bool:
        # Everything but the control characters, chr(127) to chr(159) among them.
        return char >= " " and not "\x7f" <= char <= "\x9f"

    def key_dot(self, char: str) -> None:
        vi_cmd_edit = self.readline._vi_command_edit
        if not vi_cmd_edit:
            return
        if vi_cmd_edit.is_star:
            self.key_star(char)
            return
        if self.has_multiplier():
            count = self.get_multiplier()
        else:
            count = 0
        # Create the ViCommand object after getting multiplier from self
        # Side effect of the ViCommand creation is resetting of global
        # multipliers
        vi_cmd = ViCommand(self.readline)
        if count >= 1:
            vi_cmd.set_override_multiplier(count)
            vi_cmd_edit.set_override_multiplier(count)
        elif vi_cmd_edit.override_multiplier:
            vi_cmd.set_override_multiplier(vi_cmd_edit.override_multiplier)
        for char in vi_cmd_edit.lst_char:
            vi_cmd.add_char(char)
        if vi_cmd_edit.is_overwrite and self.readline.l_buffer.point > 0:
            self.readline.l_buffer.point -= 1
        self.readline.vi_set_insert_mode(False)
        self.end()

    def key_slash(self, char: str) -> None:
        self.readline.vi_save_line()
        self.readline.l_buffer.line_buffer = ["/"]
        self.readline.l_buffer.point = 1
        self.state = VI_SEARCH

    def key_star(self, char: str) -> None:
        self.is_star = True
        self.is_edit = True
        self.readline.vi_save_line()
        completions = self.readline._get_completions()
        if completions:
            text = " ".join(completions) + " "
            self.readline.l_buffer.line_buffer[
                self.readline.begidx : self.readline.endidx + 1
            ] = list(text)
            prefix_len = self.readline.endidx - self.readline.begidx
            self.readline.l_buffer.point += len(text) - prefix_len
            self.readline.vi_set_insert_mode(True)
            self.state = VI_TEXT
        else:
            self.error()

    def key_backspace(self, char: str) -> None:
        if self.state in [VI_TEXT, VI_SEARCH]:
            if self.text and len(self.text):
                self.text = self.text[:-1]
                try:
                    # Remove backspaces for potential dot command
                    self.lst_char.pop()
                    self.lst_char.pop()
                except IndexError:
                    pass
        else:
            self.key_h(char)
        self.readline._vi_do_backspace(self)
        if self.state == VI_SEARCH and not (self.readline.l_buffer.line_buffer):
            self.state = VI_BEGIN

    def do_search(self) -> None:
        self.readline.vi_search_first()
        self.state = VI_END

    def key_n(self, char: str) -> None:
        self.readline.vi_search_again_backward()
        self.state = VI_END

    def key_N(self, char: str) -> None:
        self.readline.vi_search_again_forward()
        self.state = VI_END

    def escape(self, char: str) -> None:
        if self.state == VI_TEXT:
            if not self.skip_multipler:
                times = self.get_multiplier()
                if times > 1 and self.text:
                    extra = self.text * (times - 1)
                    self.set_buffer(extra)
        self.state = VI_END
