"""The startup and pre-input hooks of ``readline``."""

import pytest

from .conftest import Start


@pytest.mark.parametrize("setter", ["set_startup_hook", "set_pre_input_hook"])
def test_a_hook_which_raises_is_ignored_as_in_cpython(
    start: Start, setter: str
) -> None:
    session = start(
        "import readline\n"
        "def hook():\n"
        '    raise ValueError("boom")\n'
        f"readline.{setter}(hook)\n"
        'line = input("ready> ")\n'
        'print("got", repr(line))\n'
    )
    session.wait_for("ready> ")
    session.press("abc\r")
    session.wait_for("got 'abc'")
    shown = "\n".join(session.scrollback + session.screen)
    assert "Traceback" not in shown
    assert "failed" not in shown
