"""The ctypes structures moved out of the console module look as before."""

import ctypes
import importlib
import pickle
import warnings
from typing import Any

import pytest

from pyreadline3.console import console

OLD = "pyreadline3.console.console"

# The structures and the modules which define them now.
STRUCTURES = {
    "COORD": "coord",
    "SMALL_RECT": "small_rect",
    "CONSOLE_SCREEN_BUFFER_INFO": "console_screen_buffer_info",
    "CHAR_UNION": "char_union",
    "CHAR_INFO": "char_info",
    "KEY_EVENT_RECORD": "key_event_record",
    "MOUSE_EVENT_RECORD": "mouse_event_record",
    "WINDOW_BUFFER_SIZE_RECORD": "window_buffer_size_record",
    "MENU_EVENT_RECORD": "menu_event_record",
    "FOCUS_EVENT_RECORD": "focus_event_record",
    "INPUT_UNION": "input_union",
    "INPUT_RECORD": "input_record",
    "CONSOLE_CURSOR_INFO": "console_cursor_info",
}


def moved(name: str) -> Any:
    """Return a structure from its new module, which does not warn."""
    return getattr(
        importlib.import_module(f"pyreadline3.console.{STRUCTURES[name]}"), name
    )


@pytest.mark.parametrize("name", sorted(STRUCTURES))
def test_structures_name_their_module(name: str) -> None:
    cls = moved(name)
    module = f"pyreadline3.console.{STRUCTURES[name]}"
    assert cls.__module__ == module
    assert cls.__qualname__ == name
    assert repr(cls) == f"<class '{module}.{name}'>"
    assert cls.__doc__ is None


@pytest.mark.parametrize("name", sorted(STRUCTURES))
def test_structures_are_the_same_in_both_modules(name: str) -> None:
    new = importlib.import_module(f"pyreadline3.console.{STRUCTURES[name]}")
    with pytest.warns(DeprecationWarning, match=f"console.{name} is deprecated"):
        assert getattr(new, name) is getattr(console, name)


@pytest.mark.parametrize("name", sorted(STRUCTURES))
def test_fields_use_the_structures_of_the_package(name: str) -> None:
    for _, kind in moved(name)._fields_:
        if kind.__name__ in STRUCTURES:
            assert moved(kind.__name__) is kind


def test_structures_survive_pickling() -> None:
    record = moved("INPUT_RECORD")()
    record.EventType = console.KEY_EVENT
    record.Event.KeyEvent.wVirtualKeyCode = 0x41
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        copy = pickle.loads(pickle.dumps(record))
    assert type(copy) is moved("INPUT_RECORD")
    assert bytes(copy) == bytes(record)
    assert ctypes.sizeof(copy) == ctypes.sizeof(moved("INPUT_RECORD"))


def test_event_and_console_stay_in_the_console_module() -> None:
    assert console.event.__module__ == OLD
    assert console.Console.__module__ == OLD
