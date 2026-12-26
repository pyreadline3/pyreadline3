"""Commands which change what the next key does."""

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


def test_prefix_meta_makes_the_next_key_a_meta_key(start: Start) -> None:
    session = start(
        "import readline\n"
        'readline.parse_and_bind("Control-t: prefix-meta")\n'
        'line = input("ready> ")\n'
        'print("got", repr(line))\n'
    )
    session.wait_for("ready>")
    session.press("foo bar\x01\x14d\r")
    session.wait_for("got ' bar'")
