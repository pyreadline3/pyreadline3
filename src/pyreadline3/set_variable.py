# *****************************************************************************
#       Copyright (C) 2020 Bassem Girgis. <brgirgis@gmail.com>
#
#  Distributed under the terms of the BSD License.  The full license is in
#  the file COPYING, distributed as part of this software.
# *****************************************************************************

"""The lines ``set variable value`` of ``parse_and_bind``."""

from __future__ import annotations

import typing

from .editing_mode import switch_editing_mode
from .logger import log

if typing.TYPE_CHECKING:
    from ._types import Any, BaseReadline, Callable

__all__ = ["set_variable"]


def _boolean(value: str) -> bool:
    """Read a value as GNU readline does: ``on``, ``1`` and nothing are true."""
    return value.lower().split()[:1] in ([], ["on"], ["1"])


def _on_or_off(value: str) -> str:
    return "on" if _boolean(value) else "off"


def _at_least_one(value: str) -> int:
    return max(1, int(value))


#: The settings of the editing mode, with the type which each one needs.
_OF_THE_MODE: dict[str, Callable[[str], Any]] = {
    "allow_ctrl_c": _boolean,
    "complete_filesystem": _on_or_off,
    "completer_delims": str,
    "ctrl_c_tap_time_interval": float,
    "enable_ipython_paste_for_paths": _boolean,
    "enable_ipython_paste_list_of_lists": _boolean,
    "enable_win32_clipboard": _boolean,
    "mark_directories": _on_or_off,
    "show_all_if_ambiguous": _on_or_off,
    "tabstop": _at_least_one,
}

_BELL_STYLES = {
    "none": "none",
    "off": "none",
    "audible": "audible",
    "on": "audible",
    "visible": "visible",
}


def set_variable(readline: BaseReadline, name: str, value: str) -> None:
    """Set a variable, and ignore an unknown one or a value which it cannot have.

    As in GNU readline, the case of the name does not matter.
    """
    attribute = name.lower().replace("-", "_")
    try:
        if attribute == "bell_style":
            readline.bell_style = _BELL_STYLES[value.strip().lower()]
        elif attribute == "editing_mode":
            switch_editing_mode(readline, value.strip().lower())
        else:
            setattr(readline.mode, attribute, _OF_THE_MODE[attribute](value))
    except (KeyError, ValueError):
        log(f'unknown var="{name}" val="{value}"')
