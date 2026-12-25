"""A Python program in a pseudo console, with the screen a user would see."""

import os
import sys
import time
from typing import Callable, Dict, List, Optional, Tuple

import pyte

from .pseudo_console import PseudoConsole


class Session:
    """Run a Python script, press keys and look at the screen."""

    def __init__(
        self,
        arguments: List[str],
        cwd: str,
        columns: int = 80,
        lines: int = 25,
        env: Optional[Dict[str, str]] = None,
    ) -> None:
        self._screen = pyte.HistoryScreen(columns, lines, history=1000)
        self._stream = pyte.ByteStream(self._screen)
        environment = dict(os.environ)
        # The home folder holds the settings and the history of the user who
        # runs the tests; keep them out, and unchanged.
        environment.update(
            {"USERPROFILE": cwd, "HOME": cwd, "PYTHONIOENCODING": "utf-8"}
        )
        environment.pop("PYTHONSTARTUP", None)
        environment.update(env or {})
        self.console = PseudoConsole(
            [sys.executable, *arguments], columns, lines, environment, cwd
        )

    def update(self) -> None:
        """Bring the screen up to date with the output of the program."""
        self._stream.feed(self.console.take_output())

    @property
    def screen(self) -> List[str]:
        """The visible lines, without trailing spaces."""
        self.update()
        return [line.rstrip() for line in self._screen.display]

    @property
    def scrollback(self) -> List[str]:
        """The lines which scrolled off the top, oldest first."""
        self.update()
        columns = self._screen.columns
        return [
            "".join(line[x].data for x in range(columns)).rstrip()
            for line in self._screen.history.top
        ]

    @property
    def cursor(self) -> "tuple[int, int]":
        """The column and the line of the cursor, from zero."""
        self.update()
        return (self._screen.cursor.x, self._screen.cursor.y)

    def colors(self, line: int, columns: int) -> List[Tuple[str, str]]:
        """The start of a line as runs of text with one color, with it."""
        self.update()
        runs: List[Tuple[str, str]] = []
        for x in range(columns):
            cell = self._screen.buffer[line][x]
            if runs and runs[-1][1] == cell.fg:
                runs[-1] = (runs[-1][0] + cell.data, cell.fg)
            else:
                runs.append((cell.data, cell.fg))
        return runs

    def wait_until(self, condition: Callable[[], bool], seconds: float = 15) -> None:
        """Wait until the condition holds, and fail with the screen if it never does."""
        deadline = time.monotonic() + seconds
        while time.monotonic() < deadline:
            if condition():
                return
            time.sleep(0.02)
        shown = "\n".join(self.scrollback + ["-- screen --"] + self.screen)
        raise AssertionError(
            f"nothing happened for {seconds} s; the terminal shows:\n{shown}"
        )

    def wait_for(self, text: str, seconds: float = 15) -> None:
        """Wait until the text is on the screen."""
        self.wait_until(
            lambda: any(text.rstrip() in line for line in self.screen), seconds
        )

    def press(self, keys: str) -> None:
        """Send keys as a terminal does, for example ``"\\x1b[A"`` for the up arrow."""
        self.console.write(keys.encode("utf-8"))

    def close(self) -> None:
        """Stop the program and free the console."""
        self.console.close()
