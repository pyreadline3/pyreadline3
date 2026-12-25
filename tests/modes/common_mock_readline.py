"""A stand-in for the readline object which a mode is given."""

from pyreadline3.lineeditor import ReadLineTextBuffer, TextLine, line_history


class MockReadline:
    def __init__(self):
        self.l_buffer = ReadLineTextBuffer("")
        self._history = line_history.LineHistory()

    def add_history(self, line):
        self._history.add_history(TextLine(line))

    def _print_prompt(self):
        pass

    def _bell(self):
        pass

    def insert_text(self, string):
        """Insert text into the command line."""
        self.l_buffer.insert_text(string)
