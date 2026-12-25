"""Inserting a key as it is, instead of running its command."""

import pytest

from .conftest import Start


@pytest.mark.parametrize(
    ("key", "text"), [("a", "xa"), ("\x11", "x\x11"), ("\x01", "x\x01")]
)
def test_quoted_insert_inserts_the_next_key(start: Start, key: str, text: str) -> None:
    session = start(
        "import readline\n"
        'readline.parse_and_bind("Control-t: quoted-insert")\n'
        'line = input("ready> ")\n'
        'print("got", repr(line))\n'
    )
    session.wait_for("ready>")
    session.press("x\x14" + key + "\r")
    session.wait_for("got " + repr(text))
