"""The vi mode in a real console."""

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
