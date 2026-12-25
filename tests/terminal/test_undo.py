"""Undo with Ctrl+Z."""

from .conftest import Start


def test_undo_does_not_bring_back_the_line_before(start: Start) -> None:
    session = start(
        "import readline\n"
        'input("first> ")\n'
        'line = input("ready> ")\n'
        'print("got", repr(line))\n'
    )
    session.wait_for("first> ")
    session.press("secret\r")
    session.wait_for("ready> ")
    session.press("x\x1ay\r")
    session.wait_for("got 'y'")
