"""The motions of the vi mode, alone and after d, c or y."""

import pytest

from tests.modes.helpers import press, type_text

from .command_mode import command_mode, state


@pytest.mark.parametrize(
    ("keys", "expected"),
    [
        ("dFb", ("abcac", 4)),
        ("d2Fb", ("ac", 1)),
        ("dTb", ("abcabc", 5)),
        ("dTa", ("abcac", 4)),
        ("dFa", ("abcc", 3)),
        ("yFbP", ("abcabbc", 5)),
    ],
)
def test_a_backward_search_takes_the_text_up_to_its_character(
    keys: str, expected: "tuple[str, int]"
) -> None:
    mode = command_mode("abcabc", 5)
    type_text(mode, keys)
    assert state(mode) == expected


def test_change_back_to_a_character() -> None:
    mode = command_mode("abcabc", 5)
    type_text(mode, "cFbX")
    press(mode, "Escape")
    assert state(mode) == ("abcaXc", 4)


@pytest.mark.parametrize(
    ("keys", "start", "point"),
    [
        ("t.", 0, 2),
        ("t.l;", 0, 6),
        ("t.2;", 0, 6),
        ("t.;", 0, 2),
        ("t.ll,", 0, 4),
        ("T.", 10, 8),
        ("T.h;", 10, 4),
        ("T.hh,", 10, 6),
        ("f.t.;", 0, 6),
        ("f.;,", 0, 3),
    ],
)
def test_semicolon_and_comma_repeat_the_last_search(
    keys: str, start: int, point: int
) -> None:
    mode = command_mode("abc.def.ghi", start)
    type_text(mode, keys)
    assert mode.l_buffer.point == point


@pytest.mark.parametrize(
    ("keys", "start", "expected"),
    [
        ("f.0d;", 0, "def.ghi"),
        ("t.0d;", 0, ".def.ghi"),
        ("F.$d;", 10, "abc.defi"),
        ("T.$d;", 10, "abc.def.i"),
        ("F.0d,", 10, "def.ghi"),
        ("f.$d,", 0, "abc.defi"),
    ],
)
def test_semicolon_and_comma_delete_as_the_last_search_does(
    keys: str, start: int, expected: str
) -> None:
    mode = command_mode("abc.def.ghi", start)
    type_text(mode, keys)
    assert state(mode)[0] == expected
