"""Characters which are typed in the vi mode."""

import pytest

from pyreadline3.keysyms import KeyPress
from pyreadline3.modes import ViMode
from tests.modes.helpers import line_of, make_mode, press, type_text


@pytest.mark.parametrize("text", ["é", "straße", "日本語", "½²", "a\u00a0b", "😀"])
def test_the_insert_mode_takes_any_character(text: str) -> None:
    mode = make_mode(ViMode)
    type_text(mode, text)
    assert line_of(mode) == text
    assert mode.l_buffer.point == len(text)


def test_an_edit_with_such_a_character_can_be_repeated() -> None:
    mode = make_mode(ViMode)
    type_text(mode, "abc")
    press(mode, "Escape")
    type_text(mode, "0Ré")
    press(mode, "Escape")
    type_text(mode, "l.")
    assert line_of(mode) == "ééc"


@pytest.mark.parametrize("char", ["\0", "\x1a", "\x7f", "\x9b"])
def test_the_insert_mode_drops_control_characters(char: str) -> None:
    mode = make_mode(ViMode)
    mode.process_keyevent(KeyPress(char))
    assert line_of(mode) == ""
