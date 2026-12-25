# *****************************************************************************
#       Copyright (C) 2003-2006 Gary Bishop.
#       Copyright (C) 2006-2020 Michael Graz. <mgraz@plan10.com>
#       Copyright (C) 2006-2020 Jorgen Stenarson. <jorgen.stenarson@bostream.nu>
#       Copyright (C) 2020 Bassem Girgis. <brgirgis@gmail.com>
#
#  Distributed under the terms of the BSD License.  The full license is in
#  the file COPYING, distributed as part of this software.
# *****************************************************************************

"""The motions of a command of the vi mode."""

# The methods are moved unchanged from pyreadline3.modes.vi_command, which is a
# legacy file, and keep its exemptions here: pyproject.toml may not grow.
# ruff: noqa: D102

from __future__ import annotations

import typing

from .vi import (
    vi_is_space,
    vi_pos_back_long,
    vi_pos_back_short,
    vi_pos_end_long,
    vi_pos_end_short,
    vi_pos_find_char_backward,
    vi_pos_find_char_forward,
    vi_pos_matching,
    vi_pos_to_char_backward,
    vi_pos_to_char_forward,
    vi_pos_word_long,
    vi_pos_word_short,
)

if typing.TYPE_CHECKING:
    from .._types import Any, Sequence
    from .vi_mode import ViMode

    _Line = Sequence[str]

__all__ = ["ViMotions"]


class ViMotions:
    """Where the motions lead from an index of the line."""

    readline: ViMode

    def motion_beginning_of_line(
        self, line: _Line, index: int = 0, count: int = 1, **kw: Any
    ) -> int:
        return 0

    def motion_end_in_line(
        self, line: _Line, index: int = 0, count: int = 1, **kw: Any
    ) -> int:
        return max(0, len(self.readline.l_buffer.line_buffer) - 1)

    def motion_word_short(
        self, line: _Line, index: int = 0, count: int = 1, **kw: Any
    ) -> int:
        return vi_pos_word_short(line, index, count)

    def motion_word_long(
        self, line: _Line, index: int = 0, count: int = 1, **kw: Any
    ) -> int:
        return vi_pos_word_long(line, index, count)

    def motion_end_short(
        self, line: _Line, index: int = 0, count: int = 1, **kw: Any
    ) -> int:
        return vi_pos_end_short(line, index, count)

    def motion_end_long(
        self, line: _Line, index: int = 0, count: int = 1, **kw: Any
    ) -> int:
        return vi_pos_end_long(line, index, count)

    def motion_change_short(
        self, line: _Line, index: int = 0, count: int = 1, **kw: Any
    ) -> int:
        """Return the last character which cw changes: not the space after it."""
        if vi_is_space("".join(line[index : index + 1])):  # one, not all of them
            return vi_pos_end_short(line, index, count - 1) if count > 1 else index
        return vi_pos_end_short(line, index - 1, count)

    def motion_change_long(
        self, line: _Line, index: int = 0, count: int = 1, **kw: Any
    ) -> int:
        """Return the last character which cW changes."""
        if vi_is_space("".join(line[index : index + 1])):
            return vi_pos_end_long(line, index, count - 1) if count > 1 else index
        return vi_pos_end_long(line, index - 1, count)

    def motion_back_short(
        self, line: _Line, index: int = 0, count: int = 1, **kw: Any
    ) -> int:
        return vi_pos_back_short(line, index, count)

    def motion_back_long(
        self, line: _Line, index: int = 0, count: int = 1, **kw: Any
    ) -> int:
        return vi_pos_back_long(line, index, count)

    def motion_find_char_forward(
        self, line: _Line, index: int = 0, count: int = 1, char: str | None = None
    ) -> int:
        return vi_pos_find_char_forward(line, char, index, count)  # type: ignore[arg-type]

    def motion_find_char_backward(
        self, line: _Line, index: int = 0, count: int = 1, char: str | None = None
    ) -> int:
        return vi_pos_find_char_backward(line, char, index, count)  # type: ignore[arg-type]

    def motion_to_char_forward(
        self, line: _Line, index: int = 0, count: int = 1, char: str | None = None
    ) -> int:
        return vi_pos_to_char_forward(line, char, index, count)  # type: ignore[arg-type]

    def motion_to_char_backward(
        self, line: _Line, index: int = 0, count: int = 1, char: str | None = None
    ) -> int:
        return vi_pos_to_char_backward(line, char, index, count)  # type: ignore[arg-type]

    def motion_left(
        self, line: _Line, index: int = 0, count: int = 1, char: str | None = None
    ) -> int:
        return max(0, index - count)

    def motion_right(
        self, line: _Line, index: int = 0, count: int = 1, char: str | None = None
    ) -> int:
        return min(len(line), index + count)

    def motion_matching(
        self, line: _Line, index: int = 0, count: int = 1, char: str | None = None
    ) -> int:
        return vi_pos_matching(line, index)

    def motion_column(
        self, line: _Line, index: int = 0, count: int = 1, char: str | None = None
    ) -> int:
        return max(0, count - 1)
