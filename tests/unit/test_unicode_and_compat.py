from pathlib import Path
from typing import Any, Dict

import pytest

from pyreadline3 import py3k_compat, unicode_helper
from pyreadline3.errors import GetSetError, ReadlineError


def test_ensure_unicode_decodes_bytes_with_the_console_codepage(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(unicode_helper, "pyreadline_codepage", "cp1252")
    assert unicode_helper.ensure_unicode(b"caf\xe9") == "café"


def test_ensure_unicode_replaces_undecodable_bytes(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(unicode_helper, "pyreadline_codepage", "ascii")
    assert unicode_helper.ensure_unicode(b"a\xffb") == "a�b"


def test_ensure_unicode_falls_back_to_utf8_for_an_unknown_codepage(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(unicode_helper, "pyreadline_codepage", "no-such-codepage")
    assert unicode_helper.ensure_unicode("é".encode()) == "é"


def test_ensure_unicode_keeps_text() -> None:
    assert unicode_helper.ensure_unicode("text") == "text"


def test_ensure_str_encodes_text_with_the_console_codepage(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(unicode_helper, "pyreadline_codepage", "cp1252")
    assert unicode_helper.ensure_str("café") == b"caf\xe9"


def test_ensure_str_replaces_unencodable_characters(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(unicode_helper, "pyreadline_codepage", "ascii")
    assert unicode_helper.ensure_str("aéb") == b"a?b"


def test_ensure_str_falls_back_to_utf8_for_an_unknown_codepage(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(unicode_helper, "pyreadline_codepage", "no-such-codepage")
    assert unicode_helper.ensure_str("é") == "é".encode()


def test_ensure_str_keeps_bytes() -> None:
    assert unicode_helper.ensure_str(b"raw") == b"raw"


def test_biter_iterates_text_by_character() -> None:
    text: Any = "ab"
    characters: Any = list(unicode_helper.biter(text))
    assert characters == ["a", "b"]


def test_biter_iterates_bytes_as_single_byte_values() -> None:
    assert list(unicode_helper.biter(b"ab")) == [b"a", b"b"]


def test_callable_check() -> None:
    assert py3k_compat.is_callable(len) is True
    assert py3k_compat.is_callable(3) is False


def test_cpython_is_not_taken_for_ironpython() -> None:
    assert py3k_compat.is_ironpython is False


def test_execfile_runs_a_file_in_the_given_namespace(tmp_path: Path) -> None:
    script = tmp_path / "script.py"
    script.write_text("value = 6 * 7\n", encoding="utf-8")
    namespace: Dict[str, Any] = {}
    py3k_compat.execfile(str(script), namespace)
    assert namespace["value"] == 42


def test_execfile_keeps_globals_apart_from_a_separate_locals_dict(
    tmp_path: Path,
) -> None:
    script = tmp_path / "script.py"
    script.write_text("value = 1\n", encoding="utf-8")
    glob: Dict[str, Any] = {}
    loc: Dict[str, Any] = {}
    py3k_compat.execfile(str(script), glob, loc)
    assert loc == {"value": 1}
    assert "value" not in glob


def test_execfile_reads_utf8(tmp_path: Path) -> None:
    script = tmp_path / "script.py"
    script.write_text("text = 'é'\n", encoding="utf-8")
    namespace: Dict[str, Any] = {}
    py3k_compat.execfile(str(script), namespace)
    assert namespace["text"] == "é"


def test_error_classes_form_a_hierarchy() -> None:
    assert issubclass(GetSetError, ReadlineError)
    assert issubclass(ReadlineError, Exception)
