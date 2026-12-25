# *****************************************************************************
#       Copyright (C) 2003-2006 Gary Bishop.
#       Copyright (C) 2006-2020 Jorgen Stenarson. <jorgen.stenarson@bostream.nu>
#       Copyright (C) 2020 Bassem Girgis. <brgirgis@gmail.com>
#
#  Distributed under the terms of the BSD License.  The full license is in
#  the file COPYING, distributed as part of this software.
# *****************************************************************************

"""The incremental search prompt of the Emacs mode (Control-r, Control-s)."""

from __future__ import annotations

# The class is moved unchanged from pyreadline3.modes.emacs, which is a legacy
# file, and keeps its exemptions here: pyproject.toml may not grow.
# ruff: noqa: D400, UP031
import typing

from ..errors import LeaveModeTryNext as _LeaveModeTryNext
from ..lineeditor import Point
from ..logger import log
from . import next_key

if typing.TYPE_CHECKING:
    from collections.abc import Callable
    from typing import Any

    from ..base_readline import BaseReadline
    from ..keysyms import KeyPress
    from ..lineeditor import ReadLineTextBuffer
    from ..lineeditor.line_history import LineHistory

__all__ = ["IncrementalSearchPromptMode"]


class IncrementalSearchPromptMode:  # noqa: D101, no docstring: __doc__ stays None
    # What the mode has which this class is a part of.
    _bell: Any
    _history: LineHistory
    forward_search_history: Callable[[KeyPress], None]
    key_dispatch: dict[tuple[bool, bool, bool, str], Callable[[Any], Any]]
    l_buffer: ReadLineTextBuffer
    previous_func: Callable[[Any], Any] | None
    process_keyevent_queue: list[Callable[[KeyPress], bool | None]]
    prompt: str | bytes
    # What it keeps while the prompt is open.
    subsearch_fun: Callable[[str], str]
    subsearch_old_cursor: int
    subsearch_old_line: str
    subsearch_old_point: int
    subsearch_oldprompt: str | bytes
    subsearch_query: str
    line: str
    reverse_search_history: Callable[[KeyPress], None]

    def __init__(self, rlobj: BaseReadline) -> None:
        pass

    def _process_incremental_search_keyevent(self, keyinfo: KeyPress) -> bool | None:  # type: ignore[return]
        log("_process_incremental_search_keyevent")
        keytuple = keyinfo.tuple()
        # dispatch_func = self.key_dispatch.get(keytuple, default)
        revtuples = []
        fwdtuples = []
        for ktuple, func in self.key_dispatch.items():
            if func == self.reverse_search_history:
                revtuples.append(ktuple)
            elif func == self.forward_search_history:
                fwdtuples.append(ktuple)

        log("IncrementalSearchPromptMode %s %s" % (keyinfo, keytuple))
        control_key = keyinfo.char.lower() if keyinfo.control else ""
        if keyinfo.key_name == "backspace":
            self.subsearch_query = self.subsearch_query[:-1]
            if len(self.subsearch_query) > 0:
                self._search_again()
            else:
                self._bell()
                self.line = self.subsearch_old_line  # nothing to search for
        elif keyinfo.key_name == "escape" or control_key == "j":
            self._leave_incremental_search()
            self.process_keyevent_queue = self.process_keyevent_queue[:-1]
            return False
        elif control_key == "g":
            self._bell()
            self._history.history_cursor = self.subsearch_old_cursor
            self.l_buffer.set_line(self.subsearch_old_line, self.subsearch_old_point)
            self._leave_incremental_search()
            self.process_keyevent_queue = self.process_keyevent_queue[:-1]
            return False
        elif keytuple in revtuples:
            self.subsearch_fun = self._history.reverse_search_history
            self.subsearch_prompt = "reverse-i-search%d`%s': "
            self._search_again()
        elif keytuple in fwdtuples:
            self.subsearch_fun = self._history.forward_search_history
            self.subsearch_prompt = "forward-i-search%d`%s': "
            self._search_again()
        elif next_key.typed_text(keyinfo):
            self.subsearch_query += next_key.typed_text(keyinfo)
            self._search_again()
        elif keytuple in self.key_dispatch:
            self._leave_incremental_search()
            raise _LeaveModeTryNext  # the key runs its command on the line found
        self.prompt = self.subsearch_prompt % (
            self._history.history_cursor,
            self.subsearch_query,
        )
        self.l_buffer.set_line(self.line)

    def _leave_incremental_search(self) -> None:
        """Go on editing the line which is shown, where undo can come back to."""
        self.prompt = self.subsearch_oldprompt
        self.l_buffer.push_undo()

    def _search_again(self) -> None:
        """Show the line found, or stay on the one which is shown."""
        found = self.subsearch_fun(self.subsearch_query)
        if self.subsearch_query in found:
            self.line = found
        else:
            self._bell()

    def _init_incremental_search(
        self, searchfun: Callable[[str], str], init_event: KeyPress
    ) -> None:
        """Initialize search prompt"""
        log("init_incremental_search")
        self.subsearch_query = ""
        self.subsearch_fun = searchfun
        self.subsearch_old_line = self.l_buffer.get_line_text()
        self.subsearch_old_point = self.l_buffer.point
        self.subsearch_old_cursor = self._history.history_cursor
        self._history.keep_typed_line(self.l_buffer)
        self.l_buffer.selection_mark = -1

        queue = self.process_keyevent_queue
        queue.append(self._process_incremental_search_keyevent)

        self.subsearch_oldprompt = self.prompt

        if (
            self.previous_func != self.reverse_search_history
            and self.previous_func != self.forward_search_history
        ):
            self.subsearch_query = self.l_buffer[0:Point].get_line_text()

        if self.subsearch_fun == self._history.reverse_search_history:
            self.subsearch_prompt = "reverse-i-search%d`%s': "
        else:
            self.subsearch_prompt = "forward-i-search%d`%s': "

        self.prompt = self.subsearch_prompt % (self._history.history_cursor, "")

        self.line = self.subsearch_old_line
        if self.subsearch_query:
            self._process_incremental_search_keyevent(init_event)
