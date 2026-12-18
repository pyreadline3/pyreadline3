# *****************************************************************************
#       Copyright (C) 2006-2020 Jorgen Stenarson. <jorgen.stenarson@bostream.nu>
#       Copyright (C) 2020 Bassem Girgis. <brgirgis@gmail.com>
#
#  Distributed under the terms of the BSD License.  The full license is in
#  the file COPYING, distributed as part of this software.
# *****************************************************************************

"""The old place of ``pyreadline3.modes.base_mode``, until 4.0.

Every name of the module moved; importing one from here gives the same object,
with a ``DeprecationWarning``.
"""

import typing

from pyreadline3._moved import moved_names as _moved_names

_MOVED = {
    "BaseMode": "pyreadline3.modes.base_mode",
    "ReadlineError": "pyreadline3.modes.base_mode",
    "clipboard": "pyreadline3.modes.base_mode",
    "commonprefix": "pyreadline3.modes.base_mode",
    "ensure_str": "pyreadline3.modes.base_mode",
    "ensure_unicode": "pyreadline3.modes.base_mode",
    "history": "pyreadline3.modes.base_mode",
    "is_callable": "pyreadline3.modes.base_mode",
    "is_ironpython": "pyreadline3.modes.base_mode",
    "lineobj": "pyreadline3.modes.base_mode",
    "log": "pyreadline3.modes.base_mode",
    "make_key_press_from_key_description": "pyreadline3.modes.base_mode",
}

if typing.TYPE_CHECKING:
    from pyreadline3 import clipboard as clipboard
    from pyreadline3.errors import ReadlineError as ReadlineError
    from pyreadline3.keysyms import (
        make_key_press_from_key_description as make_key_press_from_key_description,
    )
    from pyreadline3.lineeditor import history as history
    from pyreadline3.lineeditor import lineobj as lineobj
    from pyreadline3.logger import log as log
    from pyreadline3.modes.base_mode import BaseMode as BaseMode
    from pyreadline3.modes.base_mode import commonprefix as commonprefix
    from pyreadline3.py3k_compat import is_callable as is_callable
    from pyreadline3.py3k_compat import is_ironpython as is_ironpython
    from pyreadline3.unicode_helper import ensure_str as ensure_str
    from pyreadline3.unicode_helper import ensure_unicode as ensure_unicode
else:
    __getattr__, __dir__ = _moved_names(__name__, _MOVED)

# Everything moved: a star import still gives the names it gave before, each
# with its DeprecationWarning, until 4.0.
__all__ = [
    "BaseMode",
    "ReadlineError",
    "clipboard",
    "commonprefix",
    "ensure_str",
    "ensure_unicode",
    "history",
    "is_callable",
    "is_ironpython",
    "lineobj",
    "log",
    "make_key_press_from_key_description",
]
