"""The stand-in console which a BaseReadline has until a real one is set."""

from typing import Any

import pytest

from pyreadline3.console import MockConsole
from pyreadline3.errors import MockConsoleError
from tests.rlmain.rlmain_support import make_readline


def test_a_new_base_readline_has_a_mock_console(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    readline: Any = make_readline(monkeypatch)
    assert type(readline.console) is MockConsole


def test_setting_an_attribute_of_the_mock_console_raises() -> None:
    console = MockConsole()
    with pytest.raises(MockConsoleError) as raised:
        console.size = 1
    assert raised.value.args == ("Should not try to get attributes from MockConsole",)
    assert not hasattr(console, "size")


def test_the_mock_console_cursor_does_nothing() -> None:
    console = MockConsole()
    assert console.cursor() is None  # type: ignore[func-returns-value]
    assert console.cursor(size=100) is None  # type: ignore[func-returns-value]


def test_mock_console_error_is_an_exception() -> None:
    assert MockConsoleError.__mro__ == (
        MockConsoleError,
        Exception,
        BaseException,
        object,
    )
    assert MockConsole.__mro__ == (MockConsole, object)
    assert MockConsoleError.__doc__ is None
    assert MockConsole.__doc__ is not None
    assert MockConsole.__doc__.startswith("object used during refactoring.")
