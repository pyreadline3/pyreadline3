"""Functions of ``Console`` which ``input()`` does not use."""

from .conftest import Start

PEEK = """
import time
from pyreadline3.console import Console
console = Console()
while console.peek():
    console.get()
print("empty:", console.peek())
print("ready")
while not console.peek():
    time.sleep(0.01)
print("peeked:", repr(console.peek().char))
print("read:", repr(console.getkeypress().char))
"""


def test_peek_gives_the_next_event_and_leaves_it_in_the_queue(start: Start) -> None:
    session = start(PEEK)
    session.wait_for("ready")
    assert "empty: None" in session.screen
    session.press("a")
    session.wait_for("peeked: 'a'")
    session.wait_for("read: 'a'")


EVENTS = """
import time
from pyreadline3 import Readline
rl = Readline()
while rl.console.peek():
    rl.console.get()
print("empty:", rl.event_available())
print("ready")
while not rl.event_available():
    time.sleep(0.01)
print("typed:", rl.event_available())
while rl.console.peek():
    rl.console.get()
rl.mode.paste_line_buffer = ["a line"]
print("pasted:", rl.event_available())
"""


def test_event_available_tells_about_keys_and_pasted_lines(start: Start) -> None:
    session = start(EVENTS)
    session.wait_for("ready")
    assert "empty: False" in session.screen
    session.press("a")
    session.wait_for("typed: True")
    session.wait_for("pasted: True")


GETCHAR = """
from pyreadline3.console import Console
console = Console()
print("ready")
for _ in range(2):
    print("char:", repr(console.getchar()))
"""


def test_getchar_gives_the_character_or_the_name_of_the_key(start: Start) -> None:
    session = start(GETCHAR)
    session.wait_for("ready")
    session.press("a")
    session.wait_for("char: 'a'")
    session.press("\x1b[A")
    session.wait_for("char: 'up'")


WRITE_PLAIN = """
from pyreadline3.console import Console
console = Console()
console.write("\\r\\n")
count = console.write_plain("plain \\x1b[31m text", 0x0A)
console.write("\\r\\n")
print("count", count)
"""


def test_write_plain_writes_the_text_in_one_color(start: Start) -> None:
    session = start(WRITE_PLAIN)
    session.wait_for("count 16")
    line = next(n for n, text in enumerate(session.screen) if text.startswith("plain"))
    [(text, green), *_] = session.colors(line, 5)
    assert text == "plain"
    # Windows versions name the colors differently.
    assert green in ("brightgreen", "00ff00")
