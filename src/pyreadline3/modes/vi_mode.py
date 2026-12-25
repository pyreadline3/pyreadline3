# *****************************************************************************
#       Copyright (C) 2003-2006 Gary Bishop.
#       Copyright (C) 2006-2020 Michael Graz. <mgraz@plan10.com>
#       Copyright (C) 2006-2020 Jorgen Stenarson. <jorgen.stenarson@bostream.nu>
#       Copyright (C) 2020 Bassem Girgis. <brgirgis@gmail.com>
#
#  Distributed under the terms of the BSD License.  The full license is in
#  the file COPYING, distributed as part of this software.
# *****************************************************************************

"""The editing mode ``vi``."""

from __future__ import annotations

import typing

from .. import lineeditor
from ..keysyms import KeyPress
from ..logger import log
from .base_mode import BaseMode as BaseMode
from .vi import vi_pos_erase_word
from .vi_command import ViCommand
from .vi_undo import ViUndo

if typing.TYPE_CHECKING:
    from .._types import BaseReadline, Command, Sequence

__all__ = ["ViMode"]


class ViMode(ViUndo):
    mode = "vi"

    def __init__(self, rlobj: BaseReadline) -> None:
        super().__init__(rlobj)
        self.__vi_insert_mode: bool | None = None

    def __repr__(self) -> str:
        return "<ViMode>"

    def process_keyevent(self, keyinfo: KeyPress) -> bool | None:
        keytuple = keyinfo.tuple()
        # Process exit keys. Only exit on empty line
        if keytuple in self.exit_dispatch:
            if lineeditor.EndOfLine(self.l_buffer) == 0:
                raise EOFError
        # The console gives Ctrl+A as A: a key with Ctrl or Alt is no character.
        is_chord = (keyinfo.control or keyinfo.meta) and keyinfo.char > " "
        dispatch_func: Command = self.key_dispatch.get(
            keytuple, self.vi_unbound_chord if is_chord else self.vi_key
        )
        if self._vi_command and self._vi_command.is_pending:
            # Another key, such as an arrow, ends a command which waits for one.
            if dispatch_func not in (self.vi_key, self.vi_escape, self.vi_backspace):
                self._vi_command.cancel()
        log("readline from keyboard:%s->%s" % (keytuple, dispatch_func))
        r = dispatch_func(keyinfo)
        command = self._vi_command
        if command and not self.vi_is_insert_mode and not command.is_search:
            command.keep_on_a_character()
        self.l_buffer.push_undo()
        self.previous_func = dispatch_func
        if r:
            self._update_line()
            return True
        return False

    def init_editing_mode(self, e: object) -> None:  # (M-C-j)
        """Initialize vi editingmode"""
        self.show_all_if_ambiguous = "on"
        self.key_dispatch = {}
        self.__vi_insert_mode = None
        self._vi_command: ViCommand | None = None
        self._vi_command_edit: ViCommand | None = None
        self._vi_key_find_char: str | None = None
        self._vi_key_find_command = "f"
        self._vi_yank_buffer: str | list[str] | None = None
        self._vi_multiplier1 = ""
        self._vi_multiplier2 = ""
        self._vi_undo_stack: list[tuple[int, list[str]]] = []
        self._vi_undo_cursor = -1
        self._vi_current: list[str] | None = None
        self._vi_search_text = ""
        self._vi_search_position = 0
        self.vi_save_line()
        self.vi_set_insert_mode(True)
        # make ' ' to ~ self insert
        for c in range(ord(" "), 127):
            self._bind_key("%s" % chr(c), self.vi_key)
        self._bind_key("BackSpace", self.vi_backspace)
        self._bind_key("Control-h", self.vi_backspace)
        self._bind_key("Control-w", self.vi_erase_word)
        self._bind_key("Control-u", self.vi_erase_line)
        self._bind_key("Escape", self.vi_escape)
        self._bind_key("Return", self.vi_accept_line)
        self._bind_key("Left", self.backward_char)
        self._bind_key("Right", self.forward_char)
        self._bind_key("Home", self.beginning_of_line)
        self._bind_key("End", self.end_of_line)
        self._bind_key("Delete", self.delete_char)
        self._bind_key("Control-d", self.vi_eof)
        self._bind_key("Control-z", self.vi_eof)
        self._bind_key("Control-r", self.vi_redo)
        self._bind_key("Up", self.vi_arrow_up)
        self._bind_key("Control-p", self.vi_up)
        self._bind_key("Down", self.vi_arrow_down)
        self._bind_key("Control-n", self.vi_down)
        self._bind_key("Tab", self.vi_complete)

    def vi_key(self, e: KeyPress) -> None:
        if not self._vi_command:
            self._vi_command = ViCommand(self)
        elif self._vi_command.is_end:
            if self._vi_command.is_edit:
                self._vi_command_edit = self._vi_command
            self._vi_command = ViCommand(self)
        self._vi_command.add_char(e.char)

    def vi_get_is_insert_mode(self) -> bool | None:
        return self.__vi_insert_mode

    vi_is_insert_mode = property(vi_get_is_insert_mode)

    def vi_escape(self, e: KeyPress) -> None:
        if self.vi_is_insert_mode:
            if self._vi_command:
                self._vi_command.add_char(e.char)
            else:
                self._vi_command = ViCommand(self)
            self.vi_set_insert_mode(False)
            self.l_buffer.point = lineeditor.PrevChar
        elif self._vi_command and self._vi_command.is_pending:
            self._vi_command.cancel()
        else:
            self.vi_error()

    def vi_backspace(self, e: KeyPress) -> None:
        if self._vi_command:
            self.vi_key(KeyPress("\x08"))  # Ctrl+H comes here too
        else:
            self._vi_do_backspace(self._vi_command)

    def vi_unbound_chord(self, e: object) -> None:
        self.vi_error()

    def vi_erase_word(self, e: KeyPress) -> None:
        self._vi_erase_from(
            vi_pos_erase_word(self.l_buffer.line_buffer, self.l_buffer.point), e
        )

    def vi_erase_line(self, e: KeyPress) -> None:
        self._vi_erase_from(0, e)

    def _vi_erase_from(self, start: int, e: KeyPress) -> None:
        end = self.l_buffer.point
        is_search = bool(self._vi_command and self._vi_command.is_search)
        text = self.l_buffer.line_buffer[start:end]
        if not text:
            self.vi_error()
        elif self.vi_is_insert_mode or is_search:
            for _ in range(max(start, int(is_search)), end):  # keep the / of a search
                self.vi_backspace(e)
        else:
            self.vi_save_line()
            del self.l_buffer.line_buffer[start:end]
            self.l_buffer.point = start
        if text and not is_search:
            self._vi_yank_buffer = text

    def _vi_do_backspace(self, vi_cmd: ViCommand | None) -> None:
        if self.vi_is_insert_mode or (self._vi_command and self._vi_command.is_search):
            if self.l_buffer.point > 0:
                self.l_buffer.point -= 1
                if self.l_buffer.overwrite:
                    try:
                        prev = self._vi_undo_stack[self._vi_undo_cursor][1][
                            self.l_buffer.point
                        ]
                        self.l_buffer.line_buffer[self.l_buffer.point] = prev
                    except IndexError:
                        del self.l_buffer.line_buffer[self.l_buffer.point]
                else:
                    self.vi_save_line()
                    del self.l_buffer.line_buffer[self.l_buffer.point]

    def vi_accept_line(self, e: object) -> bool:
        if self._vi_command and self._vi_command.is_search:
            self._vi_command.do_search()
            return False
        self._vi_command = None
        self.vi_set_insert_mode(True)
        self._vi_undo_stack = []
        self._vi_undo_cursor = -1
        self._vi_current = None
        if self.l_buffer.line_buffer:
            self.add_history(self.l_buffer.copy())
        return self.accept_line(e)

    def vi_eof(self, e: object) -> bool:
        if self.l_buffer.line_buffer:
            return self.vi_accept_line(e)
        raise EOFError

    def vi_set_insert_mode(self, value: bool) -> None:
        self.l_buffer.overwrite = False
        if self.__vi_insert_mode == value:
            return
        self.__vi_insert_mode = value
        if value:
            self.vi_save_line()
            self.cursor_size = 25
        else:
            self.cursor_size = 100

    def vi_search(self, rng: Sequence[int]) -> bool:
        for i in rng:
            line_history = self._history.history[i]
            pos = line_history.get_line_text().find(self._vi_search_text)
            if pos >= 0:
                self._vi_search_position = i
                self._history.history_cursor = i
                self.l_buffer.line_buffer = list(line_history.line_buffer)
                self.l_buffer.point = pos
                self.vi_undo_restart()
                return True
        self._bell()
        return False

    def vi_search_first(self) -> None:
        text = "".join(self.l_buffer.line_buffer[1:])
        if text:
            self._vi_search_text = text
            self._vi_search_position = len(self._history.history) - 1
        elif self._vi_search_text:
            self._vi_search_position -= 1
        else:
            self.vi_error()
            self.vi_undo()
            return
        if not self.vi_search(list(range(self._vi_search_position, -1, -1))):
            # Here: search text not found
            self.vi_undo()

    def vi_search_again_backward(self) -> None:
        self.vi_search(list(range(self._vi_search_position - 1, -1, -1)))

    def vi_search_again_forward(self) -> None:
        self.vi_search(
            list(range(self._vi_search_position + 1, len(self._history.history)))
        )

    def vi_up(self, e: object) -> None:
        if self._history.history_cursor == len(self._history.history):
            self._vi_current = self.l_buffer.line_buffer[:]
        self._history.previous_history(self.l_buffer)
        if self.vi_is_insert_mode:
            self.end_of_line(e)
        else:
            self.beginning_of_line(e)
        self.vi_undo_restart()

    def vi_down(self, e: object) -> None:
        if self._history.history_cursor >= len(self._history.history):
            self.vi_error()
            return
        if self._history.history_cursor < len(self._history.history) - 1:
            self._history.next_history(self.l_buffer)
            if self.vi_is_insert_mode:
                self.end_of_line(e)
            else:
                self.beginning_of_line(e)
            self.vi_undo_restart()
        elif self._vi_current is not None:
            self._history.history_cursor = len(self._history.history)
            self.l_buffer.line_buffer = self._vi_current
            self.end_of_line(e)
            if not self.vi_is_insert_mode and self.l_buffer.point > 0:
                self.l_buffer.point -= 1
            self._vi_current = None
        else:
            self.vi_error()

    def vi_arrow_up(self, e: object) -> None:
        self.vi_set_insert_mode(True)
        self.vi_up(e)
        self.vi_save_line()

    def vi_arrow_down(self, e: object) -> None:
        self.vi_set_insert_mode(True)
        self.vi_down(e)
        self.vi_save_line()

    def vi_complete(self, e: KeyPress) -> None:
        text = self.l_buffer.get_line_text()
        if text and not text.isspace():
            return self.complete(e)
        else:
            return self.vi_key(e)
