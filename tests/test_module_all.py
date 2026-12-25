"""Every module declares its interface in ``__all__``, and star imports lose nothing.

``__all__`` lists the interface of a module: what the other modules of the
package take from it, what the documentation describes and what other
projects are known to import. With ``__all__``, ``from module import *``
copies only the names it lists, so the names which a star import gave before
and which ``public_names.json`` records stay in it until 4.0, in a second
literal list, which type checkers can read. Deprecated names are not in it.
"""

import ast
import importlib
import json
from pathlib import Path
from typing import Dict, List, Set

import pytest

from tests.test_public_names import SNAPSHOT, module_names

SRC = Path(__file__).parent.parent / "src"

# Modules which had __all__ before the snapshot: their star imports are as
# they were.
HAD_ALL = {
    "readline",
    "pyreadline3.clipboard",
    "pyreadline3.clipboard.api",
    "pyreadline3.keysyms",
    "pyreadline3.keysyms.api",
    "pyreadline3.logger",
    "pyreadline3.modes",
}


def source_files() -> List[str]:
    """Return every module of the package, also those which import only on
    IronPython."""
    files = [SRC / "readline.py"]
    for path in sorted((SRC / "pyreadline3").rglob("*.py")):
        if (path.parent / "__init__.py").exists():
            files.append(path)
    return [path.relative_to(SRC).as_posix() for path in files]


def assigns_all(path: Path) -> bool:
    for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
        targets: List[ast.expr] = []
        if isinstance(node, ast.Assign):
            targets = node.targets
        elif isinstance(node, ast.AnnAssign):
            targets = [node.target]
        if any(isinstance(t, ast.Name) and t.id == "__all__" for t in targets):
            return True
    return False


@pytest.mark.parametrize("name", source_files())
def test_every_module_declares_all(name: str) -> None:
    assert assigns_all(SRC / name)


@pytest.mark.parametrize("name", module_names())
def test_every_name_in_all_exists(name: str) -> None:
    module = importlib.import_module(name)
    names: List[str] = module.__all__
    assert len(names) == len(set(names))
    assert [n for n in names if n not in vars(module)] == []


@pytest.mark.parametrize("name", module_names())
def test_deprecated_names_are_not_in_all(name: str) -> None:
    module = importlib.import_module(name)
    moved: Set[str] = set(getattr(module, "_MOVED", {}))
    assert moved & set(module.__all__) == set()


@pytest.mark.parametrize("name", sorted(set(module_names()) - HAD_ALL))
def test_star_import_keeps_every_recorded_name(name: str) -> None:
    recorded = json.loads(SNAPSHOT.read_text(encoding="utf-8"))[name]
    kept = {n for n, origin in recorded.items() if "(deprecated" not in origin}
    namespace: Dict[str, object] = {}
    exec(f"from {name} import *", namespace)
    assert sorted(kept - namespace.keys()) == []
