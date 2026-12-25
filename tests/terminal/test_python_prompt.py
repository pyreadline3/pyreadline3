"""The prompt of Python itself, which uses readline when it is installed."""

import sys
from pathlib import Path

import pytest

from .conftest import Start

BASIC = {"PYTHON_BASIC_REPL": "1"}


def run_command(start: Start, command: str) -> None:
    session = start(arguments=["-q"], env=BASIC)
    session.wait_for(">>> ")
    session.press(command + "\r")
    session.wait_until(lambda: session.screen[1].startswith(">>>"))
    session.press("exit()\r")
    assert session.console.wait(15) == 0


def test_history_survives_between_sessions(start: Start, tmp_path: Path) -> None:
    run_command(start, "first = 1")
    run_command(start, "second = 2")
    saved = (tmp_path / ".python_history").read_text(encoding="utf-8").splitlines()
    assert saved == ["first = 1", "exit()", "second = 2", "exit()"]


def test_history_keeps_any_character(start: Start, tmp_path: Path) -> None:
    run_command(start, "word = '\u4e2d'")
    saved = (tmp_path / ".python_history").read_bytes().decode("utf-8")
    assert saved.splitlines()[0] == "word = '\u4e2d'"


def test_up_recalls_and_tab_completes(start: Start) -> None:
    session = start(arguments=["-q"], env=BASIC)
    session.wait_for(">>> ")
    session.press("value = 41\r")
    session.press("val\t")
    session.wait_for(">>> value")
    session.press(" + 1\r")
    session.wait_for("42")
    session.press("\x1b[A")
    session.wait_until(lambda: session.screen[3] == ">>> value + 1")


@pytest.mark.skipif(sys.version_info < (3, 13), reason="has no prompt of its own")
def test_the_own_prompt_of_python_has_its_history_when_readline_is_disabled(
    start: Start, tmp_path: Path
) -> None:
    (tmp_path / "pyreadlineconfig.ini").write_text(
        "disable_readline(True)\n", encoding="utf-8"
    )
    (tmp_path / ".python_history").write_text("older = 1\n", encoding="utf-8")
    session = start(arguments=["-q"], env={"PYTHON_BASIC_REPL": ""})
    session.wait_for(">>> ")
    session.press("\x1b[A")
    session.wait_for(">>> older = 1")


def test_the_debugger_works(start: Start) -> None:
    session = start("a = 1\nbreakpoint()\nprint('end')\n")
    session.wait_for("(Pdb) ")
    session.press("p a + 41\r")
    session.wait_for("42")
    session.press("c\r")
    session.wait_for("end")
