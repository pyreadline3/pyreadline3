"""Programs in a pseudo console, stopped at the end of each test."""

from collections.abc import Callable, Iterator
from pathlib import Path

import pytest

from .session import Session

Start = Callable[..., Session]


@pytest.fixture
def start(tmp_path: Path) -> Iterator[Start]:
    """Return a function which starts a script, or Python itself, in a terminal.

    The home folder of the program is ``tmp_path``.
    """
    sessions: list[Session] = []

    def _start(
        script: str = "",
        arguments: list[str] | None = None,
        lines: int = 25,
        env: dict[str, str] | None = None,
    ) -> Session:
        if arguments is None:
            path = tmp_path / "program.py"
            path.write_text(script, encoding="utf-8")
            arguments = [str(path)]
        session = Session(arguments, str(tmp_path), lines=lines, env=env)
        sessions.append(session)
        return session

    yield _start
    for session in sessions:
        session.close()
