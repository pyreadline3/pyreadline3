"""Killed text, kept on the kill ring and yanked back with Ctrl+Y."""

from .conftest import Start

PROGRAM = 'import readline\nline = input("ready> ")\nprint("got", repr(line))\n'


def test_ctrl_k_then_ctrl_y_gives_the_line_back(start: Start) -> None:
    session = start(PROGRAM)
    session.wait_for("ready> ")
    session.press("foo bar\x1b[D\x1b[D\x1b[D\x1b[D")
    session.wait_until(lambda: session.cursor == (10, 0))
    session.press("\x0b")
    session.wait_until(lambda: session.screen[0] == "ready> foo")
    session.press("\x19\r")
    session.wait_for("got 'foo bar'")
    assert "Traceback" not in "\n".join(session.scrollback + session.screen)


def test_ctrl_w_then_ctrl_y_gives_the_word_back(start: Start) -> None:
    session = start(PROGRAM)
    session.wait_for("ready> ")
    session.press("foo bar\x17")
    session.wait_until(lambda: session.screen[0] == "ready> foo")
    session.press("\x19\r")
    session.wait_for("got 'foo bar'")


def test_ctrl_u_kills_the_line_before_the_cursor(start: Start) -> None:
    session = start(PROGRAM)
    session.wait_for("ready> ")
    session.press("foo bar\x15")
    session.wait_until(lambda: session.screen[0] == "ready>")
    session.press("\x1bu\x19\x14\r")
    session.wait_for("got 'foo bra'")
