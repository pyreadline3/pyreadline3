from pathlib import Path
from typing import Any

import pytest

from pyreadline3 import unicode_helper
from pyreadline3.keysyms import make_key_press_from_key_description
from pyreadline3.lineeditor import lineobj
from pyreadline3.modes import ViMode
from pyreadline3.modes.emacs_mode import EmacsMode
from tests.rlmain.rlmain_support import make_readline


@pytest.fixture
def readline(monkeypatch: pytest.MonkeyPatch) -> Any:
    return make_readline(monkeypatch)


def load(readline: Any, tmp_path: Path, text: str) -> None:
    config = tmp_path / "pyreadlineconfig.ini"
    config.write_text(text, encoding="utf-8")
    readline.read_inputrc(str(config))


def key_of(key: str) -> Any:
    return make_key_press_from_key_description(key).tuple()


def test_missing_config_file_is_not_an_error(readline: Any, tmp_path: Path) -> None:
    readline.read_inputrc(str(tmp_path / "missing.ini"))
    assert readline.mode.mark_directories == "on"


def test_a_config_file_can_start_with_a_byte_order_mark(
    readline: Any, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    config = tmp_path / "pyreadlineconfig.ini"
    config.write_text("# é\nhistory_length(7)\n", encoding="utf-8-sig")
    readline.read_inputrc(str(config))
    assert capsys.readouterr().err == ""
    assert readline.get_history_length() == 7


def test_bind_key_binds_a_command_of_the_first_mode(
    readline: Any, tmp_path: Path
) -> None:
    load(readline, tmp_path, 'bind_key("Control-t", "kill_whole_line")\n')
    assert readline.mode.key_dispatch[key_of("Control-t")] == (
        readline.mode.kill_whole_line
    )


def test_bind_key_accepts_a_function_which_gets_the_mode(
    readline: Any, tmp_path: Path
) -> None:
    load(
        readline,
        tmp_path,
        "def shout(self, e):\n"
        "    self.insert_text('!')\n"
        "bind_key('Control-t', shout)\n",
    )
    readline.mode.key_dispatch[key_of("Control-t")](None)
    assert readline.get_line_buffer() == "!"


def test_bind_key_reports_an_unknown_command(
    readline: Any, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    load(readline, tmp_path, 'bind_key("Control-t", "no_such_command")\n')
    assert "unknown command 'no_such_command'" in capsys.readouterr().out
    assert key_of("Control-t") not in readline.mode.key_dispatch


def test_un_bind_key_removes_a_binding(readline: Any, tmp_path: Path) -> None:
    load(readline, tmp_path, 'un_bind_key("Control-k")\n')
    assert key_of("Control-k") not in readline.mode.key_dispatch


def test_un_bind_key_ignores_a_key_without_binding(
    readline: Any, tmp_path: Path
) -> None:
    load(readline, tmp_path, 'un_bind_key("Control-t")\n')


def test_exit_keys_can_be_added_and_removed(readline: Any, tmp_path: Path) -> None:
    load(
        readline,
        tmp_path,
        'bind_exit_key("Control-q")\nun_bind_exit_key("Control-d")\n',
    )
    assert key_of("Control-q") in readline.mode.exit_dispatch
    assert key_of("Control-d") not in readline.mode.exit_dispatch


def test_set_mode_switches_the_active_editing_mode(
    readline: Any, tmp_path: Path
) -> None:
    load(readline, tmp_path, 'set_mode("vi")\n')
    assert isinstance(readline.mode, ViMode)


def test_key_functions_follow_set_mode(readline: Any, tmp_path: Path) -> None:
    emacs = readline.mode
    before = dict(emacs.key_dispatch), dict(emacs.exit_dispatch)
    load(
        readline,
        tmp_path,
        'set_mode("vi")\n'
        'bind_key("Control-t", "vi_undo_all")\n'
        'bind_key("Control-g", lambda self, e: self.insert_text(self.mode))\n'
        'un_bind_key("Tab")\n'
        'bind_exit_key("Control-q")\n'
        'bind_exit_key("Control-w")\n'
        'un_bind_exit_key("Control-w")\n',
    )
    vi = readline.mode
    assert vi.key_dispatch[key_of("Control-t")] == vi.vi_undo_all
    vi.key_dispatch[key_of("Control-g")](None)
    assert readline.get_line_buffer() == "vi"
    assert key_of("Tab") not in vi.key_dispatch
    assert key_of("Control-q") in vi.exit_dispatch
    assert key_of("Control-w") not in vi.exit_dispatch
    assert (emacs.key_dispatch, emacs.exit_dispatch) == before


def test_keys_bound_before_set_mode_stay_in_the_first_mode(
    readline: Any, tmp_path: Path
) -> None:
    emacs = readline.mode
    load(
        readline,
        tmp_path,
        'bind_key("Control-t", "kill_whole_line")\nset_mode("vi")\n',
    )
    assert emacs.key_dispatch[key_of("Control-t")] == emacs.kill_whole_line
    assert key_of("Control-t") not in readline.mode.key_dispatch


@pytest.mark.parametrize("before", [True, False])
def test_settings_hold_before_and_after_set_mode(
    readline: Any, tmp_path: Path, before: bool
) -> None:
    target = tmp_path / "history.txt"
    settings = (
        f"history_filename({str(target)!r})\n"
        "history_length(7)\n"
        'completer_delims(" ,")\n'
        'mark_directories("off")\n'
    )
    mode = 'set_mode("vi")\n'
    load(readline, tmp_path, settings + mode if before else mode + settings)
    assert isinstance(readline.mode, ViMode)
    assert readline.get_history_length() == 7
    assert readline.get_completer_delims() == " ,"
    assert readline.mode.mark_directories == "off"
    readline.add_history("one")
    readline.write_history_file()
    assert target.read_text(encoding="utf-8") == "one\n"


def test_the_removed_notemacs_mode_gives_emacs_and_says_so(
    readline: Any, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    load(readline, tmp_path, 'set_mode("notemacs")\n')
    assert isinstance(readline.mode, EmacsMode)
    assert '"notemacs" is gone, using "emacs"' in capsys.readouterr().err


def test_the_removed_mode_works_without_a_standard_error(
    readline: Any, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr("sys.stderr", None)  # as in pythonw
    load(readline, tmp_path, 'set_mode("notemacs")\n')
    assert isinstance(readline.mode, EmacsMode)


def test_mode_settings_are_stored(readline: Any, tmp_path: Path) -> None:
    load(
        readline,
        tmp_path,
        'mark_directories("off")\n'
        'show_all_if_ambiguous("off")\n'
        'completer_delims(" ,")\n'
        'complete_filesystem("ON")\n'
        "enable_ipython_paste_for_paths(False)\n",
    )
    mode = readline.mode
    assert mode.mark_directories == "off"
    assert mode.show_all_if_ambiguous == "off"
    assert mode.completer_delims == " ,"
    assert mode.complete_filesystem == "on"
    assert mode.enable_ipython_paste_for_paths is False


def test_readline_settings_are_stored(readline: Any, tmp_path: Path) -> None:
    load(
        readline,
        tmp_path,
        'bell_style("visible")\n'
        "allow_ctrl_c(True)\n"
        "ctrl_c_tap_time_interval(0.5)\n"
        "history_length(7)\n"
        "disable_readline(True)\n",
    )
    assert readline.bell_style == "visible"
    assert readline.allow_ctrl_c is True
    assert readline.ctrl_c_tap_time_interval == 0.5
    assert readline.get_history_length() == 7
    assert readline.disable_readline is True


def test_history_filename_is_expanded_and_stored(readline: Any, tmp_path: Path) -> None:
    target = tmp_path / "history.txt"
    load(readline, tmp_path, f"history_filename({str(target)!r})\n")
    stored = readline.mode._history.history_filename
    assert Path(stored.decode() if isinstance(stored, bytes) else stored) == target


def test_history_filename_does_not_depend_on_the_code_page_of_the_output(
    readline: Any, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(unicode_helper, "pyreadline_codepage", "cp437")
    target = tmp_path / "José 日本.txt"
    load(readline, tmp_path, f"history_filename({str(target)!r})\n")
    readline.add_history("one")
    readline.write_history_file()
    assert target.read_text(encoding="utf-8") == "one\n"


def test_kill_ring_to_clipboard_switches_the_module_flag(
    readline: Any, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(lineobj, "kill_ring_to_clipboard", False)
    load(readline, tmp_path, "kill_ring_to_clipboard(True)\n")
    assert lineobj.kill_ring_to_clipboard is True


def test_config_can_use_the_version(readline: Any, tmp_path: Path) -> None:
    load(readline, tmp_path, "history_length(len(version) * 0 + 3)\n")
    assert readline.get_history_length() == 3


def test_prompt_color_is_stored(readline: Any, tmp_path: Path) -> None:
    load(readline, tmp_path, 'set_prompt_color("red")\n')
    assert readline.prompt_color == 12


@pytest.mark.parametrize(
    "text, error",
    [
        (b"no_such_function()\n", "line 2: NameError: "),
        (b"def f():\n    1 / 0\nf()\n", "line 3: ZeroDivisionError: "),
        (b"if True\n", "line 2: SyntaxError: "),
        (b"# caf\xe9\n", "line ?: UnicodeDecodeError: "),
    ],
)
def test_an_error_in_the_config_file_is_reported(
    readline: Any,
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
    text: bytes,
    error: str,
) -> None:
    config = tmp_path / "pyreadlineconfig.ini"
    config.write_bytes(b"history_length(7)\n" + text + b"history_length(8)\n")
    readline.read_inputrc(str(config))
    shown = capsys.readouterr()
    assert shown.out == ""
    assert shown.err.startswith(f"{config}: {error}")
    assert shown.err.count("\n") == 1
    # Python compiles the whole file before it runs the first line.
    ran = "SyntaxError" not in error and "Unicode" not in error
    assert readline.get_history_length() == (7 if ran else 100)
