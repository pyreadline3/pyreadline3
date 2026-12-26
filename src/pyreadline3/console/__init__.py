from .mock_console import MockConsole

try:
    from .ansi_state import AnsiState
    from .ansi_writer import AnsiWriter
    from .console import Console, install_readline
    from .event import Event
except ImportError as x:
    raise ImportError(
        "Could not find a console implementation for local " "python version"
    ) from x

# Not the interface, but other projects may import these names from here. ``as``
# tells type checkers that this is meant.
from .. import unicode_helper as unicode_helper
from ..keysyms import KeyPress as KeyPress
from ..keysyms import make_key_press as make_key_press
from ..unicode_helper import ensure_str as ensure_str
from ..unicode_helper import ensure_unicode as ensure_unicode

# The structures of the Windows console, which the package always exported.
from .char_info import CHAR_INFO
from .char_union import CHAR_UNION
from .console import BLACK as BLACK
from .console import ENABLE_MOUSE_INPUT as ENABLE_MOUSE_INPUT
from .console import ENABLE_PROCESSED_INPUT as ENABLE_PROCESSED_INPUT
from .console import ENABLE_WINDOW_INPUT as ENABLE_WINDOW_INPUT
from .console import FARPROC as FARPROC
from .console import GENERIC_READ as GENERIC_READ
from .console import GENERIC_WRITE as GENERIC_WRITE
from .console import HOOKFUNC23 as HOOKFUNC23
from .console import STD_INPUT_HANDLE as STD_INPUT_HANDLE
from .console import STD_OUTPUT_HANDLE as STD_OUTPUT_HANDLE
from .console import VK_CONTROL as VK_CONTROL
from .console import VK_MENU as VK_MENU
from .console import VK_SHIFT as VK_SHIFT
from .console import WHITE as WHITE
from .console import VkKeyScan as VkKeyScan
from .console import funcs as funcs
from .console import getconsole as getconsole
from .console import hook_wrapper_23 as hook_wrapper_23
from .console import nolog as log  # noqa: F401, this one writes nothing
from .console import nolog as nolog
from .console import split_block as split_block
from .console_cursor_info import CONSOLE_CURSOR_INFO
from .console_event import FOCUS_EVENT as FOCUS_EVENT
from .console_event import KEY_EVENT as KEY_EVENT
from .console_event import MENU_EVENT as MENU_EVENT
from .console_event import MOUSE_EVENT as MOUSE_EVENT
from .console_event import MOUSE_MOVED as MOUSE_MOVED
from .console_event import WINDOW_BUFFER_SIZE_EVENT as WINDOW_BUFFER_SIZE_EVENT
from .console_event import ConsoleEvent as ConsoleEvent
from .console_screen_buffer_info import (
    CONSOLE_SCREEN_BUFFER_INFO as CONSOLE_SCREEN_BUFFER_INFO,
)
from .coord import COORD
from .focus_event_record import FOCUS_EVENT_RECORD
from .input_record import INPUT_RECORD
from .input_union import INPUT_UNION
from .key_event_record import KEY_EVENT_RECORD
from .key_filter import key_modifiers as key_modifiers
from .menu_event_record import MENU_EVENT_RECORD
from .mouse_event_record import MOUSE_EVENT_RECORD
from .small_rect import SMALL_RECT
from .window_buffer_size_record import (
    WINDOW_BUFFER_SIZE_RECORD as WINDOW_BUFFER_SIZE_RECORD,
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

