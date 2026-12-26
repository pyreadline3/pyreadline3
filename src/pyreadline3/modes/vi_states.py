# *****************************************************************************
#       Copyright (C) 2003-2006 Gary Bishop.
#       Copyright (C) 2006-2020 Michael Graz. <mgraz@plan10.com>
#       Copyright (C) 2006-2020 Jorgen Stenarson. <jorgen.stenarson@bostream.nu>
#       Copyright (C) 2020 Bassem Girgis. <brgirgis@gmail.com>
#
#  Distributed under the terms of the BSD License.  The full license is in
#  the file COPYING, distributed as part of this software.
# *****************************************************************************

"""The states of a command of the vi mode, in the order in which they follow."""

__all__ = [
    "VI_AFTER_ACTION",
    "VI_ACTION",
    "VI_BEGIN",
    "VI_END",
    "VI_MOTION",
    "VI_MOTION_ARGUMENT",
    "VI_MULTI1",
    "VI_MULTI2",
    "VI_REPLACE_ONE",
    "VI_SEARCH",
    "VI_TEXT",
]

VI_BEGIN = "vi_begin"
VI_MULTI1 = "vi_multi1"
VI_ACTION = "vi_action"
VI_MULTI2 = "vi_multi2"
VI_MOTION = "vi_motion"
VI_MOTION_ARGUMENT = "vi_motion_argument"
VI_REPLACE_ONE = "vi_replace_one"
VI_TEXT = "vi_text"
VI_SEARCH = "vi_search"
VI_END = "vi_end"

# The keys which may follow the command d, c or y; digits may too.
VI_AFTER_ACTION = frozenset("dcyhl0^$|wWeEbBfFtT;,%\x08")
