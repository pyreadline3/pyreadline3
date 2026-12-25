"""The memory which holds the text of the clipboard, without the clipboard."""

import ctypes
import sys
from collections.abc import Callable
from ctypes import wintypes
from typing import Any

import pytest

if sys.platform != "win32":
    pytest.skip("needs Windows", allow_module_level=True)

from pyreadline3.clipboard import win32_clipboard

kernel32 = ctypes.WinDLL("kernel32")
kernel32.GlobalFlags.argtypes = [wintypes.HGLOBAL]
kernel32.GlobalFree.argtypes = [wintypes.HGLOBAL]
GMEM_LOCKCOUNT = 0xFF


@pytest.fixture
def held(monkeypatch: pytest.MonkeyPatch) -> list[Any]:
    """Replace the clipboard of the user by a list of memory handles."""
    handles: list[Any] = []

    def set_data(_kind: int, handle: Any) -> Any:
        handles.append(handle)
        return handle

    def replace(name: str, function: Callable[..., Any]) -> None:
        monkeypatch.setattr(win32_clipboard, name, function)

    replace("OpenClipboard", lambda _window: 1)
    replace("EmptyClipboard", lambda: 1)
    replace("CloseClipboard", lambda: 1)
    replace("SetClipboardData", set_data)
    replace("GetClipboardData", lambda _kind: handles[-1])
    return handles


def test_copied_text_is_not_locked_and_is_read_back(held: list[Any]) -> None:
    win32_clipboard.set_clipboard_text("some text")
    assert kernel32.GlobalFlags(held[0]) & GMEM_LOCKCOUNT == 0
    assert win32_clipboard.get_clipboard_text() == "some text"
    assert kernel32.GlobalFlags(held[0]) & GMEM_LOCKCOUNT == 0
    kernel32.GlobalFree(held[0])


def test_text_without_an_end_is_read_up_to_the_end_of_its_memory(
    held: list[Any], monkeypatch: pytest.MonkeyPatch
) -> None:
    memory = ctypes.create_unicode_buffer("text and more")
    address = ctypes.addressof(memory)
    held.append(77)
    monkeypatch.setattr(win32_clipboard, "GlobalLock", lambda _handle: address)
    monkeypatch.setattr(win32_clipboard, "GlobalUnlock", lambda _handle: 1)
    monkeypatch.setattr(win32_clipboard, "GlobalSize", lambda _handle: 8, raising=False)
    assert win32_clipboard.get_clipboard_text() == "text"


def test_memory_which_cannot_be_locked_gives_no_text(
    held: list[Any], monkeypatch: pytest.MonkeyPatch
) -> None:
    held.append(77)
    monkeypatch.setattr(win32_clipboard, "GlobalLock", lambda _handle: None)
    assert win32_clipboard.get_clipboard_text() == ""
