"""Rules for every file of the repository.

* No text file has more than 300 lines.
* A Python module defines at most one class, enums and exceptions included.
* Every file sorts its imports: no file is exempt from ruff's rule I001.
* A module of the package which defines one class is named after it, in snake
  case: ``AnsiState`` lives in ``ansi_state.py``.

Files which broke the rules before they were enforced are listed below with
their present size. The lists only shrink: such a file may not grow, its
number is lowered when it shrinks, and its entry is removed as soon as the
file no longer breaks the rule. Never add a file to a list and never raise a
number: split the file instead.
"""

import ast
import re
import subprocess
from pathlib import Path
from typing import Dict, Iterator, List, Optional

import pytest

ROOT = Path(__file__).resolve().parent.parent

MAX_LINES = 300
MAX_CLASSES = 1

#: Files which are generated, and so not written by hand.
EXEMPT = frozenset({"uv.lock", "tests/public_names.json"})

# BEGIN GRANDFATHERED LINES
GRANDFATHERED_LINES: Dict[str, int] = {
    "pyproject.toml": 313,
    "src/pyreadline3/console/console.py": 865,
    "src/pyreadline3/console/ironpython_console.py": 457,
    "src/pyreadline3/lineeditor/lineobj.py": 760,
    "src/pyreadline3/modes/base_mode.py": 592,
    "src/pyreadline3/modes/emacs_mode.py": 545,
    "src/pyreadline3/modes/not_emacs_mode.py": 619,
    "src/pyreadline3/modes/vi.py": 1251,
    "src/pyreadline3/rlmain.py": 637,
}
# END GRANDFATHERED LINES

# BEGIN GRANDFATHERED CLASSES
GRANDFATHERED_CLASSES: Dict[str, int] = {
    "src/pyreadline3/console/console.py": 2,
    "src/pyreadline3/console/ironpython_console.py": 2,
    "src/pyreadline3/lineeditor/lineobj.py": 4,
    "src/pyreadline3/modes/vi.py": 2,
    "src/pyreadline3/rlmain.py": 2,
}
# END GRANDFATHERED CLASSES

#: Modules of the package whose one class has another name.
GRANDFATHERED_NAMES: Dict[str, str] = {}


def repository_files() -> List[Path]:
    """Return the files of the repository which are not ignored by git.

    Tracked files and new files are both listed, so that a file is checked
    before it is added.
    """
    if not (ROOT / ".git").exists():
        pytest.skip("not a git checkout, as in a source distribution")
    listed = subprocess.run(
        ["git", "ls-files", "-co", "--exclude-standard", "-z"],
        cwd=ROOT,
        check=True,
        stdout=subprocess.PIPE,
    ).stdout
    names = sorted(set(listed.decode("utf-8").split("\0")) - {""})
    return [ROOT / name for name in names if (ROOT / name).is_file()]


def relative(path: Path) -> str:
    """Return the path as it is written in the lists: relative, with slashes."""
    return path.relative_to(ROOT).as_posix()


def count_lines(path: Path) -> Optional[int]:
    """Return the number of lines of a text file, or None for a binary file."""
    data = path.read_bytes()
    if b"\0" in data:
        return None
    try:
        data.decode("utf-8")
    except UnicodeDecodeError:
        return None
    return len(data.splitlines())


def _classes_in(body: List[ast.stmt]) -> Iterator[ast.ClassDef]:
    """Yield the classes of a block and of the blocks nested in it.

    Statements such as ``if`` and ``try`` are searched. A class inside a
    class or a function is not yielded: it is part of that one.
    """
    for node in body:
        if isinstance(node, ast.ClassDef):
            yield node
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        else:
            for field in ("body", "orelse", "finalbody"):
                yield from _classes_in(getattr(node, field, []))
            for handler in getattr(node, "handlers", []):
                yield from _classes_in(handler.body)


def count_classes(path: Path) -> int:
    """Return the number of classes which a Python module defines."""
    tree = ast.parse(path.read_bytes(), filename=str(path))
    return sum(1 for _ in _classes_in(tree.body))


def line_counts() -> Dict[str, int]:
    """Return the size of every text file which has too many lines."""
    sizes = {}
    for path in repository_files():
        name = relative(path)
        if name in EXEMPT:
            continue
        lines = count_lines(path)
        if lines is not None and lines > MAX_LINES:
            sizes[name] = lines
    return sizes


