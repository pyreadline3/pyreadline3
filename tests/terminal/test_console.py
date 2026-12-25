"""The Console class writes, moves the cursor and reads keys.

The demo at the end of ``console.py`` showed this before; now it is tested.
"""

from .conftest import Start

WRITE = """
import sys
from pyreadline3.console import Console
c = Console(0)
sys.stdout = c
c.page()
c.pos(5, 10)
c.write("hi there")
print(" printed")
c.pos(0, 12)
print("position", c.pos())
print("size", c.size())
sys.stdout = sys.__stdout__
input()
"""

COLORS = """
from pyreadline3.console import Console
c = Console(0)
c.page()
c.write_color("\\x1b[0;32mIn [\\x1b[1;31m1\\x1b[0;32m]:\\x1b[0mplain")
input()
"""

TITLE = """
from pyreadline3.console import Console
c = Console(0)
c.title("Testing the console")
print("title", c.title())
input()
"""

KEYS = """
from pyreadline3.console import Console
c = Console(0)
print("ready")
for _ in range(4):
    key = c.getkeypress().keyinfo
    print("key", key.control, key.meta, key.shift, repr(key.char), repr(key.key_name))
print("done")
"""


def test_text_goes_where_the_cursor_is(start: Start) -> None:
    session = start(WRITE)
    session.wait_for("size (80, 25)")
    assert session.screen[:10] == [""] * 10
    assert session.screen[10] == "     hi there printed"
    assert session.screen[12] == "position (0, 12)"
    assert session.screen[13] == "size (80, 25)"


def test_color_escapes_color_the_text(start: Start) -> None:
    session = start(COLORS)
    session.wait_for("In [1]:plain")
    # Windows versions name the colors differently, so compare them.
    runs = session.colors(0, 12)
    assert [text for text, _ in runs] == ["In [", "1", "]:", "plain"]
    green, red, again, plain = [color for _, color in runs]
    assert green == again
    assert len({green, red, plain}) == 3


def test_the_title_can_be_set_and_read(start: Start) -> None:
    session = start(TITLE)
    session.wait_for("title Testing the console")


def test_keys_are_read_with_their_modifiers(start: Start) -> None:
    session = start(KEYS)
    session.wait_for("ready")
    session.press("d")
    session.press("D")
    session.press("\x1b[A")
    session.press("\x01")
    session.wait_for("done")
    lines = session.screen
    first = lines.index("ready") + 1
    assert lines[first : first + 4] == [
        "key False False False 'd' ''",
        "key False False True 'D' ''",
        r"key False False False '\x00' 'up'",
        "key True False False 'A' ''",
    ]
