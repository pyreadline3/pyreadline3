# *****************************************************************************
#       Copyright (C) 2006-2020 Jorgen Stenarson. <jorgen.stenarson@bostream.nu>
#       Copyright (C) 2020 Bassem Girgis. <brgirgis@gmail.com>
#
#  Distributed under the terms of the BSD License.  The full license is in
#  the file COPYING, distributed as part of this software.
# *****************************************************************************

"""The old place of ``pyreadline3.modes.emacs_mode``, until 4.0.

Every name of the module moved; importing one from here gives the same object,
with a ``DeprecationWarning``.
"""

import typing

from pyreadline3._moved import moved_names as _moved_names

_MOVED = {
    "DigitArgumentMode": "pyreadline3.modes.digit_argument_mode",
    "EmacsMode": "pyreadline3.modes.emacs_mode",
    "IncrementalSearchPromptMode": "pyreadline3.modes.incremental_search_prompt_mode",
    "LeaveModeTryNext": "pyreadline3.errors",
    "Point": "pyreadline3.modes.emacs_mode",
    "SearchPromptMode": "pyreadline3.modes.search_prompt_mode",
    "basemode": "pyreadline3.modes.emacs_mode",
    "commonprefix": "pyreadline3.modes.emacs_mode",
    "lineobj": "pyreadline3.modes.emacs_mode",
    "log": "pyreadline3.modes.emacs_mode",
}

if typing.TYPE_CHECKING:
    from pyreadline3.errors import LeaveModeTryNext as LeaveModeTryNext
    from pyreadline3.lineeditor import lineobj as lineobj
    from pyreadline3.lineeditor.point import Point as Point
    from pyreadline3.logger import log as log
    from pyreadline3.modes import basemode as basemode
    from pyreadline3.modes.digit_argument_mode import (
        DigitArgumentMode as DigitArgumentMode,
    )
    from pyreadline3.modes.emacs_mode import EmacsMode as EmacsMode
    from pyreadline3.modes.emacs_mode import commonprefix as commonprefix
    from pyreadline3.modes.incremental_search_prompt_mode import (
        IncrementalSearchPromptMode as IncrementalSearchPromptMode,
    )
    from pyreadline3.modes.search_prompt_mode import (
        SearchPromptMode as SearchPromptMode,
    )
else:
    __getattr__, __dir__ = _moved_names(__name__, _MOVED)

# Everything moved: a star import still gives the names it gave before, each
# with its DeprecationWarning, until 4.0.
__all__ = [
    "EmacsMode",
    "Point",
    "basemode",
    "commonprefix",
    "lineobj",
    "log",
]
