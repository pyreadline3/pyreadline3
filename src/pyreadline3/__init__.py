# -*- coding: utf-8 -*-
# *****************************************************************************
#       Copyright (C) 2003-2006 Gary Bishop.
#       Copyright (C) 2006-2020 Jorgen Stenarson. <jorgen.stenarson@bostream.nu>
#       Copyright (C) 2020 Bassem Girgis. <brgirgis@gmail.com>
#
#  Distributed under the terms of the BSD License.  The full license is in
#  the file COPYING, distributed as part of this software.
# *****************************************************************************


import typing
from importlib.metadata import PackageNotFoundError, version
from platform import system

from . import (
    clipboard,
    console,
    lineeditor,
    logger,
    modes,
    rlmain,
    unicode_helper,
)
from ._moved import moved_names as _moved_names
from .rlmain import *

# The star import copies no name which rlmain serves with a warning.
_MOVED = {
    "MockConsole": "pyreadline3.mock_console",
    "MockConsoleError": "pyreadline3.errors",
}

if typing.TYPE_CHECKING:
    from .errors import MockConsoleError as MockConsoleError
    from .mock_console import MockConsole as MockConsole
else:
    __getattr__, __dir__ = _moved_names(__name__, _MOVED)

_S = system()

if _S.lower() != "windows":
    raise RuntimeError("pyreadline3 is for Windows only, not {}.".format(_S))

del system, _S

try:
    __version__ = version("pyreadline3")
except PackageNotFoundError:
    # package is not installed
    pass
