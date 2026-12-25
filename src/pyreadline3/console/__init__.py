from ..py3k_compat import is_ironpython
from .mock_console import MockConsole

if is_ironpython:
    try:
        from .ironpython_console import *
    except ImportError as x:
        raise ImportError(
            "Could not find a console implementation for local " "ironpython version"
        ) from x
else:
    try:
        # as: other projects import these from here, type checkers see them.
        from ..keysyms import KeyPress as KeyPress
        from ..keysyms import make_key_press as make_key_press
        from . import console as _console
        from .ansi_state import AnsiState
        from .ansi_writer import AnsiWriter
        from .console import *
        from .console import Console, install_readline
        from .console import getconsole as getconsole
        from .event import Event
    except ImportError as x:
        raise ImportError(
            "Could not find a console implementation for local " "python version"
        ) from x

    # The structures of the Windows console, which the package always exported.
    from .char_info import CHAR_INFO
    from .char_union import CHAR_UNION
    from .console_cursor_info import CONSOLE_CURSOR_INFO
    from .console_screen_buffer_info import (
        CONSOLE_SCREEN_BUFFER_INFO as CONSOLE_SCREEN_BUFFER_INFO,
    )
    from .coord import COORD
    from .focus_event_record import FOCUS_EVENT_RECORD
    from .input_record import INPUT_RECORD
    from .input_union import INPUT_UNION
    from .key_event_record import KEY_EVENT_RECORD
    from .menu_event_record import MENU_EVENT_RECORD
    from .mouse_event_record import MOUSE_EVENT_RECORD
    from .small_rect import SMALL_RECT
    from .window_buffer_size_record import (
        WINDOW_BUFFER_SIZE_RECORD as WINDOW_BUFFER_SIZE_RECORD,
    )

    # console.py declares __all__, so the star import above copies only its
    # interface. The package keeps every other name of it as an attribute, such
    # as those of ``from ctypes import *``.
    globals().update(
        (name, value)
        for name, value in vars(_console).items()
        if not name.startswith("_")
    )

    __all__ = [
        "AnsiState",
        "AnsiWriter",
        "CHAR_INFO",
        "CHAR_UNION",
        "CONSOLE_CURSOR_INFO",
        "CONSOLE_SCREEN_BUFFER_INFO",
        "COORD",
        "Console",
        "Event",
        "FOCUS_EVENT_RECORD",
        "INPUT_RECORD",
        "INPUT_UNION",
        "KEY_EVENT_RECORD",
        "MENU_EVENT_RECORD",
        "MOUSE_EVENT_RECORD",
        "MockConsole",
        "SMALL_RECT",
        "WINDOW_BUFFER_SIZE_RECORD",
        "install_readline",
    ]

