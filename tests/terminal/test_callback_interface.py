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


def test_ctrl_c_before_the_first_input_is_a_key_when_it_is_allowed(
    start: Start,
) -> None:
    # Called directly: the time at which Python raises the interrupt varies.
    session = start(
        "from pyreadline3 import Readline\n"
        "rl = Readline()\n"
        "rl.allow_ctrl_c = True\n"
        "rl.ctrl_c_tap_time_interval = 60\n"
        "print('key', rl.handle_ctrl_c().char)\n"
        "try:\n"
        "    rl.handle_ctrl_c()\n"
        "except KeyboardInterrupt:\n"
        "    print('interrupted')\n"
    )
    session.wait_for("key c")
    session.wait_for("interrupted")
