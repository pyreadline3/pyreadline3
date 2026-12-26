# *****************************************************************************
#       Copyright (C) 2006-2020 Jorgen Stenarson. <jorgen.stenarson@bostream.nu>
#       Copyright (C) 2020 Bassem Girgis. <brgirgis@gmail.com>
#
#  Distributed under the terms of the BSD License.  The full license is in
#  the file COPYING, distributed as part of this software.
# *****************************************************************************

from __future__ import annotations

import os
import typing

from ..logger import log
from ..unicode_helper import ensure_str, ensure_unicode
from .end_of_line_positioner import EndOfLine as _EndOfLine
from .read_line_text_buffer import ReadLineTextBuffer
from .text_line import TextLine

if typing.TYPE_CHECKING:
    from .._types import Any, Callable, Filename

__all__ = ["LineHistory"]


class LineHistory:
    def __init__(self) -> None:
        self.history: list[ReadLineTextBuffer] = []
        self._history_length = 100
        self._history_cursor = 0
        #: The line being entered, while a line of the history is shown.
        self._typed_line: str | None = None
        self.history_filename = os.path.expanduser(ensure_str("~/.history"))
        self.lastcommand: Callable[..., Any] | None = None
        self.query = ""
        self.last_search_for = ""

    def get_current_history_length(self) -> int:
        """Return the number of lines currently in the history.
        (This is different from get_history_length(), which returns
        the maximum number of lines that will be written to a history file.)"""
        value = len(self.history)
        log("get_current_history_length:%d" % value)
        return value

    def get_history_length(self) -> int:
        """Return the desired length of the history file. Negative values imply
        unlimited history file size."""
        value = self._history_length
        log("get_history_length:%d" % value)
        return value

    def get_history_item(self, index: int) -> str:
        """Return the current contents of history item at index (starts with index 1)."""
        item = self.history[index - 1]
        log("get_history_item: index:%d item:%r" % (index, item))
        return item.get_line_text()

    def set_history_length(self, value: int) -> None:
        log("set_history_length: old:%d new:%d" % (self._history_length, value))
        self._history_length = value

    def get_history_cursor(self) -> int:
        value = self._history_cursor
        log("get_history_cursor:%d" % value)
        return value

    def set_history_cursor(self, value: int) -> None:
        log("set_history_cursor: old:%d new:%d" % (self._history_cursor, value))
        self._history_cursor = value

    history_length = property(get_history_length, set_history_length)
    history_cursor = property(get_history_cursor, set_history_cursor)

    def clear_history(self) -> None:
        """Clear readline history."""
        self.history[:] = []
        self.history_cursor = 0

    def read_history_file(self, filename: Filename | None = None) -> None:
        """Load a readline history file."""
        if filename is None:
            filename = self.history_filename
        try:
            with open(filename, "rb") as fd:
                lines = fd.read().splitlines()
        except OSError:
            self.history = []
            self.history_cursor = 0
            return
        for data in lines:
            try:
                line = data.decode("utf-8")
            except UnicodeDecodeError:  # older versions wrote the code page
                line = data.decode("mbcs", "replace")
            self._append(line.rstrip())
        if lines:  # once, not for each line: every change is logged
            self.history_cursor = len(self.history)

    def write_history_file(self, filename: Filename | None = None) -> None:
        """Save a readline history file."""
        if filename is None:
            filename = self.history_filename
        lines = self.history
        if self.history_length >= 0:  # a negative length is no limit
            lines = lines[max(0, len(lines) - self.history_length) :]
        with open(filename, "w", encoding="utf-8", errors="replace", newline="\n") as fp:
            fp.writelines(line.get_line_text() + "\n" for line in lines)

    def add_history(self, line: str | bytes | TextLine) -> None:
        """Append a line to the history buffer, as if it was the last line typed."""
        self._append(line if isinstance(line, TextLine) else ensure_unicode(line))
        self.history_cursor = len(self.history)

    def _append(self, line: str | TextLine) -> None:
        """Append a copy of the line unless it is empty or repeats the last one."""
        entry = ReadLineTextBuffer(line)
        text = entry.get_line_text()
        if text and not (self.history and self.history[-1].get_line_text() == text):
            self.history.append(entry)

    def keep_typed_line(self, current: TextLine) -> None:
        """Remember the line being entered before a line of the history is shown."""
        if self._history_cursor >= len(self.history):
            self._typed_line = current.get_line_text()

    def previous_history(self, current: ReadLineTextBuffer) -> None:  # (C-p)
        """Move back through the history list, fetching the previous command."""
        self.keep_typed_line(current)
        if self.history_cursor > 0:
            self.history_cursor -= 1
            current.set_line(self.history[self.history_cursor].get_line_text())
            current.point = _EndOfLine

    def next_history(self, current: ReadLineTextBuffer) -> None:  # (C-n)
        """Move forward through the history list, fetching the next command."""
        if self.history_cursor < len(self.history) - 1:
            self.history_cursor += 1
            current.set_line(self.history[self.history_cursor].get_line_text())
        elif self._typed_line is not None:
            self.end_of_history(current)

    def beginning_of_history(  # (M-<)
        self, current: ReadLineTextBuffer | None = None
    ) -> None:
        """Move to the first line in the history, and show it in current."""
        if current is not None and self.history:
            self.keep_typed_line(current)
            current.set_line(self.history[0].get_line_text())
        self.history_cursor = 0

    def end_of_history(self, current: ReadLineTextBuffer) -> None:  # (M->)
        """Move to the end of the input history, i.e., the line currently
        being entered."""
        if self._history_cursor < len(self.history) and self._typed_line is not None:
            current.set_line(self._typed_line)
        self.history_cursor = len(self.history)

    def reverse_search_history(self, searchfor: str, startpos: int | None = None) -> str:
        """Return the last line with the text up to the position, see _search_text."""
        return self._search_text(searchfor, startpos, -1)

    def forward_search_history(self, searchfor: str, startpos: int | None = None) -> str:
        """Return the first line with the text from the position, see _search_text."""
        return self._search_text(searchfor, startpos, 1)

    def _search_text(self, searchfor: str, startpos: int | None, direction: int) -> str:
        """Go to a line with the text and return it.

        The same text again finds the next match when the position is on one.
        Without a match the position stays, and so the result is the line
        there, or an empty text after the end of the history.
        """
        if startpos is None:
            startpos = self._history_cursor
        end = len(self.history)
        begin = max(min(startpos, end - 1), 0)
        matches = (
            index
            for index in range(begin, end if direction > 0 else -1, direction)
            if index < end and searchfor in self.history[index]
        )
        found = next(matches, startpos)
        if found == startpos and self.last_search_for == searchfor:
            found = next(matches, found)
        self._history_cursor = found
        self.last_search_for = searchfor
        log("search_history: old:%d new:%d" % (startpos, found))
        return self.history[found].get_line_text() if found < end else ""

    def _search(
        self, direction: int, partial: ReadLineTextBuffer
    ) -> ReadLineTextBuffer:
        commands = (self.history_search_forward, self.history_search_backward)
        if self.lastcommand not in commands:
            self.query = partial[0 : partial.point].get_line_text()
        self.keep_typed_line(partial)
        cursor = self._history_cursor
        end = len(self.history)

        def matches(index: int) -> bool:
            return self._line_at(index).startswith(self.query)

        found = cursor + direction
        while 0 <= found <= end and not matches(found):
            found += direction
        if not 0 <= found <= end or (found == end and self._typed_line is None):
            if cursor >= end or not matches(cursor):
                return ReadLineTextBuffer(partial, point=partial.point)
            found = cursor
        self.history_cursor = found
        text = self._line_at(found)
        return ReadLineTextBuffer(text, point=len(self.query) or len(text))

    def _line_at(self, index: int) -> str:
        """Return a line of the history, or after its end the typed line."""
        if index < len(self.history):
            return self.history[index].get_line_text()
        return self._typed_line or ""

    def history_search_forward(  # ()
        self, partial: ReadLineTextBuffer
    ) -> ReadLineTextBuffer:
        """Search forward through the history for the string of characters
        between the start of the current line and the point. This is a
        non-incremental search. By default, this command is unbound."""
        return self._search(1, partial)

    def history_search_backward(  # ()
        self, partial: ReadLineTextBuffer
    ) -> ReadLineTextBuffer:
        """Search backward through the history for the string of characters
        between the start of the current line and the point. This is a
        non-incremental search. By default, this command is unbound."""

        return self._search(-1, partial)
