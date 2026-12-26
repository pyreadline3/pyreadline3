"""The lines ``set variable value`` which ``parse_and_bind`` takes."""

from typing import Any

import pytest

from tests.rlmain.rlmain_support import make_readline


@pytest.fixture
def readline(monkeypatch: pytest.MonkeyPatch) -> Any:
    return make_readline(monkeypatch)


@pytest.mark.parametrize(
    ("value", "style"),
    [
        ("audible", "audible"),
        ("on", "audible"),
        ("Visible ", "visible"),
        ("none", "none"),
        ("off", "none"),
        ("loud", "before"),
    ],
)
def test_the_bell_style_can_be_set(readline: Any, value: str, style: str) -> None:
    readline.bell_style = "before"
    readline.parse_and_bind(f"set bell-style {value}")
    assert readline.bell_style == style


@pytest.mark.parametrize(
    ("line", "attribute", "value"),
    [
        ("set Mark-Directories Off", "mark_directories", "off"),
        ("set show-all-if-ambiguous 1", "show_all_if_ambiguous", "on"),
        ("set complete-filesystem On ", "complete_filesystem", "on"),
        ("set completer-delims  , ", "completer_delims", ", "),
        ("set allow-ctrl-c on", "allow_ctrl_c", True),
        ("set allow-ctrl-c off", "allow_ctrl_c", False),
        ("set enable-win32-clipboard off", "enable_win32_clipboard", False),
        ("set ctrl-c-tap-time-interval 0.5", "ctrl_c_tap_time_interval", 0.5),
        ("set tabstop 8", "tabstop", 8),
        ("set tabstop 0", "tabstop", 1),
        ("set tabstop wide", "tabstop", 4),
        ("set allow-ctrl-c   ", "allow_ctrl_c", True),
    ],
)
def test_a_setting_gets_a_value_of_its_type(
    readline: Any, line: str, attribute: str, value: object
) -> None:
    readline.parse_and_bind(line)
    assert getattr(readline.mode, attribute) == value


@pytest.mark.parametrize(
    "name", ["complete", "mode", "l-buffer", "key-dispatch", "blink-matching-paren"]
)
def test_what_is_not_a_setting_stays(readline: Any, name: str) -> None:
    before = dict(vars(readline.mode)), readline.mode.complete, readline.mode.mode
    readline.parse_and_bind(f"set {name} on")
    after = dict(vars(readline.mode)), readline.mode.complete, readline.mode.mode
    assert after == before
