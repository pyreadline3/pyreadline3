"""``disable_readline(True)`` in the settings file, in a program of its own."""

import os
import subprocess
import sys
from pathlib import Path

PROGRAM = """
import sys
import readline

assert readline.backend == "pyreadline"
assert readline.get_current_history_length() == 0
assert readline.get_history_length() == 9
assert readline.get_line_buffer() == ""
assert (readline.get_begidx(), readline.get_endidx()) == (0, 0)
assert readline.get_completer_delims() == " ,"
assert readline.get_completer() is None
assert readline.get_history_item(1) is None

readline.callback_handler_install("> ", print)
readline.parse_and_bind(string="tab: complete")
readline.add_history("one")
readline.write_history_file(sys.argv[1])
readline.read_history_file(sys.argv[1])
assert readline.get_current_history_length() == 0
"""


def test_the_functions_do_nothing_and_give_what_an_unused_readline_gives(
    tmp_path: Path,
) -> None:
    (tmp_path / "pyreadlineconfig.ini").write_text(
        'disable_readline(True)\nhistory_length(9)\ncompleter_delims(" ,")\n',
        encoding="utf-8",
    )
    history = tmp_path / "history"
    history.write_text("kept\n", encoding="utf-8")
    result = subprocess.run(
        [sys.executable, "-c", PROGRAM, str(history)],
        cwd=tmp_path,
        env=dict(os.environ, USERPROFILE=str(tmp_path)),
        stdin=subprocess.DEVNULL,
        capture_output=True,
        text=True,
        check=False,
    )
    assert (result.returncode, result.stdout, result.stderr) == (0, "", "")
    assert history.read_text(encoding="utf-8") == "kept\n"
