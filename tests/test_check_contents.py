"""The distributions hold the package and nothing else.

``.github/scripts/check_contents.py`` checks the built wheel and source
distribution: ``make check-contents``, in the quality and publish workflows.
These tests check the script, and that the build settings keep the docs and
the workflows out of the source distribution, which holds the tests.
"""

import importlib.util
import io
import tarfile
import zipfile
from pathlib import Path
from types import ModuleType
from typing import Dict

import pytest

ROOT = Path(__file__).resolve().parent.parent

PACKAGE = {
    "readline.py": "",
    "pyreadline3/__init__.py": "",
    "pyreadline3/py.typed": "",
    "pyreadline3/configuration/pyreadlineconfig.ini": "",
}


def load_script() -> ModuleType:
    path = ROOT / ".github" / "scripts" / "check_contents.py"
    spec = importlib.util.spec_from_file_location("check_contents", path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


SCRIPT = load_script()


def make_wheel(tmp_path: Path, files: Dict[str, str]) -> Path:
    wheel = tmp_path / "pyreadline3-0-py3-none-any.whl"
    with zipfile.ZipFile(wheel, "w") as archive:
        for name, data in files.items():
            archive.writestr(name, data)
    return wheel


def make_sdist(tmp_path: Path, files: Dict[str, str]) -> Path:
    sdist = tmp_path / "pyreadline3-0.tar.gz"
    with tarfile.open(sdist, "w:gz") as archive:
        for name, text in files.items():
            data = text.encode()
            info = tarfile.TarInfo(f"pyreadline3-0/{name}")
            info.size = len(data)
            archive.addfile(info, io.BytesIO(data))
    return sdist


SDIST = {
    "PKG-INFO": "",
    "pyproject.toml": "",
    "README.md": "",
    "LICENSE.md": "",
    ".gitignore": "",
    "tests/__init__.py": "",
    "tests/terminal/conftest.py": "",
    **{f"src/{name}": data for name, data in PACKAGE.items()},
}


@pytest.mark.parametrize(
    ("name", "allowed"),
    [
        ("readline.py", True),
        ("pyreadline3/rlmain.py", True),
        ("pyreadline3/console/console.py", True),
        ("pyreadline3/py.typed", True),
        ("pyreadline3/configuration/pyreadlineconfig.ini", True),
        ("pyreadline3/__pycache__/rlmain.cpython-313.pyc", False),
        ("pyreadline3/__pycache__/rlmain.py", False),
        ("pyreadline3/notes.txt", False),
        ("tests/test_vi.py", False),
        ("conftest.py", False),
    ],
)
def test_the_script_tells_package_files(name: str, allowed: bool) -> None:
    assert SCRIPT.is_package_file(name) is allowed


def test_the_script_passes_a_wheel_of_the_package(tmp_path: Path) -> None:
    files = {**PACKAGE, "pyreadline3-0.dist-info/METADATA": "Name: x\n"}
    assert SCRIPT.problems(make_wheel(tmp_path, files)) == []


def test_the_script_passes_an_sdist_of_the_package(tmp_path: Path) -> None:
    sdist = make_sdist(tmp_path, SDIST)
    assert SCRIPT.problems(sdist) == []
    assert SCRIPT.main([str(sdist)]) == 0


def test_the_script_finds_docs_and_caches_in_an_sdist(tmp_path: Path) -> None:
    files = {
        **SDIST,
        "docs/conf.py": "",
        "tests/__pycache__/common.cpython-313.pyc": "",
        ".github/workflows/tests.yml": "",
    }
    sdist = make_sdist(tmp_path, files)
    assert SCRIPT.problems(sdist) == [
        "not part of the package: docs/conf.py",
        "not part of the package: tests/__pycache__/common.cpython-313.pyc",
        "not part of the package: .github/workflows/tests.yml",
    ]
    assert SCRIPT.main([str(sdist)]) == 1


def test_the_script_finds_files_outside_the_package_in_a_wheel(
    tmp_path: Path,
) -> None:
    files = {**PACKAGE, "tests/__init__.py": "", "README.md": ""}
    assert SCRIPT.problems(make_wheel(tmp_path, files)) == [
        "not part of the package: tests/__init__.py",
        "not part of the package: README.md",
    ]


@pytest.mark.parametrize("missing", sorted(PACKAGE))
def test_the_script_finds_a_missing_file_of_the_package(
    tmp_path: Path, missing: str
) -> None:
    files = {name: data for name, data in PACKAGE.items() if name != missing}
    assert SCRIPT.problems(make_wheel(tmp_path, files)) == [f"missing: {missing}"]
    sdist = make_sdist(
        tmp_path,
        {name: data for name, data in SDIST.items() if name != f"src/{missing}"},
    )
    assert SCRIPT.problems(sdist) == [f"missing: {missing}"]


def test_the_script_finds_a_missing_build_file_in_an_sdist(tmp_path: Path) -> None:
    files = {name: data for name, data in SDIST.items() if name != "pyproject.toml"}
    assert SCRIPT.problems(make_sdist(tmp_path, files)) == ["missing: pyproject.toml"]


def test_the_build_settings_include_the_package_only() -> None:
    text = (ROOT / "pyproject.toml").read_text(encoding="utf-8")
    section = text.split("[tool.hatch.build.targets.sdist]")[1].split("\n[")[0]
    lines = [line.strip() for line in section.splitlines()]
    package = '"src/pyreadline3", "src/readline.py", "tests", "README.md", "LICENSE.md"'
    assert [line for line in lines if line and not line.startswith("#")] == [
        f"only-include = [{package}]"
    ]
