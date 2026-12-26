# *****************************************************************************
#       Copyright (C) 2020 Bassem Girgis. <brgirgis@gmail.com>
#
#  Distributed under the terms of the BSD License.  The full license is in
#  the file COPYING, distributed as part of this software.
# *****************************************************************************

"""The switch from one editing mode to another."""

from __future__ import annotations

import typing

if typing.TYPE_CHECKING:
    from ._types import BaseReadline

__all__ = ["switch_editing_mode"]

# GNU readline has one of each for all its modes; here every mode has its own.
_SHARED = (
    "_history",
    "l_buffer",
    "prompt",
    "first_prompt",
    "startup_hook",
    "pre_input_hook",
    "completer",
    "completer_delims",
    "begidx",
    "endidx",
    "show_all_if_ambiguous",
    "mark_directories",
    "complete_filesystem",
    "tabstop",
    "enable_ipython_paste_for_paths",
    "enable_ipython_paste_list_of_lists",
    "enable_win32_clipboard",
    "paste_line_buffer",
)


def switch_editing_mode(readline: BaseReadline, name: str) -> None:
    """Make the mode with this name, ``emacs`` or ``vi``, the active one.

    What belongs to readline and not to a mode, such as the history, the completer
    and the settings, goes along. The key bindings stay with their mode.
    """
    old = readline.mode
    new = {mode.mode: mode for mode in readline.editingmodes}[name]
    for attribute in _SHARED:
        setattr(new, attribute, getattr(old, attribute))
    readline.mode = new
