# -*- coding: utf-8 -*-
# *****************************************************************************
#       Copyright (C) 2003-2006 Gary Bishop.
#       Copyright (C) 2006-2020 Jorgen Stenarson. <jorgen.stenarson@bostream.nu>
#       Copyright (C) 2020 Bassem Girgis. <brgirgis@gmail.com>
#
#  Distributed under the terms of the BSD License.  The full license is in
#  the file COPYING, distributed as part of this software.
# *****************************************************************************


import os
import re
import sys
import time
import typing
from glob import glob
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

# Not the interface, but other projects import these names from the package.
# ``as`` tells type checkers that this is meant.
from .errors import GetSetError as GetSetError
from .errors import ReadlineError as ReadlineError
from .keysyms import (
    make_key_press_from_key_description as make_key_press_from_key_description,
)
from .lineeditor import lineobj as lineobj
from .logger import log as log
from .modes import editingmodes as editingmodes
from .py3k_compat import execfile as execfile
from .py3k_compat import is_callable as is_callable
from .py3k_compat import is_ironpython as is_ironpython
from .rlmain import BaseReadline as BaseReadline
from .rlmain import Readline as Readline
from .rlmain import default_prompt as default_prompt
from .unicode_helper import ensure_str as ensure_str
from .unicode_helper import ensure_unicode as ensure_unicode

__all__ = [
    "clipboard",
    "console",
    "lineeditor",
    "logger",
    "modes",
    "rlmain",
    "unicode_helper",
]


_S = system()

if _S.lower() != "windows":
    raise RuntimeError("pyreadline3 is for Windows only, not {}.".format(_S))

del system, _S

try:
    __version__ = version("pyreadline3")
except PackageNotFoundError:
    # package is not installed
    pass
