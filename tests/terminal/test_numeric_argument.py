"""A count for the next command, typed with Alt and a digit."""

from .conftest import Start


def test_enter_and_the_arrow_keys_end_the_count(start: Start) -> None:
    session = start(
        "import readline\n"
        'first = input("first> ")\n'
        'second = input("ready> ")\n'
        'print("got", repr(first), repr(second))\n'
    )
    session.wait_for("first> ")
    session.press("abcd\x1b2")
    session.wait_for("(arg: 2)")
    session.press("\x1b[Dx\x1b3")
    session.wait_for("(arg: 3)")
    session.press("\r")
    session.wait_for("ready> ")
    session.press("y\r")
    session.wait_for("got 'abxcd' 'y'")
