"""Every text file has Windows line endings, CRLF, and git stores it with LF.

pyreadline3 runs only on Windows. ``.gitattributes`` checks every text file
out with CRLF, on any machine, so the distributions built from a checkout
have CRLF too: ``.github/scripts/check_line_endings.py`` checks them. The
``Makefile`` keeps LF, for GNU make on the Linux runners.
"""

import importlib.util
import io
import subprocess
import tarfile
import zipfile
from pathlib import Path
from types import ModuleType
from typing import List

import pytest

ROOT = Path(__file__).resolve().parent.parent
LF_FILES = {"Makefile"}


def load_script() -> ModuleType:
    path = ROOT / ".github" / "scripts" / "check_line_endings.py"
    spec = importlib.util.spec_from_file_location("check_line_endings", path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


SCRIPT = load_script()


def git(*args: str) -> str:
    if not (ROOT / ".git").exists():
        pytest.skip("not a git checkout, as in a source distribution")
    return subprocess.run(
        ["git", *args], cwd=ROOT, check=True, stdout=subprocess.PIPE
    ).stdout.decode("utf-8")


def test_gitattributes_checks_text_files_out_with_crlf() -> None:
    lines = (ROOT / ".gitattributes").read_text(encoding="utf-8").splitlines()
    assert "* text=auto eol=crlf" in lines
    assert "Makefile text eol=lf" in lines


def test_git_stores_every_text_file_with_lf() -> None:
    wrong: List[str] = []
    for entry in git("ls-files", "--eol", "-z").split("\0"):
        if entry:
            info, name = entry.split("\t", 1)
            stored = info.split()[0]
            if stored not in ("i/lf", "i/none", "i/-text"):
                wrong.append(f"{name}: {stored}")
    assert wrong == []


def test_every_text_file_of_the_checkout_ends_its_lines_with_crlf() -> None:
    names = git("ls-files", "-co", "--exclude-standard", "-z").split("\0")
    wrong: List[str] = []
    for name in sorted(set(names) - {""}):
        path = ROOT / name
        if not path.is_file():
            continue
        data = path.read_bytes()
        if name in LF_FILES:
            if b"\r" in data:
                wrong.append(f"{name}: not LF")
        elif not SCRIPT.ends_lines_with_crlf(data):
            wrong.append(f"{name}: not CRLF")
    assert wrong == []


@pytest.mark.parametrize(
    "data, crlf",
    [
        (b"", True),
        (b"one line", True),
        (b"a\r\nb\r\n", True),
        (b"a\nb\n", False),
        (b"a\r\nb\n", False),
        (b"a\rb\r\n", False),
        (b"\0binary\n", True),
        (b"\xff\xfe\n", True),
    ],
)
def test_the_script_tells_crlf_text(data: bytes, crlf: bool) -> None:
    assert SCRIPT.ends_lines_with_crlf(data) is crlf


@pytest.mark.parametrize(
    "name, generated",
    [
        ("pyreadline3-3.5.8.dist-info/METADATA", True),
        ("pyreadline3-3.5.8/PKG-INFO", True),
        ("pyreadline3-3.5.8/Makefile", True),
        ("pyreadline3/__init__.py", False),
        ("pyreadline3-3.5.8/src/pyreadline3/rlmain.py", False),
        ("readline.py", False),
    ],
)
def test_the_script_skips_files_of_the_build_tool(name: str, generated: bool) -> None:
    assert SCRIPT.is_generated(name) is generated


def test_the_script_finds_lf_in_a_wheel(tmp_path: Path) -> None:
    wheel = tmp_path / "pyreadline3-0-py3-none-any.whl"
    with zipfile.ZipFile(wheel, "w") as archive:
        archive.writestr("readline.py", "import sys\r\n")
        archive.writestr("pyreadline3/rlmain.py", "import sys\n")
        archive.writestr("pyreadline3-0.dist-info/METADATA", "Name: x\n")
    assert SCRIPT.wrong_files(wheel) == ["pyreadline3/rlmain.py"]
    assert SCRIPT.main([str(wheel)]) == 1


def test_the_script_passes_a_crlf_sdist(tmp_path: Path) -> None:
    sdist = tmp_path / "pyreadline3-0.tar.gz"
    with tarfile.open(sdist, "w:gz") as archive:
        for name, data in [
            ("pyreadline3-0/PKG-INFO", b"Name: x\n"),
            ("pyreadline3-0/Makefile", b"all:\n"),
            ("pyreadline3-0/src/readline.py", b"import sys\r\n"),
        ]:
            info = tarfile.TarInfo(name)
            info.size = len(data)
            archive.addfile(info, io.BytesIO(data))
    assert SCRIPT.wrong_files(sdist) == []
    assert SCRIPT.main([str(sdist)]) == 0
