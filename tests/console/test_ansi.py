from typing import List, Optional, Tuple

import pytest

from pyreadline3.console import AnsiState, AnsiWriter
from pyreadline3.console.ansi_writer import (
    defaultstate,
    write_color,
    write_color_old,
)

BOLD = 0x0008
INVERSE = 0x4000
Chunks = List[Tuple[int, str]]


def colored(text: str) -> Tuple[int, Chunks]:
    count, chunks = write_color(text)
    return count, [(state.winattr, chunk) for state, chunk in chunks if chunk]


def test_plain_text_keeps_the_default_white_on_black() -> None:
    assert colored("plain") == (5, [(7, "plain")])


@pytest.mark.parametrize(
    ("escape", "attribute"),
    [
        ("31", 4),
        ("32", 2),
        ("33", 6),
        ("34", 1),
        ("35", 5),
        ("36", 3),
        ("37", 7),
        ("30", 0),
        ("1", 7 | BOLD),
        ("7", 7 | INVERSE),
        ("44", 7 | (1 << 4)),
        ("1;31", 4 | BOLD),
    ],
)
def test_escape_sets_the_windows_attribute(escape: str, attribute: int) -> None:
    assert colored(f"\x1b[{escape}mx") == (1, [(attribute, "x")])


@pytest.mark.parametrize(
    ("style", "extra"),
    [("0", 0), ("1", BOLD), ("0;7", INVERSE), ("1;7", BOLD | INVERSE)],
)
def test_a_line_of_all_colors(style: str, extra: int) -> None:
    names = ["red", "green", "yellow", "blue", "magenta", "cyan", "white"]
    text = "".join(f"\x1b[{style};{31 + n}m{name}" for n, name in enumerate(names))
    colors = [4, 2, 6, 1, 5, 3, 7]
    expected = [(color | extra, name) for color, name in zip(colors, names)]
    assert colored(text + "\x1b[0m") == (len("".join(names)), expected)


def test_reset_returns_to_the_default_state() -> None:
    assert colored("\x1b[31mred\x1b[0m!") == (4, [(4, "red"), (7, "!")])


def test_combined_reset_and_color_applies_the_color() -> None:
    assert colored("\x1b[0;31mred") == (3, [(4, "red")])


def test_normal_intensity_clears_bold() -> None:
    assert colored("\x1b[1;32mg\x1b[22mh") == (2, [(2 | BOLD, "g"), (2, "h")])


def test_default_foreground_and_background_restore_the_defaults() -> None:
    assert colored("\x1b[31;44ma\x1b[39;49mb") == (
        2,
        [(4 | (1 << 4), "a"), (7, "b")],
    )


def test_prompt_markers_around_escapes_are_dropped_from_the_text() -> None:
    assert colored("\x01\x1b[31m\x02x") == (1, [(4, "x")])


def test_unknown_escape_parts_are_ignored() -> None:
    assert colored("\x1b[4mx") == (1, [(7, "x")])


def test_count_omits_the_escape_sequences() -> None:
    count, _ = write_color("\x1b[1;31mab\x1b[0mc")
    assert count == 3


def test_parse_color_returns_one_attribute_per_chunk() -> None:
    count, attributes = AnsiWriter().parse_color("\x1b[31mr")
    assert (count, attributes[-1]) == (1, 4)


def test_writer_with_custom_default_state_resets_to_it() -> None:
    writer = AnsiWriter(AnsiState(color="cyan"))
    _, chunks = writer.write_color("\x1b[31mx\x1b[0my")
    assert [state.color for state, chunk in chunks if chunk] == ["red", "cyan"]


def test_start_attribute_can_be_given_as_a_number() -> None:
    _, chunks = write_color("x", 0x4F)
    assert chunks[0][0].winattr == 0x4F


def test_start_attribute_can_be_given_as_a_state() -> None:
    _, chunks = write_color("x", AnsiState(color="green"))
    assert chunks[0][0].color == "green"


@pytest.mark.xfail(
    strict=True,
    reason="a bare ESC[m does not reset the attributes",
)
def test_escape_without_parameters_resets_the_attributes() -> None:
    assert colored("\x1b[31ma\x1b[mb") == (2, [(4, "a"), (7, "b")])


@pytest.mark.xfail(
    strict=True,
    reason="AnsiWriter tests the module-level defaultstate instead of its "
    "argument, so a numeric default is never converted",
)
def test_writer_accepts_a_numeric_default_attribute() -> None:
    writer = AnsiWriter(0x4F)
    assert writer.write_color("x")[0] == 1


def test_state_converts_to_and_from_windows_attributes() -> None:
    state = AnsiState(True, True, "red", "blue", True)
    assert state.winattr == 0x409C
    other = AnsiState()
    other.winattr = 0x409C
    assert (other.bold, other.inverse, other.color) == (True, True, "red")
    assert (other.background, other.backgroundbold) == ("blue", True)


def test_state_copy_is_independent() -> None:
    state = AnsiState(color="red")
    clone = state.copy()
    clone.color = "green"
    assert state.color == "red"


def test_state_representation_shows_the_attribute_value() -> None:
    assert repr(AnsiState()).endswith("# 0x7")


def test_state_defaults_to_white_on_black() -> None:
    state = AnsiState()
    assert (state.bold, state.inverse, state.backgroundbold) == (False,) * 3
    assert (state.color, state.background) == ("white", "black")


def test_state_tables_map_names_to_windows_color_bits() -> None:
    assert AnsiState.trtable == {
        "black": 0,
        "red": 4,
        "green": 2,
        "yellow": 6,
        "blue": 1,
        "magenta": 5,
        "cyan": 3,
        "white": 7,
    }
    assert AnsiState.revtable == {v: k for k, v in AnsiState.trtable.items()}


def test_state_full_representation() -> None:
    assert repr(AnsiState(True, True, "red", "blue", True)) == (
        'AnsiState(bold=True,inverse=True,color=    "red",'
        'background=   "blue",backgroundbold=True)# 0x409c'
    )


def test_setting_winattr_ignores_bits_outside_the_known_ones() -> None:
    state = AnsiState()
    state.winattr = 0xFF | 0x0100
    assert state.winattr == 0xFF
    assert (state.color, state.background) == ("white", "white")


def test_state_copy_keeps_every_field_and_the_class() -> None:
    state = AnsiState(True, True, "red", "blue", True)
    clone = state.copy()
    assert type(clone) is AnsiState
    assert clone is not state
    assert repr(clone) == repr(state)


def test_module_default_state_is_white_on_black() -> None:
    assert type(defaultstate) is AnsiState
    assert defaultstate.winattr == 7


def test_writer_default_is_the_module_default_state() -> None:
    assert AnsiWriter().defaultstate is defaultstate


@pytest.mark.parametrize(
    ("text", "attr", "expected"),
    [
        ("plain", None, [("0xf", "plain")]),
        ("\x1b[1;31mab\x1b[0mc", None, [("0xc", "ab"), ("0x0", "c")]),
        ("\x1b[7;44mx", 0, [("0x4010", "x")]),
        ("\x1b[4mx", None, [("0xf", "x")]),
        ("", None, []),
    ],
)
def test_old_write_color_returns_hexadecimal_attributes(
    text: str, attr: Optional[int], expected: List[Tuple[str, str]]
) -> None:
    assert write_color_old(text, attr) == expected
