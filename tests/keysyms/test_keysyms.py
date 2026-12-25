import pytest

from pyreadline3.keysyms import (
    KeyPress,
    keysyms,
    make_key_press,
    make_key_press_from_key_description,
    make_key_symbol,
)
from pyreadline3.keysyms.constant_values import VALID_KEYS
from pyreadline3.keysyms.win32_constants import CODE_TO_SYM_MAP, VK_LEFT, VK_RETURN

KeyTuple = tuple[bool, bool, bool, str]


def described(description: str) -> KeyTuple:
    return make_key_press_from_key_description(description).tuple()


@pytest.mark.parametrize(
    ("description", "expected"),
    [
        ("a", (False, False, False, "a")),
        ("A", (False, False, False, "A")),
        ("Control-a", (True, False, False, "A")),
        ("ctrl-a", (True, False, False, "A")),
        ("\\C-a", (True, False, False, "A")),
        ('"\\C-r"', (True, False, False, "R")),
        ("\\M-a", (False, True, False, "A")),
        ("Meta-x", (False, True, False, "X")),
        ("Alt-f", (False, True, False, "F")),
        ("Alt-<", (False, True, False, "<")),
        ("control-Meta-a", (True, True, False, "A")),
        ("Control-Shift-v", (True, False, True, "V")),
        ("Shift-Right", (False, False, True, "right")),
        ("Control-BackSpace", (True, False, False, "backspace")),
        ("Escape", (False, False, False, "escape")),
        ("Return", (False, False, False, "return")),
        ("space", (False, False, False, "space")),
        ("Shift-space", (False, False, True, "space")),
        ("tab", (False, False, False, "tab")),
        ("F5", (False, False, False, "f5")),
        ("numpad1", (False, False, False, "numpad1")),
        ("Control-_", (True, False, False, "_")),
        ('"a"', (False, False, False, "a")),
        ("\\e[a", (False, False, False, "up")),
        ("\\e[b", (False, False, False, "down")),
        ("del", (False, False, False, "delete")),
    ],
)
def test_key_description_is_parsed(description: str, expected: KeyTuple) -> None:
    assert described(description) == expected


@pytest.mark.parametrize("description", ["bogus", "ab", '"ab"', " a", "Control-bogus"])
def test_invalid_key_description_raises_index_error(description: str) -> None:
    with pytest.raises(IndexError, match="Not a valid key"):
        described(description)


@pytest.mark.parametrize(
    ("sequence", "name"),
    [("\\e[A", "up"), ("\\e[B", "down"), ('"\\e[C"', "right"), ("\\e[D", "left")],
)
def test_capital_arrow_escape_sequence_is_the_arrow_key(
    sequence: str, name: str
) -> None:
    assert described(sequence) == (False, False, False, name)


@pytest.mark.parametrize(
    ("description", "expected"),
    [
        ("ESC", (False, False, False, "escape")),
        ("RET", (False, False, False, "return")),
        ("Enter", (False, False, False, "return")),
        ("SPC", (False, False, False, "space")),
        ("DEL", (False, False, False, "delete")),
        ("Control-Rubout", (True, False, False, "backspace")),
        ("Meta-Enter", (False, True, False, "return")),
    ],
)
def test_the_key_names_of_gnu_readline_are_known(
    description: str, expected: KeyTuple
) -> None:
    assert described(description) == expected


def test_a_pressed_key_has_a_name_which_can_be_bound() -> None:
    for name in CODE_TO_SYM_MAP.values():
        assert name in VALID_KEYS


def test_key_press_with_a_modifier_uppercases_the_character() -> None:
    key = KeyPress("a", control=True)
    assert (key.char, key.control, key.meta, key.shift) == ("A", True, False, False)


def test_key_press_compares_by_value() -> None:
    assert KeyPress("a", control=True) == KeyPress("A", control=True)
    assert KeyPress("a") != KeyPress("b")
    assert KeyPress("a") != "a"


def test_key_press_with_a_name_reports_the_name() -> None:
    key = KeyPress(key_name="left", shift=True)
    assert key.tuple() == (False, False, True, "left")
    assert key.key_name == "left"


def test_key_press_representation_lists_the_tuple() -> None:
    assert repr(KeyPress("a", control=True)) == "(True,False,False,A)"


def test_key_symbol_names_known_virtual_key_codes() -> None:
    assert make_key_symbol(VK_LEFT) == "left"
    assert make_key_symbol(VK_RETURN) == "return"


def test_key_symbol_of_unknown_code_is_empty() -> None:
    assert make_key_symbol(0xFFFF) == ""


@pytest.mark.parametrize(
    ("char", "state", "keycode", "expected"),
    [
        ("a", 0, 65, (False, False, False, "a")),
        ("a", 0x10, 65, (False, False, True, "A")),
        ("a", 2, 65, (False, True, False, "A")),
        ("a", 1, 65, (False, True, False, "A")),
        ("a", 8, 65, (True, False, False, "A")),
        ("a", 4, 65, (True, False, False, "A")),
        ("a", 8 | 2, 65, (False, False, False, "a")),
        ("\x00", 0, VK_LEFT, (False, False, False, "left")),
        ("\x00", 0x10, VK_LEFT, (False, False, True, "left")),
    ],
)
def test_make_key_press_reads_state_flags(
    char: str, state: int, keycode: int, expected: KeyTuple
) -> None:
    assert make_key_press(char, state, keycode).tuple() == expected


def test_control_chord_uses_the_key_code_as_character() -> None:
    assert make_key_press("\x01", 8, ord("A")).char == "A"


def test_char_to_key_press_decodes_the_scan_flags(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(keysyms, "VkKeyScan", lambda code: 0x100 | 0x200 | 65)
    key = keysyms._char_to_key_press("A")
    assert (key.control, key.shift, key.meta) == (True, True, False)


def test_char_to_key_press_rejects_characters_without_a_key(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr(keysyms, "VkKeyScan", lambda code: 0xFFFF)
    with pytest.raises(ValueError, match="bad key"):
        keysyms._char_to_key_press("A")
    capsys.readouterr()
