"""Editing the line in an external editor, the vi command ``v``."""

import os
import tempfile
from pathlib import Path
from typing import List

import pytest

from pyreadline3.modes.vi import ViExternalEditor


class RecordingEditor(ViExternalEditor):
    """Runs no program: the "editor" appends to the file it is given."""

    commands: List[str] = []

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
