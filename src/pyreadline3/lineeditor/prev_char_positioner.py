# *****************************************************************************
#       Copyright (C) 2006-2020 Jorgen Stenarson. <jorgen.stenarson@bostream.nu>
#       Copyright (C) 2020 Bassem Girgis. <brgirgis@gmail.com>
#
#  Distributed under the terms of the BSD License.  The full license is in
#  the file COPYING, distributed as part of this software.
# *****************************************************************************

"""The positioner of the character before the point."""

# The class comes from pyreadline3.lineeditor.lineobj, which is a legacy file,
# and keeps its exemptions here: pyproject.toml may not grow.
# ruff: noqa: D102
# mypy: disable-error-code="no-untyped-def"

from .line_positioner import LinePositioner

__all__ = ["PrevChar", "PrevCharPositioner"]

# Not the interface, but star imports of this module gave them; 4.0 drops them.
__all__ += ["LinePositioner"]


class PrevCharPositioner(LinePositioner):  # noqa: D101, no docstring: __doc__ stays None
    def __call__(self, line):
        if line.point > 0:
            return line.point - 1
        else:
            return line.point


PrevChar = PrevCharPositioner()
