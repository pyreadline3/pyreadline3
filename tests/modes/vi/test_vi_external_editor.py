"""Editing the line in an external editor, the vi command ``v``."""

import os
import sys
import tempfile
from pathlib import Path

import pytest

from pyreadline3.modes.vi_external_editor import ViExternalEditor


class RecordingEditor(ViExternalEditor):
    """Runs no program: the "editor" appends to the file it is given."""

    commands: list[str] = []

    def run_command(self, command: str) -> None:
        self.commands.append(command)
        filename = command.split(" ", 1)[1]
        with open(filename, "a") as file:
            file.write(" edited")


def test_the_temporary_file_is_created_before_it_is_used() -> None:
    # A name which is not created yet can be taken by another program first.
    editor = ViExternalEditor.__new__(ViExternalEditor)
    filename = editor.get_tempfile()
    try:
        assert os.path.isfile(filename)
        assert os.path.getsize(filename) == 0
        assert Path(filename).parent == Path(tempfile.gettempdir())
        assert Path(filename).name.startswith("readline-")
        assert filename.endswith(".py")
    finally:
        os.remove(filename)


def test_each_edit_gets_a_file_of_its_own() -> None:
    editor = ViExternalEditor.__new__(ViExternalEditor)
    first, second = editor.get_tempfile(), editor.get_tempfile()
    try:
        assert first != second
    finally:
        os.remove(first)
        os.remove(second)


def test_the_line_goes_through_the_editor_and_the_file_is_removed(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("EDITOR", "myeditor")
    RecordingEditor.commands = []
    editor = RecordingEditor("print(1)")
    assert editor.result == "print(1) edited"
    [command] = RecordingEditor.commands
    program, filename = command.split(" ", 1)
    assert program == "myeditor"
    assert not os.path.exists(filename)


#: An "editor" which writes its arguments and the text it finds into the file.
EDITOR = """
import sys
with open(sys.argv[-1], encoding="utf-8") as file:
    text = file.read()
with open(sys.argv[-1], "w", encoding="utf-8") as file:
    file.write(repr(sys.argv[1:-1]) + text)
"""


@pytest.fixture
def folder(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """Return a folder with an editor, whose name needs quotes, for the edits too."""
    path = tmp_path / "a folder & more"
    path.mkdir()
    (path / "editor.py").write_text(EDITOR, encoding="utf-8")
    (path / "my editor.cmd").write_text(
        f'@"{sys.executable}" "%~dp0editor.py" %*\n', encoding="utf-8"
    )
    monkeypatch.setattr(tempfile, "tempdir", str(path))
    return path


def test_an_editor_with_arguments(
    folder: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    editor = f'"{sys.executable}" "{folder / "editor.py"}" --wait "a b"'
    monkeypatch.setenv("EDITOR", editor)
    assert ViExternalEditor("abc").result == "['--wait', 'a b']abc"


def test_the_path_of_an_editor_without_quotes(
    folder: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("EDITOR", str(folder / "my editor.cmd"))
    assert ViExternalEditor("abc").result == "[]abc"


def test_the_name_of_an_editor_on_the_path_with_an_argument(
    folder: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    (folder / "my editor.cmd").rename(folder / "myeditor.cmd")
    monkeypatch.setenv("PATH", str(folder), prepend=os.pathsep)
    monkeypatch.setenv("EDITOR", "myeditor --wait")
    assert ViExternalEditor("abc").result == "['--wait']abc"
