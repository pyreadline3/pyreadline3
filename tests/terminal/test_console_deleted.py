"""A ``Console`` object which goes away leaves the console as it was."""

from .conftest import Start

SECOND = """
from pyreadline3.console import Console
console = Console()
second = Console()
del second
print("still here", flush=True)
console.write("size {}\\r\\n".format(console.size()))
"""


def test_a_deleted_console_leaves_the_console_to_the_program(start: Start) -> None:
    session = start(SECOND)
    session.wait_for("still here")
    session.wait_for("size (80, 25)")


REPLACED = """
import readline
from pyreadline3.console import Console
readline.rl.console = Console()
print("got", input("ready> "))
"""


def test_the_console_of_readline_can_be_replaced(start: Start) -> None:
    session = start(REPLACED)
    session.wait_for("ready>")
    session.press("a\x1b[D" + "b\r")
    session.wait_for("got ba")


BUFFER = """
import time
from pyreadline3.console import Console
print("the old screen", flush=True)
other = Console(1)
other.write("the new screen")
other.getkeypress()
del other
print("deleted", flush=True)
time.sleep(60)
"""


def test_a_deleted_console_with_its_own_buffer_shows_the_old_one(start: Start) -> None:
    session = start(BUFFER)
    session.wait_for("the new screen")
    session.press("\r")
    session.wait_for("deleted")
    session.wait_for("the old screen")
    assert not any("the new screen" in line for line in session.screen)
