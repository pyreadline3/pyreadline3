from ..py3k_compat import is_ironpython
from .mock_console import MockConsole as MockConsole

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

    # The structures of the Windows console, which the package always exported.
    from .char_info import CHAR_INFO as CHAR_INFO
    from .char_union import CHAR_UNION as CHAR_UNION
    from .console_cursor_info import CONSOLE_CURSOR_INFO as CONSOLE_CURSOR_INFO
    from .console_screen_buffer_info import (
        CONSOLE_SCREEN_BUFFER_INFO as CONSOLE_SCREEN_BUFFER_INFO,
    )
    from .coord import COORD as COORD
    from .focus_event_record import FOCUS_EVENT_RECORD as FOCUS_EVENT_RECORD
    from .input_record import INPUT_RECORD as INPUT_RECORD
    from .input_union import INPUT_UNION as INPUT_UNION
    from .key_event_record import KEY_EVENT_RECORD as KEY_EVENT_RECORD
    from .menu_event_record import MENU_EVENT_RECORD as MENU_EVENT_RECORD
    from .mouse_event_record import MOUSE_EVENT_RECORD as MOUSE_EVENT_RECORD
    from .small_rect import SMALL_RECT as SMALL_RECT
    from .window_buffer_size_record import (
        WINDOW_BUFFER_SIZE_RECORD as WINDOW_BUFFER_SIZE_RECORD,
    )
