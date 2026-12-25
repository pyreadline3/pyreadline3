# *****************************************************************************
#     Copyright (C) 2006-2020 Jorgen Stenarson. <jorgen.stenarson@bostream.nu>
#     Copyright (C) 2020 Bassem Girgis. <brgirgis@gmail.com>
#
#  Distributed under the terms of the BSD License.  The full license is in
#  the file COPYING, distributed as part of this software.
# *****************************************************************************

import logging
import os

from .null_handler import NULLHandler

__all__ = ["LOGGER"]


def _log_level(value: str) -> int:
    """Return the level which a name or a number means, DEBUG for others."""
    if value.isdecimal():
        return int(value)
    level = logging.getLevelName(value.upper())
    return level if isinstance(level, int) else logging.DEBUG


_default_log_level = _log_level(os.environ.get("PYREADLINE_LOG", "DEBUG"))

LOGGER = logging.getLogger("PYREADLINE")
LOGGER.setLevel(_default_log_level)
LOGGER.propagate = False
LOGGER.addHandler(NULLHandler())
