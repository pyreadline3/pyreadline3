"""Create BaseReadline objects which never read the init file of the user."""

from collections.abc import Callable
from typing import Any

import pytest

from pyreadline3 import BaseReadline

#: The real method, kept before any test replaces it.
REAL_READ_INPUTRC: Callable[..., None] = BaseReadline.read_inputrc


def make_readline(monkeypatch: pytest.MonkeyPatch) -> Any:
    """Return a BaseReadline whose constructor skips ~/pyreadlineconfig.ini."""
    monkeypatch.setattr(BaseReadline, "read_inputrc", lambda *a, **k: None)
    readline = BaseReadline()
    monkeypatch.setattr(BaseReadline, "read_inputrc", REAL_READ_INPUTRC)
    return readline
