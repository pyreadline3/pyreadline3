# *****************************************************************************
#       Copyright (C) 2006-2020 Jorgen Stenarson. <jorgen.stenarson@bostream.nu>
#       Copyright (C) 2020 Bassem Girgis. <brgirgis@gmail.com>
#
#  Distributed under the terms of the BSD License.  The full license is in
#  the file COPYING, distributed as part of this software.
# *****************************************************************************

"""The line which the user edits."""

from __future__ import annotations

import typing

from .. import clipboard
from ..errors import NotAWordError
from . import lineobj
from .current_word_line_slice import CurrentWord
from .end_of_line_positioner import EndOfLine
from .next_char_positioner import NextChar
from .next_word_end_positioner import NextWordEnd
from .next_word_start_positioner import NextWordStart
from .point_positioner import Point
from .prev_char_positioner import PrevChar
from .prev_space_positioner import PrevSpace
from .prev_word_end_positioner import PrevWordEnd
from .prev_word_start_positioner import PrevWordStart
from .start_of_line_positioner import StartOfLine
from .text_line import TextLine

if typing.TYPE_CHECKING:
    from .line_positioner import LinePositioner
    from .line_slice import LineSlice

    _Key = int | slice | LineSlice | LinePositioner
    _Text: typing.TypeAlias = "str | list[str] | TextLine"

__all__ = ["ReadLineTextBuffer"]


