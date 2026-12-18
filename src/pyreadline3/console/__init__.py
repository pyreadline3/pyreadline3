import typing

from pyreadline3._moved import moved_names as _moved_names
from pyreadline3.py3k_compat import is_ironpython

if is_ironpython:
    try:
        from .ironpython_console import *
    except ImportError as x:
        raise ImportError(
            "Could not find a console implementation for local " "ironpython version"
        ) from x
else:
    try:
        from .console import *
    except ImportError as x:
        raise ImportError(
            "Could not find a console implementation for local " "python version"
        ) from x

    # The star import copies no name which console serves with a warning.
    _MOVED = {
        "COORD": "pyreadline3.console.coord",
        "SMALL_RECT": "pyreadline3.console.small_rect",
        "CONSOLE_SCREEN_BUFFER_INFO": "pyreadline3.console.console_screen_buffer_info",
        "CHAR_UNION": "pyreadline3.console.char_union",
        "CHAR_INFO": "pyreadline3.console.char_info",
        "KEY_EVENT_RECORD": "pyreadline3.console.key_event_record",
        "MOUSE_EVENT_RECORD": "pyreadline3.console.mouse_event_record",
        "WINDOW_BUFFER_SIZE_RECORD": "pyreadline3.console.window_buffer_size_record",
        "MENU_EVENT_RECORD": "pyreadline3.console.menu_event_record",
        "FOCUS_EVENT_RECORD": "pyreadline3.console.focus_event_record",
        "INPUT_UNION": "pyreadline3.console.input_union",
        "INPUT_RECORD": "pyreadline3.console.input_record",
        "CONSOLE_CURSOR_INFO": "pyreadline3.console.console_cursor_info",
    }

    if not typing.TYPE_CHECKING:
        __getattr__, __dir__ = _moved_names(__name__, _MOVED)
