# *****************************************************************************
#       Copyright (C) 2006-2020 Jorgen Stenarson. <jorgen.stenarson@bostream.nu>
#       Copyright (C) 2020 Bassem Girgis. <brgirgis@gmail.com>
#
#  Distributed under the terms of the BSD License.  The full license is in
#  the file COPYING, distributed as part of this software.
# *****************************************************************************

"""The error of a positioner when the point is not in a word."""

__all__ = ["NotAWordError"]


class NotAWordError(IndexError):  # noqa: D101, no docstring: __doc__ stays None
    pass
