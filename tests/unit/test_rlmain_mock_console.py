"""The stand-in console which a BaseReadline has until a real one is set."""

from typing import Any

import pytest

from pyreadline3 import rlmain
from tests.unit.rlmain_support import make_readline


def test_a_new_base_readline_has_a_mock_console(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    readline: Any = make_readline(monkeypatch)
    assert type(readline.console) is rlmain.MockConsole


def test_setting_an_attribute_of_the_mock_console_raises() -> None:
    console = rlmain.MockConsole()
    with pytest.raises(rlmain.MockConsoleError) as raised:
        console.size = 1
    assert raised.value.args == ("Should not try to get attributes from MockConsole",)
    assert not hasattr(console, "size")


def test_the_mock_console_cursor_does_nothing() -> None:
    console = rlmain.MockConsole()
    assert console.cursor() is None
    assert console.cursor(size=100) is None


def test_mock_console_error_is_an_exception() -> None:
    assert rlmain.MockConsoleError.__mro__ == (
        rlmain.MockConsoleError,
        Exception,
        BaseException,
        object,
    )
    assert rlmain.MockConsole.__mro__ == (rlmain.MockConsole, object)
    assert rlmain.MockConsoleError.__doc__ is None
    assert rlmain.MockConsole.__doc__ is not None
    assert rlmain.MockConsole.__doc__.startswith("object used during refactoring.")
