# *****************************************************************************
#       Copyright (C) 2020 Bassem Girgis. <brgirgis@gmail.com>
#
#  Distributed under the terms of the BSD License.  The full license is in
#  the file COPYING, distributed as part of this software.
# *****************************************************************************

"""The lines ``key: command`` of ``parse_and_bind``."""

from __future__ import annotations

import typing

from .logger import log

if typing.TYPE_CHECKING:
    from ._types import BaseReadline

__all__ = ["bind_named_command"]

#: Escape sequences of GNU readline for the keys which have a name here.
_KEYS = {'"\\t"': "Tab", '"\t"': "Tab", '"\\r"': "Return", '"\\e"': "Escape"}


def bind_named_command(readline: BaseReadline, key: str, command: str) -> None:
    """Bind a key to a command, and ignore a key or a command which is unknown."""
    function = getattr(readline.mode, command.replace("-", "_"), None)
    if not callable(function):
        log(f'unknown func key="{key}" func="{command}"')
        if readline.debug:
            print(  # noqa: T201
                "pyreadline3 parse_and_bind error, unknown "
                f'function to bind: "{command}"'
            )
        return
    try:
        readline.mode._bind_key(_KEYS.get(key, key), function)
    except IndexError:
        log(f'unknown key="{key}" func="{command}"')
