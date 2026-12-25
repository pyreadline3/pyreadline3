"""Every module declares its interface in ``__all__``, and star imports give only it.

``__all__`` lists the interface of a module: what the other modules of the
package take from it, what the documentation describes and what other
projects are known to import. ``from module import *`` copies only the names
it lists; every other name is imported by its name.
"""

import ast
import importlib
from pathlib import Path

import pytest

from tests.test_public_names import module_names

SRC = Path(__file__).parent.parent / "src"

# What a star import of readline gave in 3.8.1.
READLINE = {
    "GetOutputFile",
    "add_history",
    "backend",
    "callback_handler_install",
    "callback_handler_remove",
    "callback_read_char",
    "clear_history",
    "get_begidx",
    "get_completer",
    "get_completer_delims",
    "get_current_history_length",
    "get_endidx",
    "get_history_item",
    "get_history_length",
    "get_line_buffer",
    "insert_text",
    "parse_and_bind",
    "read_history_file",
    "read_init_file",
    "redisplay",
    "rl",
    "set_completer",
    "set_completer_delims",
    "set_history_length",
    "set_pre_input_hook",
    "set_startup_hook",
    "write_history_file",
}


def source_files() -> list[str]:
    """Return every module of the package."""
    files = [SRC / "readline.py"]
    for path in sorted((SRC / "pyreadline3").rglob("*.py")):
        if (path.parent / "__init__.py").exists():
            files.append(path)
    return [path.relative_to(SRC).as_posix() for path in files]


def assigns_all(path: Path) -> bool:
    for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
        targets: list[ast.expr] = []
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
    names: list[str] = module.__all__
    assert len(names) == len(set(names))
    served = set(getattr(module, "_MOVED", {}))  # with a DeprecationWarning
    assert [n for n in names if n not in vars(module) and n not in served] == []


def assignments_to_all(path: Path) -> int:
    """Count ``__all__ = ...`` and ``__all__ += ...``."""
    nodes = ast.walk(ast.parse(path.read_text(encoding="utf-8")))
    targets: list[ast.expr] = []
    for node in nodes:
        if isinstance(node, ast.Assign):
            targets += node.targets
        elif isinstance(node, (ast.AnnAssign, ast.AugAssign)):
            targets.append(node.target)
    return sum(isinstance(t, ast.Name) and t.id == "__all__" for t in targets)


@pytest.mark.parametrize("name", source_files())
def test_the_interface_is_one_list(name: str) -> None:
    """No second list keeps other names for star imports, as 3.x had."""
    if name != "pyreadline3/_types.py":  # for the type checker only
        assert assignments_to_all(SRC / name) == 1


# A star import of an old place warns; ``test_moved_names`` checks that.
@pytest.mark.filterwarnings("ignore:.* will be removed in 5.0:DeprecationWarning")
@pytest.mark.parametrize(
    "module, name",
    [
        ("pyreadline3", "Readline"),
        ("pyreadline3.console", "getconsole"),
        ("pyreadline3.console.console", "ensure_unicode"),
        ("pyreadline3.keysyms.win32_constants", "VK_RETURN"),
        ("pyreadline3.modes.vi", "vi_is_word"),
        ("pyreadline3.rlmain", "BaseReadline"),
    ],
)
def test_another_name_is_imported_by_its_name_only(module: str, name: str) -> None:
    star: dict[str, object] = {}
    exec(f"from {module} import *", star)
    assert name not in star
    exec(f"from {module} import {name}", {})


def test_a_star_import_of_readline_is_as_in_3_x() -> None:
    star: dict[str, object] = {}
    exec("from readline import *", star)
    assert star.keys() - {"__builtins__"} == READLINE
