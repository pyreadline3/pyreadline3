# *****************************************************************************
#       Copyright (C) 2020 Bassem Girgis. <brgirgis@gmail.com>
#
#  Distributed under the terms of the BSD License.  The full license is in
#  the file COPYING, distributed as part of this software.
# *****************************************************************************

"""Where the settings file ``pyreadlineconfig.ini`` is."""

import os

__all__ = ["settings_file"]


def settings_file() -> str:
    """Return the path of the settings file, or an empty text without a home folder.

    ``expanduser`` leaves the ``~`` in the path when the environment names no home
    folder, and can give one without a drive. Such a path depends on the current
    folder, which can belong to somebody else, and the file is run as Python code.
    """
    path = os.path.expanduser("~/pyreadlineconfig.ini")
    drive, rest = os.path.splitdrive(path)
    return path if drive and rest.startswith(("/", "\\")) else ""
