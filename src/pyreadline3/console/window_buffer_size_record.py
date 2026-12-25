# *****************************************************************************
#       Copyright (C) 2003-2006 Gary Bishop.
#       Copyright (C) 2006-2020 Jorgen Stenarson. <jorgen.stenarson@bostream.nu>
#       Copyright (C) 2020 Bassem Girgis. <brgirgis@gmail.com>
#
#  Distributed under the terms of the BSD License.  The full license is in
#  the file COPYING, distributed as part of this software.
# *****************************************************************************

"""A change of the size of the console screen buffer."""

from ctypes import Structure

from .coord import COORD

__all__ = ["WINDOW_BUFFER_SIZE_RECORD"]

# Not the interface, but star imports of this module gave them; 4.0 drops them.
__all__ += ["COORD"]


class WINDOW_BUFFER_SIZE_RECORD(Structure):  # noqa: D101, no docstring: __doc__ stays None
    _fields_ = [("dwSize", COORD)]
