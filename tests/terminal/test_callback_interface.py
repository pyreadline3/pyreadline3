"""The callback interface of ``readline``, for programs with their own loop."""

from .conftest import Start


def test_callback_read_char_reads_keys_until_the_line_is_complete(start: Start) -> None:
    session = start(
        "from pyreadline3 import Readline\n"
        "lines = []\n"
        "rl = Readline()\n"
        'rl.callback_handler_install("ready> ", lines.append)\n'
        "while not lines:\n"
        "    rl.callback_read_char()\n"
        'print("got", lines)\n'
    )
    session.wait_for("ready>")
    session.press("abc\r")
    session.wait_for("got ['abc\\n']")
