# *****************************************************************************
#       Copyright (C) 2006-2020 Jorgen Stenarson. <jorgen.stenarson@bostream.nu>
#       Copyright (C) 2020 Bassem Girgis. <brgirgis@gmail.com>
#
#  Distributed under the terms of the BSD License.  The full license is in
#  the file COPYING, distributed as part of this software.
# *****************************************************************************

"""The positioner of the end of the word at the point."""

# The class is moved unchanged from pyreadline3.lineeditor.lineobj, which is a
# legacy file, and keeps its exemptions here: pyproject.toml may not grow.
# ruff: noqa: D102
# mypy: disable-error-code="assignment, call-arg, misc, no-untyped-def, operator"

from ..errors import NotAWordError
from .line_positioner import LinePositioner
from .next_word_end import NextWordEnd
from .point import Point

__all__ = ["WordEnd"]

# Not the interface, but star imports of this module gave them; 4.0 drops them.
_KEPT_FOR_STAR_IMPORT = ["LinePositioner", "NextWordEnd", "NotAWordError", "Point"]
__all__ += _KEPT_FOR_STAR_IMPORT


class WordEnd(LinePositioner):  # noqa: D101, no docstring: __doc__ stays None
    # Defined in pyreadline3.lineeditor.lineobj before, and still importable
    # from there. Keeping its old place keeps repr() and pickles unchanged.
    __module__ = "pyreadline3.lineeditor.lineobj"

    def __call__(self, line):
        if line.is_word_token(line.get_line_text()[Point(line) : Point(line) + 1]):
            if line.is_word_token(
                line.get_line_text()[Point(line) + 1 : Point(line) + 2]
            ):
                return NextWordEnd(line)
            else:
                return line.point
        else:
            raise NotAWordError("Point is not in a word")


WordEnd = WordEnd()
