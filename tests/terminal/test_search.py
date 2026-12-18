"""Searching the history with Ctrl+R, Ctrl+S and Alt+P."""

from typing import List

import pytest

from .conftest import Start

PROGRAM = (
    "import readline\n"
    "for entry in {history!r}:\n"
    "    readline.add_history(entry)\n"
    'line = input("ready> ")\n'
    'print("got", repr(line))\n'
)


@pytest.mark.parametrize("history", [["alpha", "beta", "gamma"], ["alpha", "xyz"]])
def test_ctrl_r_finds_the_first_history_entry(start: Start, history: List[str]) -> None:
    session = start(PROGRAM.format(history=history))
    session.wait_for("ready> ")
    session.press("\x12alp")
    session.wait_for("alpha")
    session.press("\r")
    session.wait_for("got 'alpha'")
    assert "Traceback" not in "\n".join(session.scrollback + session.screen)