def class_counts() -> Dict[str, int]:
    """Return the number of classes of every module which has too many."""
    counts = {}
    for path in repository_files():
        if path.suffix == ".py":
            classes = count_classes(path)
            if classes > MAX_CLASSES:
                counts[relative(path)] = classes
    return counts


def check_against(
    found: Dict[str, int], grandfathered: Dict[str, int], rule: str
) -> List[str]:
    """Return the problems of the sizes found against the list of the old ones."""
    problems = []
    for name, size in sorted(found.items()):
        allowed = grandfathered.get(name)
        if allowed is None:
            problems.append(f"{name}: {size} breaks the rule: {rule}")
        elif size > allowed:
            problems.append(f"{name}: {size} is more than the {allowed} of before")
        elif size < allowed:
            problems.append(f"{name}: smaller now, lower its number to {size}")
    for name in sorted(grandfathered):
        if name not in found:
            problems.append(
                f"{name}: no longer breaks the rule, remove it from the list"
            )
    return problems


def test_no_file_has_more_than_300_lines() -> None:
    """A file is split before it grows past 300 lines."""
    problems = check_against(
        line_counts(), GRANDFATHERED_LINES, f"more than {MAX_LINES} lines"
    )
    assert not problems, "\n".join(problems)


def test_no_module_defines_more_than_one_class() -> None:
    """A module defines one class, an enum or an exception included."""
    problems = check_against(
        class_counts(), GRANDFATHERED_CLASSES, f"more than {MAX_CLASSES} class"
    )
    assert not problems, "\n".join(problems)


def test_no_file_is_exempt_from_sorting_its_imports() -> None:
    exempt = [
        relative(path)
        for path in repository_files()
        if path.suffix in (".py", ".toml")
        and any(
            marker in path.read_text(encoding="utf-8")
            for marker in ('"I001"', "noqa: I001", "isort: skip", "isort: off")
        )
        and path.name != "test_repository_rules.py"
    ]
    assert exempt == []


def snake_case(name: str) -> str:
    """Return a class name in snake case: ``AnsiState`` gives ``ansi_state``."""
    name = re.sub(r"([A-Z]+)([A-Z][a-z])", r"\1_\2", name)
    return re.sub(r"([a-z0-9])([A-Z])", r"\1_\2", name).lower()


def misnamed_modules() -> Dict[str, str]:
    """Return the modules of the package named otherwise than their one class."""
    found = {}
    for path in repository_files():
        name = relative(path)
        if path.suffix == ".py" and name.startswith("src/"):
            tree = ast.parse(path.read_bytes(), filename=str(path))
            classes = [node.name for node in _classes_in(tree.body)]
            if len(classes) == 1 and snake_case(classes[0]) != path.stem:
                found[name] = classes[0]
    return found


def test_snake_case_of_class_names() -> None:
    assert snake_case("AnsiState") == "ansi_state"
    assert snake_case("SMALL_RECT") == "small_rect"
    assert snake_case("baseconsole") == "baseconsole"
    assert snake_case("NotAWordError") == "not_a_word_error"


def test_a_class_module_is_named_after_its_class() -> None:
    """A module of the package with one class has its name, in snake case."""
    problems = [
        f"{name}: name it {snake_case(cls)}.py, after its class {cls}"
        for name, cls in sorted(misnamed_modules().items())
        if GRANDFATHERED_NAMES.get(name) != cls
    ]
    problems += [
        f"{name}: named after its class now, remove it from the list"
        for name in sorted(GRANDFATHERED_NAMES)
        if name not in misnamed_modules()
    ]
    assert not problems, "\n".join(problems)


def test_this_file_follows_its_own_rules() -> None:
    """The checks themselves are small and define no class."""
    assert count_classes(Path(__file__)) == 0
    assert (count_lines(Path(__file__)) or 0) <= MAX_LINES


def test_lists_name_files_which_exist() -> None:
    """An entry of a list for a file which is gone is removed with it."""
    names = {relative(path) for path in repository_files()}
    listed = set(GRANDFATHERED_LINES) | set(GRANDFATHERED_CLASSES)
    gone = sorted((listed | set(GRANDFATHERED_NAMES)) - names)
    assert not gone, f"remove from the lists: {', '.join(gone)}"
