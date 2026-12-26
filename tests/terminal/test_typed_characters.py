"""Characters which no key of the keyboard has."""

import pytest

from .conftest import Start

INPUT = """
import readline
line = input("ready> ")
print("got", ascii(line))
"""

QUOTED = """
import readline
readline.parse_and_bind("Control-t: quoted-insert")
line = input("ready> ")
print("got", ascii(line))
"""


@pytest.mark.parametrize("character", ["\u20ac", "\u2192", "\xe9", "\u4e2d"])
def test_a_character_without_a_key_is_inserted(start: Start, character: str) -> None:
    session = start(INPUT)
    session.wait_for("ready>")
    session.press(f"a{character}b")
    session.wait_for(f"ready> a{character}")
    session.press("\r")
    session.wait_for("got " + ascii(f"a{character}b"))


def test_a_character_without_a_key_is_one_key(start: Start) -> None:
    session = start(QUOTED)
    session.wait_for("ready>")
    session.press("\x14\u20ac\x01b\r")
    session.wait_for("got " + ascii("b\u20ac"))


def raw(code: int, char: str, down: bool, state: int) -> str:
    """Return one key event as Windows Terminal sends it."""
    return f"\x1b[{code};0;{ord(char)};{int(down)};{state};1_"


def test_the_digits_of_alt_and_a_code_are_no_keys(start: Start) -> None:
    session = start(QUOTED)
    session.wait_for("ready>")
    session.press("\x14" + raw(0x12, "\0", True, 2))
    for digit in "0128":
        code = 0x60 + int(digit)
        session.press(raw(code, "\0", True, 2) + raw(code, "\0", False, 2))
    session.press(raw(0x12, "\u20ac", False, 0) + "\x01b\r")
    session.wait_for("got " + ascii("b\u20ac"))


@pytest.mark.parametrize("character", ["\U0001f600", "\U00020000"])
def test_a_character_of_two_halves_is_inserted_whole(
    start: Start, character: str
) -> None:
    session = start(INPUT)
    session.wait_for("ready>")
    session.press(f"a{character}b\r")
    session.wait_for("got " + ascii(f"a{character}b"))


def test_a_first_half_alone_is_dropped(start: Start) -> None:
    session = start(INPUT)
    session.wait_for("ready>")
    session.press(raw(0, "\ud83d", True, 0) + "ab\r")
    session.wait_for("got 'ab'")
