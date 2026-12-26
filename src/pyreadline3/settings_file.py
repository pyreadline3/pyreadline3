# *****************************************************************************
#       Copyright (C) 2020 Bassem Girgis. <brgirgis@gmail.com>
#
#  Distributed under the terms of the BSD License.  The full license is in
#  the file COPYING, distributed as part of this software.
# *****************************************************************************

"""Where the settings file ``pyreadlineconfig.ini`` is."""

import contextlib
import os
import warnings

__all__ = ["settings_file"]


def settings_file() -> str:
    """Return the path of the settings file, or an empty text when there is none.

    ``PYREADLINERC`` names the file, and no other one is used then. Without it, the
    file is ``~/pyreadlinerc.py``, or ``~/pyreadlineconfig.ini`` as before 5.1.
    """
    named = os.environ.get("PYREADLINERC")
    if named:
        return _full_path(named)
    path = _full_path("~/pyreadlinerc.py")
    if os.path.isfile(path):
        return path
    path = _full_path("~/pyreadlineconfig.ini")
    if not os.path.isfile(path):
        return ""
    # An error when Python turns warnings into errors, but import readline goes on.
    with contextlib.suppress(DeprecationWarning):
        warnings.warn(
            "the settings file pyreadlineconfig.ini is deprecated and will not be "
            "read by pyreadline3 6.0: rename it to pyreadlinerc.py",
            DeprecationWarning,
            stacklevel=2,
        )
    return path


def _full_path(path: str) -> str:
    """Return the path with the home folder in it, or an empty text if it is relative.

    ``expanduser`` leaves the ``~`` in the path when the environment names no home
    folder, and can give one without a drive. Such a path depends on the current
    folder, which can belong to somebody else, and the file is run as Python code.
    """
    path = os.path.expanduser(path)
    drive, rest = os.path.splitdrive(path)
    return path if drive and rest.startswith(("/", "\\")) else ""
