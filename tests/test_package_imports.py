"""Code outside a subpackage imports from the subpackage itself.

A subpackage of ``pyreadline3``, such as ``pyreadline3.console``, is the
interface of the modules inside it. Code which is not inside the subpackage
imports a name which the subpackage exports from the subpackage:
``from pyreadline3.console import AnsiState``, not
``from pyreadline3.console.ansi_state import AnsiState``. Names which the
subpackage does not export, or which are not in its ``__all__`` when it has
one, still import from their modules.
"""

import ast
import importlib
import warnings
from pathlib import Path
from typing import Iterator, List, Optional, Tuple

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "src"


def module_name(path: Path) -> Tuple[str, str]:
    """Return the name of the module at ``path`` and of its package."""
    base = SRC if SRC in path.parents else ROOT
    parts = list(path.relative_to(base).with_suffix("").parts)
    if parts[-1] == "__init__":
        parts.pop()
        return ".".join(parts), ".".join(parts)
    return ".".join(parts), ".".join(parts[:-1])


def is_package(name: str) -> bool:
    return SRC.joinpath(*name.split("."), "__init__.py").exists()


def imported_module(node: ast.ImportFrom, package: str) -> str:
    """Return the absolute name of the module ``node`` imports from."""
    if not node.level:
        return node.module or ""
    parts = package.split(".")
    parts = parts[: len(parts) - node.level + 1]
    return ".".join(parts + ([node.module] if node.module else []))


def own_name(module: str, name: str) -> object:
    """Return ``name`` of ``module`` without the module's ``__getattr__``."""
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", DeprecationWarning)
        try:
            found = importlib.import_module(module)
        except ImportError:  # IronPython modules need clr
            return None
    return vars(found).get(name)


def exported(package: str, name: str) -> object:
    """Return ``name`` if ``package`` exports it: in its ``__all__``, if any."""
    names = own_name(package, "__all__")
    if isinstance(names, (list, tuple)) and name not in names:
        return None
    return own_name(package, name)


def better_place(importer: str, module: str, name: str) -> Optional[str]:
    """Return the subpackage to import ``name`` from instead of ``module``."""
    value = own_name(module, name)
    if value is None:
        return None
    parts = module.split(".")
    for end in range(2, len(parts)):
        package = ".".join(parts[:end])
        if not is_package(package) or f"{importer}.".startswith(f"{package}."):
            continue
        if exported(package, name) is value:
            return package
    return None


def python_files() -> Iterator[Path]:
    yield from sorted(SRC.rglob("*.py"))
    yield from sorted((ROOT / "tests").rglob("*.py"))


def imports_from_inside() -> List[str]:
    found: List[str] = []
    for path in python_files():
        importer, package = module_name(path)
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            if not isinstance(node, ast.ImportFrom):
                continue
            module = imported_module(node, package)
            if not module.startswith("pyreadline3."):
                continue
            for alias in node.names:
                if alias.name == "*":
                    continue
                place = better_place(importer, module, alias.name)
                if place is not None:
                    where = path.relative_to(ROOT).as_posix()
                    found.append(
                        f"{where}:{node.lineno}: import {alias.name} from {place}"
                    )
    return found


def test_code_outside_a_subpackage_imports_from_the_subpackage() -> None:
    assert imports_from_inside() == []


def test_the_rule_finds_an_import_from_inside() -> None:
    assert (
        better_place("tests.example", "pyreadline3.console.ansi_state", "AnsiState")
        == "pyreadline3.console"
    )


def test_the_rule_allows_imports_inside_the_subpackage() -> None:
    importer = "pyreadline3.console.console"
    module = "pyreadline3.console.ansi_state"
    assert better_place(importer, module, "AnsiState") is None


def test_the_rule_allows_names_the_subpackage_does_not_export() -> None:
    module = "pyreadline3.console.ansi_writer"
    assert better_place("tests.example", module, "write_color") is None


def test_the_rule_allows_the_subpackage_to_import_from_its_modules() -> None:
    module = "pyreadline3.console.ansi_state"
    assert better_place("pyreadline3.console", module, "AnsiState") is None
