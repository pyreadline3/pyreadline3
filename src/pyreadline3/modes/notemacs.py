# *****************************************************************************
#       Copyright (C) 2006-2020 Jorgen Stenarson. <jorgen.stenarson@bostream.nu>
#       Copyright (C) 2020 Bassem Girgis. <brgirgis@gmail.com>
#
#  Distributed under the terms of the BSD License.  The full license is in
#  the file COPYING, distributed as part of this software.
# *****************************************************************************

"""The old place of ``pyreadline3.modes.not_emacs_mode``, until 4.0.

Every name of the module moved; importing one from here gives the same object,
with a ``DeprecationWarning``.
"""

import typing

from pyreadline3._moved import moved_names as _moved_names

_MOVED = {
    "NotEmacsMode": "pyreadline3.modes.not_emacs_mode",
    "basemode": "pyreadline3.modes.not_emacs_mode",
    "commonprefix": "pyreadline3.modes.not_emacs_mode",
    "history": "pyreadline3.modes.not_emacs_mode",
    "lineobj": "pyreadline3.modes.not_emacs_mode",
    "log": "pyreadline3.modes.not_emacs_mode",
    "logger": "pyreadline3.modes.not_emacs_mode",
}

if typing.TYPE_CHECKING:
    from pyreadline3 import logger as logger
    from pyreadline3.lineeditor import history as history
    from pyreadline3.lineeditor import lineobj as lineobj
    from pyreadline3.logger import log as log
    from pyreadline3.modes import basemode as basemode
    from pyreadline3.modes.not_emacs_mode import NotEmacsMode as NotEmacsMode
    from pyreadline3.modes.not_emacs_mode import commonprefix as commonprefix
else:
    __getattr__, __dir__ = _moved_names(__name__, _MOVED)

# Everything moved: a star import still gives the names it gave before, each
# with its DeprecationWarning, until 4.0.
__all__ = [
    "NotEmacsMode",
    "basemode",
    "commonprefix",
    "history",
    "lineobj",
    "log",
    "logger",
]
