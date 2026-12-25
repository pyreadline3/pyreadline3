"""A vi external editor which touches no file and runs no command."""

from io import StringIO

from pyreadline3.modes.vi_external_editor import ViExternalEditor


class ViExternalEditorTest(ViExternalEditor):
    def __init__(self, line):
        self.sio_write = StringIO()
        self.sio_read = StringIO("qwerty after")

        super().__init__(line)

    def get_tempfile(self):
        return "temp.py"

    def get_editor(self):
        return "vim.exe"

    def file_open(self, filename, mode):
        if mode == "w":
            return self.sio_write
        else:
            return self.sio_read

    def file_remove(self, filename):
        self.remove = filename

    def run_command(self, command):
        self.command = command