class ReadLineTextBuffer(TextLine):
    def __init__(
        self, txtstr: _Text, point: int | None = None, mark: int | None = None
    ) -> None:
        super().__init__(txtstr, point, mark)
        self.enable_win32_clipboard = True
        self.selection_mark = -1
        self.enable_selection = True
        self.kill_ring: list[TextLine] = []

    def __repr__(self) -> str:
        return 'ReadLineTextBuffer("%s",point=%s,mark=%s,selection_mark=%s)' % (
            self.line_buffer,
            self.point,
            self.mark,
            self.selection_mark,
        )

    def insert_text(self, char: str | list[str], argument: int = 1) -> None:
        self.delete_selection()
        self.selection_mark = -1
        self._insert_text(char, argument)

    def to_clipboard(self) -> None:
        if self.enable_win32_clipboard:
            clipboard.set_clipboard_text(self.get_line_text())

    # Movement
    def beginning_of_line(self) -> None:
        self.selection_mark = -1
        self.point = StartOfLine

    def end_of_line(self) -> None:
        self.selection_mark = -1
        self.point = EndOfLine

    def forward_char(self, argument: int = 1) -> None:
        if argument < 0:
            self.backward_char(-argument)
        self.selection_mark = -1
        for _ in range(argument):
            self.point = NextChar

    def backward_char(self, argument: int = 1) -> None:
        if argument < 0:
            self.forward_char(-argument)
        self.selection_mark = -1
        for _ in range(argument):
            self.point = PrevChar

    def forward_word(self, argument: int = 1) -> None:
        if argument < 0:
            self.backward_word(-argument)
        self.selection_mark = -1
        for _ in range(argument):
            self.point = NextWordStart

    def backward_word(self, argument: int = 1) -> None:
        if argument < 0:
            self.forward_word(-argument)
        self.selection_mark = -1
        for _ in range(argument):
            self.point = PrevWordStart

    def forward_word_end(self, argument: int = 1) -> None:
        if argument < 0:
            self.backward_word_end(-argument)
        self.selection_mark = -1
        for _ in range(argument):
            self.point = NextWordEnd

    def backward_word_end(self, argument: int = 1) -> None:
        if argument < 0:
            self.forward_word_end(-argument)
        self.selection_mark = -1
        for _ in range(argument):
            self.point = PrevWordEnd

    # Movement select
    def beginning_of_line_extend_selection(self) -> None:
        if self.enable_selection and self.selection_mark < 0:
            self.selection_mark = self.point
        self.point = StartOfLine

    def end_of_line_extend_selection(self) -> None:
        if self.enable_selection and self.selection_mark < 0:
            self.selection_mark = self.point
        self.point = EndOfLine

    def forward_char_extend_selection(self, argument: int = 1) -> None:
        if argument < 0:
            self.backward_char_extend_selection(-argument)
        if self.enable_selection and self.selection_mark < 0:
            self.selection_mark = self.point
        for _ in range(argument):
            self.point = NextChar

    def backward_char_extend_selection(self, argument: int = 1) -> None:
        if argument < 0:
            self.forward_char_extend_selection(-argument)
        if self.enable_selection and self.selection_mark < 0:
            self.selection_mark = self.point
        for _ in range(argument):
            self.point = PrevChar

    def forward_word_extend_selection(self, argument: int = 1) -> None:
        if argument < 0:
            self.backward_word_extend_selection(-argument)
        if self.enable_selection and self.selection_mark < 0:
            self.selection_mark = self.point
        for _ in range(argument):
            self.point = NextWordStart

    def backward_word_extend_selection(self, argument: int = 1) -> None:
        if argument < 0:
            self.forward_word_extend_selection(-argument)
        if self.enable_selection and self.selection_mark < 0:
            self.selection_mark = self.point
        for _ in range(argument):
            self.point = PrevWordStart

    def forward_word_end_extend_selection(self, argument: int = 1) -> None:
        if argument < 0:
            self.backward_word_end_extend_selection(-argument)
        if self.enable_selection and self.selection_mark < 0:
            self.selection_mark = self.point
        for _ in range(argument):
            self.point = NextWordEnd

    def backward_word_end_extend_selection(self, argument: int = 1) -> None:
        if argument < 0:
            self.forward_word_end_extend_selection(-argument)
        if self.enable_selection and self.selection_mark < 0:
            self.selection_mark = self.point
        for _ in range(argument):
            self.point = PrevWordEnd

    # delete
    def delete_selection(self) -> bool:
        if self.enable_selection and self.selection_mark >= 0:
            if self.selection_mark < self.point:
                del self[self.selection_mark : self.point]
                self.selection_mark = -1
            else:
                del self[self.point : self.selection_mark]
                self.selection_mark = -1
            return True
        else:
            self.selection_mark = -1
            return False

    def delete_char(self, argument: int = 1) -> None:
        if argument < 0:
            self.backward_delete_char(-argument)
        if self.delete_selection():
            argument -= 1
        for _ in range(argument):
            del self[Point]

    def backward_delete_char(self, argument: int = 1) -> None:
        if argument < 0:
            self.delete_char(-argument)
        if self.delete_selection():
            argument -= 1
        for _ in range(argument):
            if self.point > 0:
                self.backward_char()
                self.delete_char()

    def forward_delete_word(self, argument: int = 1) -> None:
        if argument < 0:
            self.backward_delete_word(-argument)
        if self.delete_selection():
            argument -= 1
        for _ in range(argument):
            del self[Point:NextWordStart]

    def backward_delete_word(self, argument: int = 1) -> None:
        if argument < 0:
            self.forward_delete_word(-argument)
        if self.delete_selection():
            argument -= 1
        for _ in range(argument):
            del self[PrevWordStart:Point]

    def delete_current_word(self) -> None:
        if not self.delete_selection():
            del self[CurrentWord]
        self.selection_mark = -1

    def delete_horizontal_space(self) -> None:
        if self[Point] in " \t":
            del self[PrevWordEnd:NextWordStart]
        self.selection_mark = -1

    # Case
    def upcase_word(self) -> None:
        p = self.point
        try:
            self[CurrentWord] = self[CurrentWord].upper()
            self.point = p
        except NotAWordError:
            pass

    def downcase_word(self) -> None:
        p = self.point
        try:
            self[CurrentWord] = self[CurrentWord].lower()
            self.point = p
        except NotAWordError:
            pass

    def capitalize_word(self) -> None:
        p = self.point
        try:
            self[CurrentWord] = self[CurrentWord].capitalize()
            self.point = p
        except NotAWordError:
            pass

    # Transpose
    def transpose_chars(self) -> None:
        p2 = Point(self)
        if p2 == 0:
            return
        elif p2 == len(self):
            p2 = p2 - 1
        p1 = p2 - 1
        self[p2], self[p1] = self[p1], self[p2]
        self.point = p2 + 1

    def transpose_words(self) -> None:
        # The word which ends after the point, and the one before it.
        line = TextLine(self)
        line.point = NextWordEnd
        line.point = start2 = PrevWordStart(line)
        stop2 = NextWordEnd(line)
        line.point = start1 = PrevWordStart(line)
        stop1 = NextWordEnd(line)
        if stop1 > start2:  # there is one word only
            return
        text = self.line_buffer
        between = text[stop1:start2]
        self[start1:stop2] = text[start2:stop2] + between + text[start1:stop1]
        self.point = stop2

    # Kill
    def _kill(self, part: slice) -> None:
        """Delete a part of the line and keep its text for yank."""
        self.add_to_kill_ring(self[part])
        del self[part]

    def kill_line(self) -> None:
        self._kill(slice(Point, EndOfLine))

    def kill_whole_line(self) -> None:
        self._kill(slice(StartOfLine, EndOfLine))

    def backward_kill_line(self) -> None:
        self._kill(slice(StartOfLine, Point))

    def unix_line_discard(self) -> None:
        self._kill(slice(StartOfLine, Point))

    def kill_word(self) -> None:
        """Kills to next word ending"""
        self._kill(slice(Point, NextWordEnd))

    def backward_kill_word(self) -> None:
        """Kills to next word ending"""
        if not self.delete_selection():
            self._kill(slice(PrevWordStart, Point))

    def forward_kill_word(self) -> None:
        """Kills to next word ending"""
        if not self.delete_selection():
            self._kill(slice(Point, NextWordEnd))

    def unix_word_rubout(self) -> None:
        if not self.delete_selection():
            self._kill(slice(PrevSpace, Point))

    def kill_region(self) -> None:
        pass

    def copy_region_as_kill(self) -> None:
        pass

    def copy_backward_word(self) -> None:
        pass

    def copy_forward_word(self) -> None:
        pass

    def yank(self) -> None:
        self.paste_from_kill_ring()

    def yank_pop(self) -> None:
        pass

    # Mark
    def set_mark(self) -> None:
        self.mark = self.point

    def exchange_point_and_mark(self) -> None:
        pass

    def copy_region_to_clipboard(self) -> None:  # ()
        """Copy the text in the region to the windows clipboard."""
        if self.enable_win32_clipboard:
            mark = min(self.mark, len(self.line_buffer))
            cursor = min(self.point, len(self.line_buffer))
            if self.mark == -1:
                return
            begin = min(cursor, mark)
            end = max(cursor, mark)
            toclipboard = "".join(self.line_buffer[begin:end])
            clipboard.set_clipboard_text(toclipboard)

    def copy_selection_to_clipboard(self) -> None:  # ()
        """Copy the text in the region to the windows clipboard."""
        if (
            self.enable_win32_clipboard
            and self.enable_selection
            and self.selection_mark >= 0
        ):
            selection_mark = min(self.selection_mark, len(self.line_buffer))
            cursor = min(self.point, len(self.line_buffer))
            if self.selection_mark == -1:
                return
            begin = min(cursor, selection_mark)
            end = max(cursor, selection_mark)
            toclipboard = "".join(self.line_buffer[begin:end])
            clipboard.set_clipboard_text(toclipboard)

    def cut_selection_to_clipboard(self) -> None:  # ()
        self.copy_selection_to_clipboard()
        self.delete_selection()

    # Paste from the kill ring
    def add_to_kill_ring(self, txt: TextLine) -> None:
        self.kill_ring = [txt] if len(txt) else self.kill_ring
        if lineobj.kill_ring_to_clipboard and len(txt):
            clipboard.set_clipboard_text(txt.get_line_text())

    def paste_from_kill_ring(self) -> None:
        if self.kill_ring:
            self.insert_text(self.kill_ring[0].get_line_text())
