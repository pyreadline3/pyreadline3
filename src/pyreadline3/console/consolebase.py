# *****************************************************************************
#       Copyright (C) 2006-2020 Jorgen Stenarson. <jorgen.stenarson@bostream.nu>
#       Copyright (C) 2020 Bassem Girgis. <brgirgis@gmail.com>
#
#  Distributed under the terms of the BSD License.  The full license is in
#  the file COPYING, distributed as part of this software.
# *****************************************************************************

"""The old place of ``pyreadline3.console.baseconsole``, until 4.0.

Every name of the module moved; importing one from here gives the same object,
with a ``DeprecationWarning``.
"""

import typing

from pyreadline3._moved import moved_names as _moved_names

_MOVED = {
    "baseconsole": "pyreadline3.console.baseconsole",
}

if typing.TYPE_CHECKING:
    from pyreadline3.console.baseconsole import baseconsole as baseconsole
else:
    __getattr__, __dir__ = _moved_names(__name__, _MOVED)

# Every name moved, and a deprecated name is never in __all__.
__all__: "list[str]" = []
