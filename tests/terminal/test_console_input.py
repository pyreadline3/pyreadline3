"""The functions of ``Console`` which read events."""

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
