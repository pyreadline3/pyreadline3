"""The ctypes structures of the Windows console keep their memory layout.

Windows reads and writes these structures, so their size, the offset of each
field and the type of each field must match the Windows headers.
"""

import ctypes
from typing import Any, List, Tuple

import pytest

import pyreadline3.console
from pyreadline3.console import INPUT_RECORD, console

# For each structure: its size, then each field with its offset and type. A
# type is a name of ctypes, or of another structure of the console module.
LAYOUTS = {
    "COORD": (4, [("X", 0, "c_short"), ("Y", 2, "c_short")]),
    "SMALL_RECT": (
        8,
        [
            ("Left", 0, "c_short"),
            ("Top", 2, "c_short"),
            ("Right", 4, "c_short"),
            ("Bottom", 6, "c_short"),
        ],
    ),
    "CONSOLE_SCREEN_BUFFER_INFO": (
        22,
        [
            ("dwSize", 0, "COORD"),
            ("dwCursorPosition", 4, "COORD"),
            ("wAttributes", 8, "c_short"),
            ("srWindow", 10, "SMALL_RECT"),
            ("dwMaximumWindowSize", 18, "COORD"),
        ],
    ),
    "CHAR_UNION": (2, [("UnicodeChar", 0, "c_wchar"), ("AsciiChar", 0, "c_char")]),
    "CHAR_INFO": (4, [("Char", 0, "CHAR_UNION"), ("Attributes", 2, "c_short")]),
    "KEY_EVENT_RECORD": (
        16,
        [
            ("bKeyDown", 0, "c_byte"),
            ("pad2", 1, "c_byte"),
            ("pad1", 2, "c_short"),
            ("wRepeatCount", 4, "c_short"),
            ("wVirtualKeyCode", 6, "c_short"),
            ("wVirtualScanCode", 8, "c_short"),
            ("uChar", 10, "CHAR_UNION"),
            ("dwControlKeyState", 12, "c_int"),
        ],
    ),
    "MOUSE_EVENT_RECORD": (
        16,
        [
            ("dwMousePosition", 0, "COORD"),
            ("dwButtonState", 4, "c_int"),
            ("dwControlKeyState", 8, "c_int"),
            ("dwEventFlags", 12, "c_int"),
        ],
    ),
    "WINDOW_BUFFER_SIZE_RECORD": (4, [("dwSize", 0, "COORD")]),
    "MENU_EVENT_RECORD": (4, [("dwCommandId", 0, "c_uint")]),
    "FOCUS_EVENT_RECORD": (1, [("bSetFocus", 0, "c_byte")]),
    "INPUT_UNION": (
        16,
        [
            ("KeyEvent", 0, "KEY_EVENT_RECORD"),
            ("MouseEvent", 0, "MOUSE_EVENT_RECORD"),
            ("WindowBufferSizeEvent", 0, "WINDOW_BUFFER_SIZE_RECORD"),
            ("MenuEvent", 0, "MENU_EVENT_RECORD"),
            ("FocusEvent", 0, "FOCUS_EVENT_RECORD"),
        ],
    ),
    "INPUT_RECORD": (20, [("EventType", 0, "c_short"), ("Event", 4, "INPUT_UNION")]),
    "CONSOLE_CURSOR_INFO": (8, [("dwSize", 0, "c_int"), ("bVisible", 4, "c_byte")]),
}

UNIONS = {"CHAR_UNION", "INPUT_UNION"}


def structure(name: str) -> Any:
    """Return a structure from the package, which exports it without a warning."""
    return getattr(pyreadline3.console, name)


def field_type(name: str) -> object:
    """Return the type which a name of LAYOUTS stands for."""
    if name.startswith("c_"):
        return getattr(ctypes, name)
    return structure(name)


@pytest.mark.parametrize("name", sorted(LAYOUTS))
def test_structure_layout_is_kept(name: str) -> None:
    size, fields = LAYOUTS[name]
    cls = structure(name)
    assert ctypes.sizeof(cls) == size
    found: List[Tuple[str, int, object]] = [
        (field, getattr(cls, field).offset, kind) for field, kind in cls._fields_
    ]
    assert found == [
        (field, offset, field_type(kind)) for field, offset, kind in fields
    ]


@pytest.mark.parametrize("name", sorted(LAYOUTS))
def test_structure_base_class_is_kept(name: str) -> None:
    cls = structure(name)
    base = ctypes.Union if name in UNIONS else ctypes.Structure
    assert cls.__mro__[1] is base


@pytest.mark.parametrize("name", sorted(LAYOUTS))
def test_package_exports_the_structures(name: str) -> None:
    assert getattr(pyreadline3.console, name) is structure(name)


@pytest.mark.parametrize("name", sorted(LAYOUTS))
def test_console_module_serves_the_structures_with_a_warning(name: str) -> None:
    # The warning says to import from the package, which exports them.
    message = f"{name} is deprecated.*import it from pyreadline3.console$"
    with pytest.warns(DeprecationWarning, match=message):
        assert getattr(console, name) is structure(name)


@pytest.mark.parametrize("name", ["Console", "event"])
def test_package_exports_the_console_classes(name: str) -> None:
    # getattr: mypy takes the package for the IronPython console.
    assert getattr(pyreadline3.console, name) is getattr(console, name)


def test_an_input_record_reads_a_key_event() -> None:
    record = INPUT_RECORD()
    record.EventType = console.KEY_EVENT
    record.Event.KeyEvent.bKeyDown = 1
    record.Event.KeyEvent.uChar.UnicodeChar = "a"
    record.Event.KeyEvent.wVirtualKeyCode = 0x41
    raw = bytes(record)
    assert raw[0:2] == b"\x01\x00"
    assert raw[4] == 1
    assert raw[14:16] == b"a\x00"
    assert raw[10:12] == b"\x41\x00"
