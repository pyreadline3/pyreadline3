# *****************************************************************************
#       Copyright (C) 2003-2006 Gary Bishop.
#       Copyright (C) 2006-2020 Michael Graz. <mgraz@plan10.com>
#       Copyright (C) 2006-2020 Jorgen Stenarson. <jorgen.stenarson@bostream.nu>
#       Copyright (C) 2020 Bassem Girgis. <brgirgis@gmail.com>
#
#  Distributed under the terms of the BSD License.  The full license is in
#  the file COPYING, distributed as part of this software.
# *****************************************************************************

"""The external editor of the vi mode, run on the line (v in command mode)."""

from __future__ import annotations

import os
import re
import shutil
import subprocess

# The class is moved unchanged from pyreadline3.modes.vi, which is a legacy
# file, and keeps its exemptions here: pyproject.toml may not grow.
# ruff: noqa: D102, S602, UP031
import typing

if typing.TYPE_CHECKING:
    from typing import IO

__all__ = ["ViExternalEditor"]


class ViExternalEditor:  # noqa: D101, no docstring: __doc__ stays None
    def __init__(self, line: str | list[str]) -> None:
        if isinstance(line, type([])):
            line = "".join(line)
        file_tmp = self.get_tempfile()
        fp_tmp = self.file_open(file_tmp, "w")
        fp_tmp.write(line)  # type: ignore[arg-type]
        fp_tmp.close()
        self.run_editor(file_tmp)
        try:
            with self.file_open(file_tmp, "r") as fp_tmp:
                self.result = fp_tmp.read()
        except UnicodeDecodeError:  # an editor which saves in the code page
            with open(file_tmp, errors="replace") as fp_tmp:
                self.result = fp_tmp.read()
        # Most editors end the last line; the line of input has no end.
        self.result = self.result.removesuffix("\n")
        self.file_remove(file_tmp)

    def get_tempfile(self) -> str:
        import tempfile

        # mkstemp creates the file, so that no other program can take the
        # name between this call and the write.
        handle, filename = tempfile.mkstemp(prefix="readline-", suffix=".py")
        os.close(handle)
        return filename

    def file_open(self, filename: str, mode: str) -> IO[str]:
        # Reading, utf-8-sig drops the mark which some editors write at the start.
        return open(filename, mode, encoding="utf-8" if mode == "w" else "utf-8-sig")

    def file_remove(self, filename: str) -> None:
        os.remove(filename)

    def get_editor(self) -> str:
        try:
            return os.environ["EDITOR"]
        except KeyError:
            return "notepad"  # ouch

    def run_editor(self, filename: str) -> None:
        editor = self.get_editor()
        if shutil.which(editor):  # one program, not a program with arguments
            editor = self.quote(editor)
        self.run_command("%s %s" % (editor, self.quote(filename)))

    def quote(self, path: str) -> str:
        """Return the path in quotes if the shell would split it."""
        return path if re.fullmatch(r"[\w.:\\~-]+", path) else '"%s"' % path

    def run_command(self, command: str) -> None:
        # Unlike os.system, it keeps the quotes of a command which starts with one.
        subprocess.call(command, shell=True)
