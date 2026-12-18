# *****************************************************************************
#       Copyright (C) 2006-2020 Jorgen Stenarson. <jorgen.stenarson@bostream.nu>
#       Copyright (C) 2020 Bassem Girgis. <brgirgis@gmail.com>
#
#  Distributed under the terms of the BSD License.  The full license is in
#  the file COPYING, distributed as part of this software.
# *****************************************************************************

"""The slice of the character at the point."""

# The class is moved unchanged from pyreadline3.lineeditor.lineobj, which is a
# legacy file, and keeps its exemptions here: pyproject.toml may not grow.
# ruff: noqa: D102
# mypy: disable-error-code="assignment, call-arg, misc, no-untyped-def, operator"

from .line_slice import LineSlice
from .point import Point

__all__ = ["PointSlice"]

# Not the interface, but star imports of this module gave them; 4.0 drops them.
_KEPT_FOR_STAR_IMPORT = ["LineSlice", "Point"]
__all__ += _KEPT_FOR_STAR_IMPORT


class PointSlice(LineSlice):  # noqa: D101, no docstring: __doc__ stays None
    # Defined in pyreadline3.lineeditor.lineobj before, and still importable
    # from there. Keeping its old place keeps repr() and pickles unchanged.
    __module__ = "pyreadline3.lineeditor.lineobj"

    def __call__(self, line):
        return slice(Point(line), Point(line) + 1, None)


PointSlice = PointSlice()
