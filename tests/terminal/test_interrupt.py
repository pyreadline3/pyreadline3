"""Ctrl+C while a line is typed, and the line after it."""

import pytest

from .conftest import Start


@pytest.mark.parametrize(
    ("keys", "shown"),
    [
        ("\x12one", "`one': one"),
        ("\x1bpone", "ready> :one"),
        ("\x1b3", "(arg: 3)"),
        ("\x1b[A\x1b[A", "ready> one"),
    ],
    ids=["incremental search", "search", "argument", "history"],
)
def test_the_line_after_ctrl_c_starts_afresh(
    start: Start, keys: str, shown: str
) -> None:
    session = start(
        "import readline\n"
        'readline.add_history("one")\n'
        'readline.add_history("two")\n'
        "try:\n"
        '    input("ready> ")\n'
        "except KeyboardInterrupt:\n"
        '    line = input("again> ")\n'
        '    print("got", repr(line))\n'
    )
    session.wait_for("ready> ")
    session.press(keys)
    session.wait_for(shown)
    session.press("\x03")
    session.wait_for("again> ")
    session.press("x")
    session.wait_for("again> x")
    session.press("\x7f\x1b[A\r")
    session.wait_for("got 'two'")
