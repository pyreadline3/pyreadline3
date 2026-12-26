"""The vi mode in a real console."""

import sys
from collections.abc import Callable
from pathlib import Path

import pytest

from .conftest import Start
from .session import Session

PROGRAM = "import readline\nprint('got', ascii(input('> ')))\n"


@pytest.fixture
def start_vi(start: Start, tmp_path: Path) -> Callable[..., Session]:
    """Return a function which starts a script with the vi mode set."""
    config = tmp_path / "pyreadlineconfig.ini"
    config.write_text('set_mode("vi")\n', encoding="utf-8")

    def _start(script: str = PROGRAM, env: "dict[str, str] | None" = None) -> Session:
        session = start(script, env=env)
        session.wait_for(">")
        return session

    return _start


def test_characters_outside_ascii_are_typed(start_vi: Callable[..., Session]) -> None:
    session = start_vi()
    session.press("né日\r")
    session.wait_for(r"got 'n\xe9\u65e5'")


def test_control_d_ends_the_input_only_on_an_empty_line(
    start_vi: Callable[..., Session],
) -> None:
    session = start_vi(
        "import readline\n"
        "print('got', input('> '))\n"
        "try:\n"
        "    input('next> ')\n"
        "except EOFError:\n"
        "    print('end of input')\n"
    )
    session.press("abc\x04")
    session.wait_for("got abc")
    session.wait_for("next>")
    session.press("\x04")
    session.wait_for("end of input")


def test_dd_deletes_the_line(start_vi: Callable[..., Session]) -> None:
    session = start_vi()
    session.press("abc")
    session.wait_for("> abc")
    session.press("\x1b")
    session.wait_until(lambda: session.cursor == (4, 0))
    session.press("ddinew\r")
    session.wait_for("got 'new'")


def test_control_w_deletes_a_word(start_vi: Callable[..., Session]) -> None:
    session = start_vi()
    session.press("abc def\x17x\x18\r")
    session.wait_for("got 'abc x'")


def test_v_edits_the_line_in_an_editor(
    start_vi: Callable[..., Session], tmp_path: Path
) -> None:
    editor = tmp_path / "editor.py"
    editor.write_text(
        "import sys\n"
        "with open(sys.argv[1], 'a', encoding='utf-8') as file:\n"
        "    file.write(' \\u65e5 edited\\n')\n",
        encoding="utf-8",
    )
    session = start_vi(env={"EDITOR": f'"{sys.executable}" "{editor}"'})
    session.press("n\u00e9")
    session.wait_until(lambda: session.cursor == (4, 0))
    session.press("\x1b")
    session.wait_until(lambda: session.cursor == (3, 0))
    session.press("v")
    session.wait_for("edited")
    session.press("\r")
    session.wait_for(r"got 'n\xe9 \u65e5 edited'")
