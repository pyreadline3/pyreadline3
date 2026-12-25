# *****************************************************************************
#       Copyright (C) 2003-2006 Gary Bishop.
#       Copyright (C) 2006-2020 Jorgen Stenarson. <jorgen.stenarson@bostream.nu>
#       Copyright (C) 2020 Bassem Girgis. <brgirgis@gmail.com>
#
#  Distributed under the terms of the BSD License.  The full license is in
#  the file COPYING, distributed as part of this software.
# *****************************************************************************

"""The old place of the classes of ``readline``."""

from __future__ import annotations

import typing

from ._moved import moved_names as _moved_names

_MOVED = {
    "BaseReadline": "pyreadline3",
    "GetSetError": "pyreadline3.errors",
    "Readline": "pyreadline3",
    "ReadlineError": "pyreadline3.errors",
    "ensure_str": "pyreadline3.unicode_helper",
    "ensure_unicode": "pyreadline3.unicode_helper",
    "execfile": "pyreadline3.py3k_compat",
    "is_callable": "pyreadline3.py3k_compat",
    "log": "pyreadline3.logger",
    "make_key_press_from_key_description": "pyreadline3.keysyms",
}

if typing.TYPE_CHECKING:
    from .base_readline import BaseReadline as BaseReadline
    from .errors import GetSetError as GetSetError
    from .errors import ReadlineError as ReadlineError
    from .keysyms import (
        make_key_press_from_key_description as make_key_press_from_key_description,
    )
    from .logger import log as log
    from .py3k_compat import execfile as execfile
    from .py3k_compat import is_callable as is_callable
    from .readline import Readline as Readline
    from .unicode_helper import ensure_str as ensure_str
    from .unicode_helper import ensure_unicode as ensure_unicode
else:
    __getattr__, __dir__ = _moved_names(__name__, _MOVED)

default_prompt = ""

__all__ = ["Readline"]
