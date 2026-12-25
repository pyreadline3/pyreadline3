"""Every module declares its interface in ``__all__``, and star imports lose nothing.

``__all__`` lists the interface of a module: what the other modules of the
package take from it, what the documentation describes and what other
projects are known to import. With ``__all__``, ``from module import *``
copies only the names it lists, so the names which a star import gave before
and which ``public_names.json`` records stay in it until 4.0, in a second
literal list, which type checkers can read. Deprecated names are not in it,
except in a shim.

A shim is an old module whose whole content moved: it defines nothing of its
own besides ``_MOVED`` and ``__all__``, only dunders and the imports which
serve ``_MOVED`` (``typing`` and ``_moved_names``). Its ``__all__`` lists the
moved names which its star import gave before, so that the star import still
gives them, each with its ``DeprecationWarning``, until 4.0.
"""

import ast
import importlib
import json
import warnings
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


#: The names a shim has besides dunders.
SHIM_NAMES = {"_MOVED", "_moved_names", "typing"}


def is_shim(module: object) -> bool:
    """Tell whether the module is a shim: everything in it moved."""
    names = {n for n in vars(module) if not n.startswith("__")}
    return "_MOVED" in names and names <= SHIM_NAMES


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
    served = set(getattr(module, "_MOVED", {})) if is_shim(module) else set()
    assert [n for n in names if n not in vars(module) and n not in served] == []


@pytest.mark.parametrize("name", module_names())
def test_deprecated_names_are_not_in_all(name: str) -> None:
    module = importlib.import_module(name)
    moved: Set[str] = set(getattr(module, "_MOVED", {}))
    if not is_shim(module):
        assert moved & set(module.__all__) == set()


SHIMS = [name for name in module_names() if is_shim(importlib.import_module(name))]


def test_the_shims_are_found() -> None:
    assert "pyreadline3.console.ansi" in SHIMS


@pytest.mark.parametrize("name", SHIMS)
def test_a_star_import_of_a_shim_warns_for_each_name(name: str) -> None:
    module = importlib.import_module(name)
    names: List[str] = module.__all__
    assert set(names) <= set(module._MOVED)
    namespace: Dict[str, object] = {}
    with warnings.catch_warnings(record=True) as got:
        warnings.simplefilter("always")
        exec(f"from {name} import *", namespace)
    assert {n for n in namespace if not n.startswith("__")} == set(names)
    assert sorted(str(w.message).split(" ")[0] for w in got) == sorted(
        f"{name}.{n}" for n in names
    )
    assert all(w.category is DeprecationWarning for w in got)


@pytest.mark.parametrize("name", sorted(set(module_names()) - HAD_ALL))
def test_star_import_keeps_every_recorded_name(name: str) -> None:
    recorded = json.loads(SNAPSHOT.read_text(encoding="utf-8"))[name]
    kept = {n for n, origin in recorded.items() if "(deprecated" not in origin}
    namespace: Dict[str, object] = {}
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", DeprecationWarning)  # shims warn
        exec(f"from {name} import *", namespace)
    assert sorted(kept - namespace.keys()) == []
