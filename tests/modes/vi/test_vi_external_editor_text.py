"""The text on its way to the external editor of the vi mode and back."""

import locale
import sys
from collections.abc import Callable
from pathlib import Path

import pytest

from pyreadline3.modes.vi_external_editor import ViExternalEditor
from tests.modes.helpers import line_of, type_text

from .command_mode import command_mode

SetEditor = Callable[..., None]

#: An "editor" which saves the text in the encoding given, with an end added.
EDITOR = """
import sys
encoding, end, name = sys.argv[1:]
with open(name, encoding="utf-8") as file:
    text = file.read()
with open(name, "w", encoding=encoding) as file:
    file.write(text + end.replace("N", "\\n"))
"""


@pytest.fixture
def set_editor(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> SetEditor:
    """Return a function which sets the encoding and the end of the editor."""
    script = tmp_path / "editor.py"
    script.write_text(EDITOR, encoding="utf-8")

    def _set(encoding: str, end: str = "-") -> None:
        editor = f'"{sys.executable}" "{script}" {encoding} {end}'
        monkeypatch.setenv("EDITOR", editor)

    return _set


@pytest.mark.parametrize("encoding", ["utf-8", "utf-8-sig"])
def test_text_outside_the_code_page(set_editor: SetEditor, encoding: str) -> None:
    set_editor(encoding)
    assert ViExternalEditor("né 日本 😀 Ω").result == "né 日本 😀 Ω-"


def test_an_editor_which_saves_in_the_code_page(set_editor: SetEditor) -> None:
    set_editor("mbcs")
    code_page = locale.getpreferredencoding(False)
    expected = "é-".encode("mbcs").decode(code_page, errors="replace")
    assert ViExternalEditor("é").result == expected


@pytest.mark.parametrize(("end", "kept"), [("N", ""), ("NN", "\n"), ("Nb", "\nb")])
def test_the_end_of_the_last_line_is_not_text(
    set_editor: SetEditor, end: str, kept: str
) -> None:
    set_editor("utf-8", end)
    assert ViExternalEditor("abc").result == "abc" + kept


def test_undo_takes_back_only_the_edit(set_editor: SetEditor) -> None:
    set_editor("utf-8")
    mode = command_mode("abc")
    type_text(mode, "xv")
    assert line_of(mode) == "bc-"
    type_text(mode, "u")
    assert line_of(mode) == "bc"
