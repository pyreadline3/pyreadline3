"""Type checkers find the names which the package gives at run time.

``mypy`` checks this file: a name which it cannot see fails ``make check``.
"""

import pyreadline3
from pyreadline3 import (
    BaseReadline,
    GetSetError,
    Readline,
    ReadlineError,
    ensure_str,
    ensure_unicode,
    lineobj,
)
from pyreadline3.console import AnsiState, Console, KeyPress, getconsole, make_key_press


def test_the_names_are_those_of_the_package() -> None:
    assert issubclass(Readline, BaseReadline)
    assert issubclass(GetSetError, ReadlineError)
    assert pyreadline3.ensure_str is ensure_str
    assert pyreadline3.ensure_unicode is ensure_unicode
    assert pyreadline3.lineobj is lineobj
    assert pyreadline3.console.getconsole is getconsole
    assert pyreadline3.console.make_key_press is make_key_press
    assert {AnsiState.__name__, Console.__name__, KeyPress.__name__} == {
        "AnsiState",
        "Console",
        "KeyPress",
    }
