"""Characters which take two places in UTF-16 or on the screen."""

import pytest

from .conftest import Start

PROMPT = """
import readline
readline.set_pre_input_hook(lambda: readline.insert_text("\U0001f600 line"))
input("\U0001f600\U0001f600 prompt: ")
"""

WRITE = """
from pyreadline3.console import Console
console = Console()
console.page()
console.pos(0, 2)
text = "\U0001f600\U0001f600 text"
count = console.{call}
console.pos(0, 5)
print("count", count)
"""


def test_the_prompt_and_the_line_are_shown_whole_after_an_emoji(start: Start) -> None:
    session = start(PROMPT)
    session.wait_for("line")
    [shown] = [line for line in session.screen if "prompt" in line]
    assert "prompt:" in shown


@pytest.mark.parametrize(
    ("call", "count"),
    [("write_color(text)", 7), ("write_plain(text)", 7), ("text(0, 2, text)", None)],
)
def test_no_character_after_an_emoji_is_dropped(
    start: Start, call: str, count: "int | None"
) -> None:
    session = start(WRITE.format(call=call))
    session.wait_for(f"count {count}")
    assert session.screen[2].endswith(" text")
