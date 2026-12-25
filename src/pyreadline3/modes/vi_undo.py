# *****************************************************************************
#       Copyright (C) 2003-2006 Gary Bishop.
#       Copyright (C) 2006-2020 Michael Graz. <mgraz@plan10.com>
#       Copyright (C) 2006-2020 Jorgen Stenarson. <jorgen.stenarson@bostream.nu>
#       Copyright (C) 2020 Bassem Girgis. <brgirgis@gmail.com>
#
#  Distributed under the terms of the BSD License.  The full license is in
#  the file COPYING, distributed as part of this software.
# *****************************************************************************

"""Undo and redo of the vi mode."""

# The methods are moved unchanged from pyreadline3.modes.vi_mode, which is a
# legacy file, and keep its exemptions here: pyproject.toml may not grow.
# ruff: noqa: D102

from __future__ import annotations

from .base_mode import BaseMode

__all__ = ["ViUndo"]


class ViUndo(BaseMode):
    """The states of the line of the vi mode, and the way back to them."""

    _vi_undo_stack: list[tuple[int, list[str]]]
    _vi_undo_cursor: int

    def vi_error(self) -> None:
        self._bell()

    def vi_undo_restart(self) -> None:
        self._vi_undo_stack = [(self.l_buffer.point, self.l_buffer.line_buffer[:])]
        self._vi_undo_cursor = 0

    def vi_save_line(self) -> None:
        if self._vi_undo_stack and self._vi_undo_cursor >= 0:
            del self._vi_undo_stack[self._vi_undo_cursor + 1 :]
        tpl_undo = (self.l_buffer.point, self.l_buffer.line_buffer[:])
        if (
            not self._vi_undo_stack
            or self._vi_undo_stack[self._vi_undo_cursor][1] != tpl_undo[1]
        ):
            self._vi_undo_stack.append(tpl_undo)
            self._vi_undo_cursor += 1

    def vi_undo_prepare(self) -> None:
        if self._vi_undo_cursor == len(self._vi_undo_stack) - 1:
            self.vi_save_line()

    def vi_undo(self, do_pop: bool = True) -> None:
        self.vi_undo_prepare()
        if not self._vi_undo_stack or self._vi_undo_cursor <= 0:
            self.vi_error()
            return
        self._vi_undo_cursor -= 1
        self.vi_undo_assign()

    def vi_undo_all(self) -> None:
        self.vi_undo_prepare()
        if self._vi_undo_cursor > 0:
            self._vi_undo_cursor = 0
            self.vi_undo_assign()
        else:
            self.vi_error()

    def vi_undo_assign(self) -> None:
        tpl_undo = self._vi_undo_stack[self._vi_undo_cursor]
        self.l_buffer.line_buffer = tpl_undo[1][:]
        self.l_buffer.point = tpl_undo[0]

    def vi_redo(self, e: object) -> None:
        if self._vi_undo_cursor >= len(self._vi_undo_stack) - 1:
            self.vi_error()
            return
        self._vi_undo_cursor += 1
        self.vi_undo_assign()
