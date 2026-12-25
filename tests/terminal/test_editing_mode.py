"""The choice of the editing mode with ``parse_and_bind`` in a real console."""

from .conftest import Start


def test_set_editing_mode_vi_makes_the_vi_keys_work(start: Start) -> None:
    session = start(
        "import readline\n"
        "readline.add_history('older')\n"
        "readline.parse_and_bind('set editing-mode vi')\n"
        "print(repr(input('> ')))\n"
    )
    session.wait_for("> ")
    session.press("\x1b[A")
    session.wait_for("> older")
    session.press("\x1b")
    session.wait_until(lambda: session.cursor == (6, 0))
    session.press("0x\r")
    session.wait_until(lambda: session.screen[1] != "")
    assert session.screen[:2] == ["> lder", "'lder'"]
