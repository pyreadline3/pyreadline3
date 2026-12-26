"""The function which completes a word on Tab."""

import pytest

from .conftest import Start


@pytest.mark.parametrize("error", ["ValueError", "KeyboardInterrupt"])
def test_an_error_in_the_completer_does_not_end_the_input(
    start: Start, error: str
) -> None:
    session = start(
        "import readline\n"
        "def complete(text, state):\n"
        "    if state == 0:\n"
        '        return text + "bar"\n'
        f'    raise {error}("boom")\n'
        "readline.set_completer(complete)\n"
        'readline.parse_and_bind("tab: complete")\n'
        'line = input("ready> ")\n'
        'print("got", repr(line))\n'
    )
    session.wait_for("ready> ")
    session.press("foo\t")
    session.wait_for("ready> foobar")
    session.press("!\r")
    session.wait_for("got 'foobar!'")
    assert "boom" not in "\n".join(session.scrollback + session.screen)
