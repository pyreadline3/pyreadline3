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
        from . import console as _console
        from .console import *
        from .console import Console, install_readline
    except ImportError as x:
        raise ImportError(
            "Could not find a console implementation for local " "python version"
        ) from x

    # console.py declares __all__, so the star import above copies only its
    # interface. The package keeps every name the star import copied before,
    # such as those of ``from ctypes import *``; 4.0 drops them.
    globals().update(
        (name, value)
        for name, value in vars(_console).items()
        if not name.startswith("_")
    )

    __all__ = ["Console", "install_readline"]

    # Not the interface, but ``from pyreadline3.console import *`` gave them.
    _KEPT_FOR_STAR_IMPORT = [
        "AnsiState",
        "AnsiWriter",
        "BLACK",
        "ENABLE_MOUSE_INPUT",
        "ENABLE_PROCESSED_INPUT",
        "ENABLE_WINDOW_INPUT",
        "Event",
        "FARPROC",
        "FOCUS_EVENT",
        "GENERIC_READ",
        "GENERIC_WRITE",
        "HOOKFUNC23",
        "KEY_EVENT",
        "KeyPress",
        "LPCVOID",
        "LPDWORD",
        "LPVOID",
        "MENU_EVENT",
        "MOUSE_EVENT",
        "MOUSE_MOVED",
        "STD_INPUT_HANDLE",
        "STD_OUTPUT_HANDLE",
        "VK_CONTROL",
        "VK_MENU",
        "VK_SHIFT",
        "VkKeyScan",
        "WHITE",
        "WINDOW_BUFFER_SIZE_EVENT",
        "ansi",
        "ansi_state",
        "char_info",
        "char_union",
        "console",
        "console_cursor_info",
        "console_screen_buffer_info",
        "coord",
        "ensure_str",
        "ensure_unicode",
        "event",
        "focus_event_record",
        "func",
        "funcs",
        "getconsole",
        "hook_wrapper_23",
        "input_record",
        "input_union",
        "is_ironpython",
        "key_event_record",
        "key_modifiers",
        "log",
        "make_key_press",
        "menu_event_record",
        "mouse_event_record",
        "nolog",
        "readline_hook",
        "readline_ref",
        "small_rect",
        "split_block",
        "unicode_helper",
        "window_buffer_size_record",
    ]
    __all__ += _KEPT_FOR_STAR_IMPORT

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
