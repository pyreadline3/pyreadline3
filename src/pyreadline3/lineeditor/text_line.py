# *****************************************************************************
#       Copyright (C) 2006-2020 Jorgen Stenarson. <jorgen.stenarson@bostream.nu>
#       Copyright (C) 2020 Bassem Girgis. <brgirgis@gmail.com>
#
#  Distributed under the terms of the BSD License.  The full license is in
#  the file COPYING, distributed as part of this software.
# *****************************************************************************

"""A line of text with a point and a mark."""

from __future__ import annotations

import typing

from ..unicode_helper import biter, ensure_unicode
from . import wordmatcher
from .end_of_line_positioner import EndOfLine
from .line_positioner import LinePositioner
from .line_slice import LineSlice
from .point_positioner import Point
from .start_of_line_positioner import StartOfLine

if typing.TYPE_CHECKING:
    from typing import Self

    from .._types import Any
    from .line_positioner import LinePositioner
    from .line_slice import LineSlice

    _Key = int | slice | LineSlice | LinePositioner
    _Text: typing.TypeAlias = "str | list[str] | TextLine"

__all__ = ["TextLine"]


def quote_char(c: str) -> str:
    # The console cannot show a NUL character.
    return c if ord(c) > 0 else ""


class TextLine:
    def __init__(
        self, txtstr: _Text, point: int | None = None, mark: int | None = None
    ) -> None:
        self.line_buffer: list[str] = []
        self._point = 0
        self.mark = -1
        self.undo_stack: list[TextLine] = []
        self.overwrite = False
        if isinstance(txtstr, TextLine):  # copy
            self.line_buffer = txtstr.line_buffer[:]
            if point is None:
                self.point = txtstr.point
            else:
                self.point = point
            if mark is None:
                self.mark = txtstr.mark
            else:
                self.mark = mark
        else:
            if type(txtstr) is str:
                # What _insert_text does, at once, for the lines of a history.
                self.line_buffer = list(txtstr)
            else:
                self._insert_text(txtstr)
            self.point = 0 if point is None else point
            self.mark = -1 if mark is None else mark
        self.is_word_token = wordmatcher.is_word_token
        self.next_start_segment = wordmatcher.next_start_segment
        self.next_end_segment = wordmatcher.next_end_segment
        self.prev_start_segment = wordmatcher.prev_start_segment
        self.prev_end_segment = wordmatcher.prev_end_segment

    def push_undo(self) -> None:
        l_text = self.get_line_text()
        if self.undo_stack and l_text == self.undo_stack[-1].get_line_text():
            self.undo_stack[-1].point = self.point
        else:
            self.undo_stack.append(self.copy())

    def pop_undo(self) -> None:
        if len(self.undo_stack) >= 2:
            self.undo_stack.pop()
            self.set_top_undo()
            self.undo_stack.pop()
        else:
            self.reset_line()
            self.undo_stack = []

    def set_top_undo(self) -> None:
        if self.undo_stack:
            undo = self.undo_stack[-1]
            self.line_buffer = undo.line_buffer
            self.point = undo.point
            self.mark = undo.mark
        else:
            pass

    def __repr__(self) -> str:
        return 'TextLine("%s",point=%s,mark=%s)' % (
            self.line_buffer,
            self.point,
            self.mark,
        )

    def copy(self) -> Self:
        return self.__class__(self)

    def set_point(self, value: int | LinePositioner) -> None:
        if isinstance(value, LinePositioner):
            value = value(self)
        assert value <= len(self.line_buffer)
        if value > len(self.line_buffer):
            value = len(self.line_buffer)
        self._point = value

    def get_point(self) -> int:
        return self._point

    if typing.TYPE_CHECKING:

        @property
        def point(self) -> int: ...
        @point.setter
        def point(self, value: int | LinePositioner) -> None: ...
    else:
        point = property(get_point, set_point)

    def visible_line_width(self, position: int | LinePositioner = Point) -> int:
        """Return the visible width of the text up to position."""
        extra_char_width = len(
            [None for c in self[:position].line_buffer if 0x2013 <= ord(c) <= 0xFFFD]
        )
        return (  # type: ignore[no-any-return]
            len(self[:position].quoted_text())
            + self[:position].line_buffer.count("\t") * 7
            + extra_char_width
        )

    def quoted_text(self) -> str:
        quoted = [quote_char(c) for c in self.line_buffer]
        return "".join(map(ensure_unicode, quoted))

    def get_line_text(self) -> str:
        buf = self.line_buffer
        try:
            return "".join(buf)
        except TypeError:  # characters given as bytes
            return "".join(map(ensure_unicode, buf))

    def set_line(self, text: str, cursor: int | None = None) -> None:
        self.line_buffer = [c for c in str(text)]
        if cursor is None:
            self.point = len(self.line_buffer)
        else:
            self.point = cursor

    def reset_line(self) -> None:
        self.line_buffer = []
        self.point = 0

    def end_of_line(self) -> None:
        self.point = len(self.line_buffer)

    def _insert_text(self, text: str | list[str], argument: int = 1) -> None:
        text = text * argument
        if self.overwrite:
            for c in biter(text):
                self.line_buffer[self.point : self.point + 1] = [c]
                self.point += 1
        else:
            for c in biter(text):
                self.line_buffer.insert(self.point, c)
                self.point += 1

    def __getitem__(self, key: _Key | tuple[Any, ...]) -> Any:
        # Check if key is LineSlice, convert to regular slice
        # and continue processing
        if isinstance(key, LineSlice):
            key = key(self)
        if isinstance(key, slice):
            if key.step is None:
                pass
            else:
                raise RuntimeError('step is not "None"')
            if key.start is None:
                start = StartOfLine(self)
            elif isinstance(key.start, LinePositioner):
                start = key.start(self)
            else:
                start = key.start
            if key.stop is None:
                stop = EndOfLine(self)
            elif isinstance(key.stop, LinePositioner):
                stop = key.stop(self)
            else:
                stop = key.stop
            return self.__class__(self.line_buffer[start:stop], point=0)
        elif isinstance(key, LinePositioner):
            return self.line_buffer[key(self)]
        elif isinstance(key, tuple):
            # Multiple slice not allowed
            raise IndexError("Cannot use step in line buffer indexing")
        else:
            return self.line_buffer[key]

    def __delitem__(self, key: _Key) -> None:
        point = self.point
        if isinstance(key, LineSlice):
            key = key(self)
        if isinstance(key, slice):
            start = key.start
            stop = key.stop
            if isinstance(start, LinePositioner):
                start = start(self)
            elif start is None:
                start = 0
            if isinstance(stop, LinePositioner):
                stop = stop(self)
            elif stop is None:
                stop = EndOfLine(self)
        elif isinstance(key, LinePositioner):
            start = key(self)
            stop = start + 1
        else:
            start = key
            stop = key + 1
        prev = self.line_buffer[:start]
        rest = self.line_buffer[stop:]
        self.line_buffer = prev + rest
        if point > stop:
            self.point = point - (stop - start)
        elif point >= start and point <= stop:
            self.point = start

    def __setitem__(self, key: _Key, value: _Text) -> None:
        if isinstance(key, LineSlice):
            key = key(self)
        if isinstance(key, slice):
            start = key.start
            stop = key.stop
        elif isinstance(key, LinePositioner):
            start = key(self)
            stop = start + 1
        else:
            start = key
            stop = key + 1
        prev = self.line_buffer[:start]
        value = self.__class__(value).line_buffer
        rest = self.line_buffer[stop:]
        out = prev + value + rest
        if len(out) >= len(self):
            self.point = len(self)
        self.line_buffer = out

    def __len__(self) -> int:
        return len(self.line_buffer)

    def upper(self) -> Self:
        self.line_buffer = [x.upper() for x in self.line_buffer]
        return self

    def lower(self) -> Self:
        self.line_buffer = [x.lower() for x in self.line_buffer]
        return self

    def capitalize(self) -> Self:
        self.set_line(self.get_line_text().capitalize(), self.point)
        return self

    def startswith(self, txt: str) -> bool:
        return self.get_line_text().startswith(txt)

    def endswith(self, txt: str) -> bool:
        return self.get_line_text().endswith(txt)

    def __contains__(self, txt: str) -> bool:
        return txt in self.get_line_text()
