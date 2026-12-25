# *****************************************************************************
#       Copyright (C) 2006-2020 Jorgen Stenarson. <jorgen.stenarson@bostream.nu>
#       Copyright (C) 2020 Bassem Girgis. <brgirgis@gmail.com>
#
#  Distributed under the terms of the BSD License.  The full license is in
#  the file COPYING, distributed as part of this software.
# *****************************************************************************

"""The previous word of a line."""

from __future__ import annotations

from .line_slice import LineSlice
from .prev_word_end_positioner import PrevWordEnd
from .prev_word_start_positioner import PrevWordStart
from .text_line import TextLine

__all__ = ["PrevWord"]


class PrevWordLineSlice(LineSlice):
    def __call__(self, line: TextLine) -> slice:
        work = TextLine(line)
        work.point = PrevWordEnd
        stop = work.point
        start = PrevWordStart(work)
        return slice(start, stop)


PrevWord = PrevWordLineSlice()
