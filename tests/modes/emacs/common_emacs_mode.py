"""An Emacs mode with a mock console, which tests drive with key texts."""

# ruff: noqa: UP031
# The percent formatting is kept: the code is moved, not changed.

import pyreadline3.logger as logger
from pyreadline3.logger import log
from pyreadline3.modes.emacs_mode import EmacsMode

from ..common_event import keytext_to_keyinfo_and_event
from ..common_mock_console import MockConsole
from ..common_mock_readline import MockReadline

logger.sock_silent = True
logger.show_event = ["debug"]


class EmacsModeTest(EmacsMode):
    tested_commands = {}

    def __init__(self):
        super().__init__(MockReadline())  # type: ignore[arg-type]
        self.mock_console = MockConsole()
        self.init_editing_mode(None)
        self.lst_completions = []
        self.completer = self.mock_completer
        self.completer_delims = " "
        self.tabstop = 4
        self.mark_directories = False
        self.show_all_if_ambiguous = False

    def get_mock_console(self):
        return self.mock_console

    console = property(get_mock_console)

    def _set_line(self, text):
        self.l_buffer.set_line(text)

    def get_line(self):
        return self.l_buffer.get_line_text()

    line = property(get_line)

    def get_line_cursor(self):
        return self.l_buffer.point

    line_cursor = property(get_line_cursor)

    def input(self, keytext):
        if keytext[0:1] == '"' and keytext[-1:] == '"':
            lst_key = ['"%s"' % c for c in keytext[1:-1]]
        else:
            lst_key = [keytext]
        for key in lst_key:
            keyinfo, event = keytext_to_keyinfo_and_event(key)
            dispatch_func = self.key_dispatch.get(keyinfo.tuple(), self.self_insert)
            self.tested_commands[dispatch_func.__name__] = dispatch_func
            log("keydisp: %s %s" % (key, dispatch_func.__name__))
            dispatch_func(event)
            self.previous_func = dispatch_func

    def accept_line(self, e):
        if EmacsMode.accept_line(self, e):
            # simulate return
            # self.add_history (self.line)
            self.l_buffer.reset_line()

    def mock_completer(self, text, state):
        return self.lst_completions[state]
