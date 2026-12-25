"""Stand-ins and key helpers shared by the unit tests of the editing modes."""

from types import SimpleNamespace
from typing import Any, Optional, Type, TypeVar
from unittest import mock

from pyreadline3.keysyms import KeyPress, make_key_press_from_key_description
from pyreadline3.modes.base_mode import BaseMode

ModeT = TypeVar("ModeT", bound=BaseMode)


#: The character the console reports together with some named keys.
_NAMED_KEY_CHARS = {
    "escape": "\x1b",
    "backspace": "\x08",
    "tab": "\t",
    "return": "\r",
    "space": " ",
}


def key_event(description: str) -> KeyPress:
    """Build the key press the console reports for a key description."""
    keyinfo = make_key_press_from_key_description(description)
    char = _NAMED_KEY_CHARS.get(keyinfo.key_name, keyinfo.char)
    return KeyPress(
        char=char,
        shift=keyinfo.shift,
        control=keyinfo.control,
        meta=keyinfo.meta,
        key_name=keyinfo.key_name,
    )


def make_rlobj(width: int = 80, height: int = 25) -> Any:
    """Return a stand-in for the Readline object which a mode talks to."""
    console = mock.MagicMock()
    console.size.return_value = (width, height)
    return SimpleNamespace(
        console=console,
        _bell=mock.MagicMock(),
        _print_prompt=mock.MagicMock(),
        _update_line=mock.MagicMock(),
        _clear_after=mock.MagicMock(),
        _update_prompt_pos=mock.MagicMock(),
        bell_style="none",
        ctrl_c_tap_time_interval=0.3,
        allow_ctrl_c=False,
        prompt_begin_pos=(0, 0),
        prompt_end_pos=(0, 4),
    )


def make_mode(cls: Type[ModeT], text: str = "") -> ModeT:
    """Create a mode of the given class with its default key bindings."""
    mode = cls(make_rlobj())
    mode.init_editing_mode(None)
    if text:
        mode.l_buffer.insert_text(text)
    return mode


def press(mode: BaseMode, *keys: str) -> Optional[bool]:
    """Send key descriptions such as "Control-a" to the mode."""
    result: Optional[bool] = None
    for key in keys:
        result = mode.process_keyevent(key_event(key))
    return result


def type_text(mode: BaseMode, text: str) -> None:
    """Type each character of text as a plain key press."""
    for char in text:
        description = "space" if char == " " else char
        mode.process_keyevent(key_event(description))


def line_of(mode: BaseMode) -> str:
    return str(mode.l_buffer.get_line_text())
