# *****************************************************************************
#       Copyright (C) 2006-2020 Jorgen Stenarson. <jorgen.stenarson@bostream.nu>
#       Copyright (C) 2020 Bassem Girgis. <brgirgis@gmail.com>
#
#  Distributed under the terms of the BSD License.  The full license is in
#  the file COPYING, distributed as part of this software.
# *****************************************************************************

"""The next word of a line."""

from __future__ import annotations

from .line_slice import LineSlice
from .next_word_end_positioner import NextWordEnd
from .next_word_start_positioner import NextWordStart
from .text_line import TextLine

__all__ = ["NextWord"]


class NextWordLineSlice(LineSlice):
    def __call__(self, line: TextLine) -> slice:
        work = TextLine(line)
        work.point = NextWordStart
        start = work.point
        stop = NextWordEnd(work)
        return slice(start, stop)


NextWord = NextWordLineSlice()
