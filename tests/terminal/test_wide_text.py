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


SCROLL = """
from pyreadline3.console import Console
console = Console()
console.page()
for line in range(24):
    console.pos(0, line)
    console.write(f"line {{line}}")
console.pos(0, 24)
scrolled = console.write_scrolling({text})
console.pos(0, 0)
import ctypes
buffer, read = ctypes.create_unicode_buffer(8), ctypes.c_ulong()
ctypes.windll.kernel32.ReadConsoleOutputCharacterW(
    ctypes.c_void_p(console.hout), buffer, 7, 0, ctypes.byref(read)
)
console.page()
print("scrolled", scrolled, "and the top is", buffer.value)
"""


@pytest.mark.parametrize(
    ("text", "lines"),
    [
        ("'x' * 79", 0),
        ("'x' * 81", 1),
        ("'x' * 200", 2),
        ("'\\u4e2d' * 39", 0),
        ("'\\u4e2d' * 60", 1),
        ("'x' * 79 + '\\u4e2d'", 1),
        ("'\\u20ac' * 70", 0),
        ("'\\U0001f600' * 60", 1),
        ("'\\x1b[31m' + '\\u4e2d' * 60 + '\\x1b[0m'", 1),
        ("'a\\nb\\n'", 2),
        ("'ab\\rc\\x08d'", 0),
    ],
)
def test_write_scrolling_gives_the_lines_which_scrolled(
    start: Start, text: str, lines: int
) -> None:
    session = start(SCROLL.format(text=text))
    session.wait_for(f"scrolled {lines} and the top is line {lines}")


LINE = """
import readline
readline.add_history("\u4e2d" * 90 + "abc")
print("\\n" * 30)
line = input("ready> ")
print("got", ascii(line))
"""


def test_a_wide_line_from_the_history_keeps_the_prompt(start: Start) -> None:
    session = start(LINE)
    session.wait_for("ready>")
    session.press("\x1b[A")
    session.wait_for("abc")
    session.press("def")
    session.wait_for("abcdef")
    shown = [line for line in session.screen + session.scrollback if "ready>" in line]
    assert len(shown) == 1
