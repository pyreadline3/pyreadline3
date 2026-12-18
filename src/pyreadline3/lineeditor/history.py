# *****************************************************************************
#       Copyright (C) 2006-2020 Jorgen Stenarson. <jorgen.stenarson@bostream.nu>
#       Copyright (C) 2020 Bassem Girgis. <brgirgis@gmail.com>
#
#  Distributed under the terms of the BSD License.  The full license is in
#  the file COPYING, distributed as part of this software.
# *****************************************************************************

"""The old place of ``pyreadline3.lineeditor.line_history``, until 4.0.

Every name of the module moved; importing one from here gives the same object,
with a ``DeprecationWarning``.
"""

import typing

from pyreadline3._moved import moved_names as _moved_names

_MOVED = {
    "EscapeHistory": "pyreadline3.errors",
    "LineHistory": "pyreadline3.lineeditor.line_history",
    "ensure_str": "pyreadline3.lineeditor.line_history",
    "ensure_unicode": "pyreadline3.lineeditor.line_history",
    "lineobj": "pyreadline3.lineeditor.line_history",
    "log": "pyreadline3.lineeditor.line_history",
}

if typing.TYPE_CHECKING:
    from pyreadline3.errors import EscapeHistory as EscapeHistory
    from pyreadline3.lineeditor import lineobj as lineobj
    from pyreadline3.lineeditor.line_history import LineHistory as LineHistory
    from pyreadline3.logger import log as log
    from pyreadline3.unicode_helper import ensure_str as ensure_str
    from pyreadline3.unicode_helper import ensure_unicode as ensure_unicode
else:
    __getattr__, __dir__ = _moved_names(__name__, _MOVED)

# Every name moved, and a deprecated name is never in __all__.
__all__: "list[str]" = []
