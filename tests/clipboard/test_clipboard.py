import ctypes
import importlib
import sys
from typing import Any

import pytest

from pyreadline3 import clipboard
from pyreadline3.clipboard import api, no_clipboard

# The package attribute of this name is the function, not the module.
convert_module = importlib.import_module(
    "pyreadline3.clipboard.get_clipboard_text_and_convert"
)
get_text_and_convert = clipboard.get_clipboard_text_and_convert


@pytest.fixture
def no_real_clipboard(monkeypatch: pytest.MonkeyPatch) -> None:
    """Keep the tests away from the clipboard of the user."""
    monkeypatch.setattr(no_clipboard, "GLOBAL_CLIPBOARD_BUFFER", "")
    monkeypatch.setattr(api, "get_clipboard_text", no_clipboard.get_clipboard_text)
    monkeypatch.setattr(api, "set_clipboard_text", no_clipboard.set_clipboard_text)


def with_text(monkeypatch: pytest.MonkeyPatch, text: str) -> None:
    monkeypatch.setattr(convert_module, "get_clipboard_text", lambda: text)


def test_package_exports_the_public_functions() -> None:
    assert set(clipboard.__all__) == {
        "set_clipboard_text",
        "get_clipboard_text_and_convert",
    }


def test_fallback_clipboard_keeps_text_in_memory(no_real_clipboard: None) -> None:
    no_clipboard.set_clipboard_text("hello")
    assert no_clipboard.get_clipboard_text() == "hello"


def test_fallback_clipboard_starts_empty(no_real_clipboard: None) -> None:
    assert no_clipboard.get_clipboard_text() == ""


def test_empty_clipboard_converts_to_empty_text(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    with_text(monkeypatch, "")
    assert get_text_and_convert(True) == ""


def test_text_is_returned_unchanged_without_list_conversion(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    with_text(monkeypatch, "1\t2\r\n3\t4")
    assert get_text_and_convert() == "1\t2\r\n3\t4"


def test_text_without_tabs_is_never_converted(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    with_text(monkeypatch, "1 2 3")
    assert get_text_and_convert(True) == "1 2 3"


def test_numeric_table_converts_to_array_of_numbers(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    with_text(monkeypatch, "1\t2.5\r\n3\t4\r\n")
    assert get_text_and_convert(True) == "array([[1,2.5],[3,4]])"


def test_table_with_text_converts_to_a_list_of_lists(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    with_text(monkeypatch, "1\tab\r\n3\t4")
    assert get_text_and_convert(True) == "[[1,'ab'],[3,4]]"


def test_spaces_in_the_texts_of_a_table_are_kept(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    with_text(monkeypatch, "1\tNew York\r\n2\t a  b ")
    assert get_text_and_convert(True) == "[[1,'New York'],[2,' a  b ']]"


def test_lines_of_a_table_can_end_with_a_newline_only(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    with_text(monkeypatch, "1\t2\n3\t4\n")
    assert get_text_and_convert(True) == "array([[1,2],[3,4]])"


def test_complex_numbers_are_recognised_as_numbers(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    with_text(monkeypatch, "1+2j\t3")
    assert get_text_and_convert(True) == "array([[(1+2j),3]])"


def test_api_exports_the_getter_and_setter() -> None:
    assert api.__all__ == ["get_clipboard_text", "set_clipboard_text"]


windows_only = pytest.mark.skipif(sys.platform != "win32", reason="needs Windows")


@pytest.fixture
def win32(monkeypatch: pytest.MonkeyPatch) -> Any:
    """Replace every win32 function of the module with a recording fake."""
    module = pytest.importorskip("pyreadline3.clipboard.win32_clipboard")
    calls: list[tuple[str, Any]] = []
    memory = ctypes.create_unicode_buffer(256)

    def record(name: str, result: Any = 1) -> Any:
        def fake(*args: Any) -> Any:
            calls.append((name, args))
            return result

        return fake

    def copy(dest: Any, source: Any, size: Any) -> None:
        calls.append(("copy", source.value))

    monkeypatch.setattr(module, "OpenClipboard", record("open"))
    monkeypatch.setattr(module, "EmptyClipboard", record("empty"))
    monkeypatch.setattr(module, "SetClipboardData", record("set"))
    monkeypatch.setattr(module, "CloseClipboard", record("close"))
    monkeypatch.setattr(module, "GlobalAlloc", record("alloc", 77))
    monkeypatch.setattr(module, "GlobalUnlock", record("unlock"))
    monkeypatch.setattr(module, "GlobalLock", record("lock", ctypes.addressof(memory)))
    size = ctypes.sizeof(memory)
    monkeypatch.setattr(module, "GlobalSize", record("size", size))
    monkeypatch.setattr(module, "_strncpy", copy)
    monkeypatch.setattr(module, "GetClipboardData", record("get", 77))
    module.calls = calls
    module.memory = memory
    return module


@windows_only
def test_win32_set_text_copies_unicode_and_hands_memory_to_clipboard(
    win32: Any,
) -> None:
    win32.set_clipboard_text("héllo")
    names = [name for name, _ in win32.calls]
    assert names == ["alloc", "lock", "copy", "unlock", "open", "empty", "set", "close"]
    assert ("copy", "héllo") in win32.calls
    assert win32.calls[names.index("set")][1] == (13, 77)


@windows_only
def test_win32_set_text_decodes_bytes(win32: Any) -> None:
    win32.set_clipboard_text(b"abc")
    assert ("copy", "abc") in win32.calls


@windows_only
def test_win32_set_text_skips_the_clipboard_when_it_cannot_be_opened(
    win32: Any, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(win32, "OpenClipboard", lambda handle: 0)
    win32.set_clipboard_text("x")
    assert "set" not in [name for name, _ in win32.calls]


@windows_only
def test_win32_get_text_reads_unicode_text(win32: Any) -> None:
    win32.memory.value = "from clipboard"
    assert win32.get_clipboard_text() == "from clipboard"
    assert [name for name, _ in win32.calls][-1] == "close"


@windows_only
def test_win32_get_text_is_empty_without_clipboard_data(
    win32: Any, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(win32, "GetClipboardData", lambda fmt: None)
    assert win32.get_clipboard_text() == ""


@windows_only
def test_win32_get_text_is_empty_when_clipboard_is_busy(
    win32: Any, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(win32, "OpenClipboard", lambda handle: 0)
    assert win32.get_clipboard_text() == ""
