"""Inside the package, every import of the package is relative.

A module of ``pyreadline3`` imports the modules of its own package and
every other subpackage relatively: ``from .ansi_state import AnsiState``,
``from ..logger import log``, ``from . import clipboard``. It never
imports ``pyreadline3.x`` by its full name. Only the package itself may
be imported by name, ``import pyreadline3``, to read an attribute when it
is needed. Files outside a package, such as ``src/readline.py`` and the
example ``configuration/startup.py``, keep full names.
"""

import ast
from collections.abc import Iterator
from pathlib import Path

SRC = Path(__file__).resolve().parent.parent / "src"


def breaks(source: str) -> Iterator[str]:
    """Yield a line for each import of ``source`` which breaks the rule."""
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.ImportFrom) and node.level == 0:
            module = node.module or ""
            if module.split(".")[0] == "pyreadline3":
                yield f"{node.lineno}: from {module} import, not relative"
        elif isinstance(node, ast.Import):
            for alias in node.names:
                if alias.name.startswith("pyreadline3."):
                    yield f"{node.lineno}: import {alias.name}, not relative"


def package_modules() -> Iterator[Path]:
    for path in sorted((SRC / "pyreadline3").rglob("*.py")):
        if (path.parent / "__init__.py").exists():
            yield path


def all_breaks() -> list[str]:
    found: list[str] = []
    for path in package_modules():
        where = path.relative_to(SRC).as_posix()
        source = path.read_text(encoding="utf-8")
        found.extend(f"{where}:{line}" for line in breaks(source))
    return found


def test_every_import_of_the_package_inside_it_is_relative() -> None:
    assert all_breaks() == []


def test_the_rule_finds_a_full_name_in_a_from_import() -> None:
    assert list(breaks("from pyreadline3.logger import log\n")) == [
        "1: from pyreadline3.logger import, not relative"
    ]
    assert list(breaks("from pyreadline3 import clipboard\n")) == [
        "1: from pyreadline3 import, not relative"
    ]


def test_the_rule_finds_a_full_name_in_an_import() -> None:
    assert list(breaks("import pyreadline3.lineeditor.lineobj as lineobj\n")) == [
        "1: import pyreadline3.lineeditor.lineobj, not relative"
    ]


def test_the_rule_allows_relative_imports_and_the_package_itself() -> None:
    source = "import pyreadline3\nfrom . import clipboard\nfrom ..logger import log\n"
    assert list(breaks(source)) == []


def test_the_rule_skips_files_outside_a_package() -> None:
    names = [path.name for path in package_modules()]
    assert "rlmain.py" in names
    assert "startup.py" not in names
    assert Path("src/readline.py").resolve() not in {
        p.resolve() for p in package_modules()
    }
