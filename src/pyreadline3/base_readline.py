# *****************************************************************************
#       Copyright (C) 2003-2006 Gary Bishop.
#       Copyright (C) 2006-2020 Jorgen Stenarson. <jorgen.stenarson@bostream.nu>
#       Copyright (C) 2020 Bassem Girgis. <brgirgis@gmail.com>
#
#  Distributed under the terms of the BSD License.  The full license is in
#  the file COPYING, distributed as part of this software.
# *****************************************************************************

"""The state of ``readline`` and its functions, without a console."""

from __future__ import annotations

import os
import re
import sys
import traceback
import typing

import pyreadline3

from . import logger
from .console import MockConsole
from .keysyms import make_key_press_from_key_description
from .lineeditor import TextLine
from .logger import log
from .modes import editingmodes, mode_name
from .py3k_compat import execfile, is_callable
from .settings_file import settings_file
from .unicode_helper import ensure_str as ensure_str
from .unicode_helper import ensure_unicode

if typing.TYPE_CHECKING:
    from ._types import Any, Callable, Completer, Filename, Hook, KeyPress

__all__ = ["BaseReadline"]


class BaseReadline:
    def __init__(self) -> None:
        self.allow_ctrl_c = False
        self.ctrl_c_tap_time_interval = 0.3
        self.debug = False
        self.bell_style = "none"
        self.mark = -1
        self.command_color: int | None = None
        self.prompt_color: int | None = None
        self.console: Any = MockConsole()  # Readline has a real console
        self.prompt_begin_pos = (0, 0)  # Readline sets it with each prompt
        self._readline_from_keyboard_poll: Callable[[], bool | None]  # of Readline
        self.disable_readline = False
        # this code needs to follow l_buffer and history creation
        self.editingmodes = [mode(self) for mode in editingmodes]
        for mode in self.editingmodes:
            mode.init_editing_mode(None)
        self.mode = self.editingmodes[0]
        self.read_inputrc()
        log("\n".join(self.mode.rl_settings_to_string()))
        self.callback: Callable[[str], object] | None = None

    def parse_and_bind(self, string: str) -> None:
        """Parse and execute single line of a readline init file."""
        try:
            log('parse_and_bind("%s")' % string)
            if string.startswith("#"):
                return
            if string.startswith("set"):
                m = re.compile(r"set\s+([-a-zA-Z0-9]+)\s+(.+)\s*$").match(string)
                if m:
                    var_name = m.group(1)
                    val = m.group(2)
                    try:
                        setattr(self.mode, var_name.replace("-", "_"), val)
                    except AttributeError:
                        log('unknown var="%s" val="%s"' % (var_name, val))
                else:
                    log('bad set "%s"' % string)
                return
            m = re.compile(r"\s*(\S+)\s*:\s*([-a-zA-Z]+)\s*$").match(string)
            if m:
                key = m.group(1)
                func_name = m.group(2)
                py_name = func_name.replace("-", "_")
                try:
                    func = getattr(self.mode, py_name)
                except AttributeError:
                    log('unknown func key="%s" func="%s"' % (key, func_name))
                    if self.debug:
                        print(
                            "pyreadline3 parse_and_bind error, unknown "
                            'function to bind: "%s"' % func_name
                        )
                    return
                self.mode._bind_key(key, func)
        except BaseException:
            log("error")
            raise

    def _set_prompt(self, prompt: str | bytes) -> None:
        self.mode.prompt = prompt

    def _get_prompt(self) -> str | bytes:
        return self.mode.prompt

    prompt = property(_get_prompt, _set_prompt)

    def get_line_buffer(self) -> str:
        """Return the current contents of the line buffer."""
        return self.mode.l_buffer.get_line_text()

    def insert_text(self, string: str) -> None:
        """Insert text into the command line."""
        self.mode.insert_text(string)

    def read_init_file(self, filename: str | None = None) -> None:
        """Parse a readline initialization file. The default filename is the last filename used."""
        log('read_init_file("%s")' % filename)

    # History file book keeping methods (non-bindable)

    def add_history(self, line: str | bytes | TextLine) -> None:
        """Append a line to the history buffer, as if it was the last line typed."""
        self.mode._history.add_history(line)

    def get_current_history_length(self) -> int:
        """Return the number of lines currently in the history.
        (This is different from get_history_length(), which returns
        the maximum number of lines that will be written to a history file.)"""
        return self.mode._history.get_current_history_length()

    def get_history_length(self) -> int:
        """Return the desired length of the history file.

        Negative values imply unlimited history file size."""
        return self.mode._history.get_history_length()

    def set_history_length(self, length: int) -> None:
        """Set the number of lines to save in the history file.

        write_history_file() uses this value to truncate the history file
        when saving. Negative values imply unlimited history file size.
        """
        self.mode._history.set_history_length(length)

    def get_history_item(self, index: int) -> str:
        """Return the current contents of history item at index."""
        return self.mode._history.get_history_item(index)

    def clear_history(self) -> None:
        """Clear readline history"""
        self.mode._history.clear_history()

    def read_history_file(self, filename: Filename | None = None) -> None:
        """Load a readline history file. The default filename is ~/.history."""
        if filename is None:
            filename = self.mode._history.history_filename
        log("read_history_file from %s" % ensure_unicode(filename))  # type: ignore[arg-type]
        self.mode._history.read_history_file(filename)

    def write_history_file(self, filename: Filename | None = None) -> None:
        """Save a readline history file. The default filename is ~/.history."""
        self.mode._history.write_history_file(filename)

    # Completer functions

    def set_completer(self, function: Completer | None = None) -> None:
        """Set or remove the completer function.

        If function is specified, it will be used as the new completer
        function; if omitted or None, any completer function already
        installed is removed. The completer function is called as
        function(text, state), for state in 0, 1, 2, ..., until it returns a
        non-string value. It should return the next possible completion
        starting with text.
        """
        log("set_completer")
        self.mode.completer = function

    def get_completer(self) -> Completer | None:
        """Get the completer function."""
        log("get_completer")
        return self.mode.completer

    def get_begidx(self) -> int:
        """Get the beginning index of the readline tab-completion scope."""
        return self.mode.begidx

    def get_endidx(self) -> int:
        """Get the ending index of the readline tab-completion scope."""
        return self.mode.endidx

    def set_completer_delims(self, string: str) -> None:
        """Set the readline word delimiters for tab-completion."""
        self.mode.completer_delims = string

    def get_completer_delims(self) -> str:
        """Get the readline word delimiters for tab-completion."""
        return self.mode.completer_delims

    def set_startup_hook(self, function: Hook | None = None) -> None:
        """Set or remove the startup_hook function.

        If function is specified, it will be used as the new startup_hook
        function; if omitted or None, any hook function already installed is
        removed. The startup_hook function is called with no arguments just
        before readline prints the first prompt.

        """
        self.mode.startup_hook = function

    def set_pre_input_hook(self, function: Hook | None = None) -> None:
        """Set or remove the pre_input_hook function.

        If function is specified, it will be used as the new pre_input_hook
        function; if omitted or None, any hook function already installed is
        removed. The pre_input_hook function is called with no arguments
        after the first prompt has been printed and just before readline
        starts reading input characters.

        """
        self.mode.pre_input_hook = function

    # Functions that are not relevant for all Readlines but should at least
    # have a NOP

    def _bell(self) -> None:
        pass

    # Standard call, not available for all implementations

    def readline(self, prompt: str | bytes = "") -> str:
        raise NotImplementedError

    # Callback interface
    def process_keyevent(self, keyinfo: KeyPress) -> bool | None:
        return self.mode.process_keyevent(keyinfo)

    def readline_setup(self, prompt: str | bytes = "") -> None:
        return self.mode.readline_setup(prompt)

    def keyboard_poll(self) -> bool | None:
        return self._readline_from_keyboard_poll()

    def callback_handler_install(
        self, prompt: str | bytes, callback: Callable[[str], object]
    ) -> None:
        """bool readline_callback_handler_install ( string prompt, callback callback)
        Initializes the readline callback interface and terminal, prints the prompt and returns immediately
        """
        self.callback = callback
        self.readline_setup(prompt)

    def callback_handler_remove(self) -> None:
        """Removes a previously installed callback handler and restores terminal settings"""
        self.callback = None

    def callback_read_char(self) -> None:
        """Reads a character and informs the readline callback interface when a line is received"""
        if self.keyboard_poll():
            line = self.get_line_buffer() + "\n"
            # however there is another newline added by
            # self.mode.readline_setup(prompt) which is called by callback_handler_install
            # this differs from GNU readline
            self.add_history(self.mode.l_buffer)
            self.callback(line)  # type: ignore[misc]

    def read_inputrc(
        self,
        inputrcpath: str | bytes = settings_file(),
    ) -> None:
        modes = dict([(x.mode, x) for x in self.editingmodes])
        mode = self.editingmodes[0].mode

        def setmode(name: str) -> None:
            self.mode = modes[mode_name.present_mode_name(name)]

        def bind_key(key: str, name: str | Callable[..., Any]) -> None:
            import types

            if is_callable(name):
                modes[mode]._bind_key(key, types.MethodType(name, modes[mode]))  # type: ignore[arg-type]
            elif hasattr(modes[mode], name):  # type: ignore[arg-type]
                modes[mode]._bind_key(key, getattr(modes[mode], name))  # type: ignore[arg-type]
            else:
                print("Trying to bind unknown command '%s' to key '%s'" % (name, key))

        def un_bind_key(key: str) -> None:
            keyinfo = make_key_press_from_key_description(key).tuple()
            if keyinfo in modes[mode].key_dispatch:
                del modes[mode].key_dispatch[keyinfo]

        def bind_exit_key(key: str) -> None:
            modes[mode]._bind_exit_key(key)

        def un_bind_exit_key(key: str) -> None:
            keyinfo = make_key_press_from_key_description(key).tuple()
            if keyinfo in modes[mode].exit_dispatch:
                del modes[mode].exit_dispatch[keyinfo]

        def setkill_ring_to_clipboard(killring: bool) -> None:
            from .lineeditor import lineobj as _lineobj

            _lineobj.kill_ring_to_clipboard = killring

        def sethistoryfilename(filename: str) -> None:
            self.mode._history.history_filename = os.fsencode(
                os.path.expanduser(filename)
            )

        def setbellstyle(mode: str) -> None:
            self.bell_style = mode

        def disable_readline(mode: bool) -> None:
            self.disable_readline = mode

        def sethistorylength(length: int) -> None:
            self.mode._history.history_length = int(length)

        def allow_ctrl_c(mode: bool) -> None:
            log("allow_ctrl_c:%s:%s" % (self.allow_ctrl_c, mode))
            self.allow_ctrl_c = mode

        def setbellstyle(mode: str) -> None:  # type: ignore[no-redef]
            self.bell_style = mode

        def show_all_if_ambiguous(mode: str) -> None:
            self.mode.show_all_if_ambiguous = mode

        def ctrl_c_tap_time_interval(mode: float) -> None:
            self.ctrl_c_tap_time_interval = mode

        def mark_directories(mode: str) -> None:
            self.mode.mark_directories = mode

        def completer_delims(delims: str) -> None:
            self.mode.completer_delims = delims

        def complete_filesystem(delims: str) -> None:
            self.mode.complete_filesystem = delims.lower()

        def enable_ipython_paste_for_paths(boolean: bool) -> None:
            self.mode.enable_ipython_paste_for_paths = boolean

        def debug_output(on: str, filename: str = "pyreadline_debug_log.txt") -> None:
            if on in ["on", "on_nologfile"]:
                self.debug = True
            if on == "on":
                logger.start_file_log(filename)
                logger.start_socket_log()
                logger.log("STARTING LOG")
            elif on == "on_nologfile":
                logger.start_socket_log()
                logger.log("STARTING LOG")
            else:
                logger.log("STOPING LOG")
                logger.stop_file_log()
                logger.stop_socket_log()

        _color_trtable = {
            "black": 0,
            "darkred": 4,
            "darkgreen": 2,
            "darkyellow": 6,
            "darkblue": 1,
            "darkmagenta": 5,
            "darkcyan": 3,
            "gray": 7,
            "red": 4 + 8,
            "green": 2 + 8,
            "yellow": 6 + 8,
            "blue": 1 + 8,
            "magenta": 5 + 8,
            "cyan": 3 + 8,
            "white": 7 + 8,
        }

        def set_prompt_color(color: str) -> None:
            self.prompt_color = _color_trtable.get(color.lower(), 7)

        def set_input_color(color: str) -> None:
            self.command_color = _color_trtable.get(color.lower(), 7)

        loc = {
            "version": pyreadline3.__version__,
            "mode": mode,
            "modes": modes,
            "set_mode": setmode,
            "bind_key": bind_key,
            "disable_readline": disable_readline,
            "bind_exit_key": bind_exit_key,
            "un_bind_key": un_bind_key,
            "un_bind_exit_key": un_bind_exit_key,
            "bell_style": setbellstyle,
            "mark_directories": mark_directories,
            "show_all_if_ambiguous": show_all_if_ambiguous,
            "completer_delims": completer_delims,
            "complete_filesystem": complete_filesystem,
            "debug_output": debug_output,
            "history_filename": sethistoryfilename,
            "history_length": sethistorylength,
            "set_prompt_color": set_prompt_color,
            "set_input_color": set_input_color,
            "allow_ctrl_c": allow_ctrl_c,
            "ctrl_c_tap_time_interval": ctrl_c_tap_time_interval,
            "kill_ring_to_clipboard": setkill_ring_to_clipboard,
            "enable_ipython_paste_for_paths": enable_ipython_paste_for_paths,
        }
        if os.path.isfile(inputrcpath):
            try:
                execfile(inputrcpath, loc, loc)  # type: ignore[arg-type]
            except Exception as x:
                path = os.fsdecode(inputrcpath)
                tb = traceback.extract_tb(x.__traceback__)
                lines = [frame.lineno for frame in tb if frame.filename == path]
                lineno = (lines[-1] if lines else getattr(x, "lineno", None)) or "?"
                error = "%s: %s" % (type(x).__name__, x)
                path = os.path.normpath(path)
                print("%s: line %s: %s" % (path, lineno, error), file=sys.stderr)

    def redisplay(self) -> None:
        pass
