# *****************************************************************************
#       Copyright (C) 2006-2020 Jorgen Stenarson. <jorgen.stenarson@bostream.nu>
#       Copyright (C) 2020 Bassem Girgis. <brgirgis@gmail.com>
#
#  Distributed under the terms of the BSD License.  The full license is in
#  the file COPYING, distributed as part of this software.
# *****************************************************************************


from __future__ import annotations

import typing

from .._moved import moved_names as _moved_names
from .current_word_line_slice import CurrentWord as _CurrentWord
from .end_of_line_positioner import EndOfLine as _EndOfLine
from .line_positioner import LinePositioner as _LinePositioner
from .mark import Mark as _Mark
from .next_char_positioner import NextChar as _NextChar
from .next_word_end_positioner import NextWordEnd as _NextWordEnd
from .next_word_start_positioner import NextWordStart as _NextWordStart
from .point_positioner import Point as _Point
from .prev_char_positioner import PrevChar as _PrevChar
from .prev_space_positioner import PrevSpace as _PrevSpace
from .prev_word_end_positioner import PrevWordEnd as _PrevWordEnd
from .prev_word_start_positioner import PrevWordStart as _PrevWordStart
from .start_of_line_positioner import StartOfLine as _StartOfLine
from .word_end_positioner import WordEnd as _WordEnd
from .word_start_positioner import WordStart as _WordStart

_MOVED = {
    "NextWord": "pyreadline3.lineeditor",
    "NextWordLineSlice": "pyreadline3.lineeditor.next_word_line_slice",
    "PrevWord": "pyreadline3.lineeditor",
    "PrevWordLineSlice": "pyreadline3.lineeditor.prev_word_line_slice",
    "ReadLineTextBuffer": "pyreadline3.lineeditor",
    "TextLine": "pyreadline3.lineeditor",
    "biter": "pyreadline3.unicode_helper",
    "ensure_unicode": "pyreadline3.unicode_helper",
    "quote_char": "pyreadline3.lineeditor.text_line",
}

if typing.TYPE_CHECKING:
    from ..unicode_helper import biter as biter
    from ..unicode_helper import ensure_unicode as ensure_unicode
    from .next_word_line_slice import NextWord as NextWord
    from .next_word_line_slice import NextWordLineSlice as NextWordLineSlice
    from .prev_word_line_slice import PrevWord as PrevWord
    from .prev_word_line_slice import PrevWordLineSlice as PrevWordLineSlice
    from .read_line_text_buffer import ReadLineTextBuffer as ReadLineTextBuffer
    from .text_line import TextLine as TextLine
    from .text_line import quote_char as quote_char
else:
    __getattr__, __dir__ = _moved_names(__name__, _MOVED)

__all__ = ["ReadLineTextBuffer", "kill_ring_to_clipboard"]


# set to true to copy every addition to kill ring to clipboard
kill_ring_to_clipboard = False


k = _Mark()

# Every positioner which is imported above.
all_positioners = sorted(
    [
        (value.__class__.__name__.replace("Positioner", ""), value)
        for key, value in globals().items()
        if isinstance(value, _LinePositioner)
    ]
)
