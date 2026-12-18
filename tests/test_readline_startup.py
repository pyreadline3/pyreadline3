"""``import readline`` works as Python's ``site`` uses it at the prompt.

Python 3.13 and newer run ``site.register_readline``, the older versions
``enablerlcompleter``: both import ``readline`` and ``rlcompleter``, look at
``readline.backend`` (3.13) or ``readline.__doc__``, bind the tab key, read
the init file and the history, and write the history at exit. A fresh
interpreter does the same steps on a temporary history file and home, with a
``DeprecationWarning`` turned into an error, and lists ``dir(readline)``.
"""

import json
import os
import subprocess
import sys
from pathlib import Path

from tests.test_public_names import SNAPSHOT

# The public names of pyreadline3 after ``import readline``, before the
# modules had __all__; the snapshot leaves out modules and imported names.
PYREADLINE3_NAMES = [
    "BaseReadline",
    "GetSetError",
    "PackageNotFoundError",
    "Readline",
    "ReadlineError",
    "clipboard",
    "console",
    "default_prompt",
    "editingmodes",
    "ensure_str",
    "ensure_unicode",
    "errors",
    "execfile",
    "glob",
    "history",
    "is_callable",
    "is_ironpython",
    "keysyms",
    "lineeditor",
    "lineobj",
    "log",
    "logger",
    "make_key_press_from_key_description",
    "mock_console",
    "modes",
    "os",
    "py3k_compat",
    "pyreadline3",
    "re",
    "rlmain",
    "sys",
    "time",
    "typing",
    "unicode_helper",
    "version",
]

SCRIPT = """
import json
import sys

import readline
import rlcompleter

if readline.backend == "editline" or "libedit" in (readline.__doc__ or ""):
    readline.parse_and_bind("bind ^I rl_complete")
else:
    readline.parse_and_bind("tab: complete")
try:
    readline.read_init_file()
except OSError:
    pass
assert readline.get_current_history_length() == 0
readline.add_history("print(1)")
readline.write_history_file(sys.argv[1])
readline.clear_history()
readline.read_history_file(sys.argv[1])
assert readline.get_current_history_length() == 1
assert readline.get_history_item(1) == "print(1)"
completer = rlcompleter.Completer().complete
readline.set_completer(completer)
assert readline.get_completer() == completer
import pyreadline3

print(json.dumps({"readline": dir(readline), "pyreadline3": dir(pyreadline3)}))
"""


def test_site_steps_work_without_a_warning(tmp_path: Path) -> None:
    env = dict(os.environ, USERPROFILE=str(tmp_path), HOME=str(tmp_path))
    result = subprocess.run(
        [
            sys.executable,
            "-W",
            "error::DeprecationWarning",
            "-c",
            SCRIPT,
            str(tmp_path / "history"),
        ],
        cwd=tmp_path,
        env=env,
        stdin=subprocess.DEVNULL,
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stderr
    assert result.stderr == ""
    names = json.loads(result.stdout)
    recorded = json.loads(SNAPSHOT.read_text(encoding="utf-8"))
    assert "backend" in names["readline"]
    for module in ("readline", "pyreadline3"):
        assert sorted(recorded[module].keys() - set(names[module])) == []
    assert sorted(set(PYREADLINE3_NAMES) - set(names["pyreadline3"])) == []
