"""The registry of the ignored findings is complete.

``docs/project/type-ignores.rst`` lists every ``# type: ignore`` of the package
and its tests, and every exemption from the newer rules of ruff, with its
reason. These tests compare it with the code, so an ignore cannot come without
a reason, and an entry cannot outlive its ignore.
"""

import ast
import io
import re
import tokenize
from collections import Counter
from pathlib import Path
from typing import Counter as CounterType
from typing import Iterator, List, Set, Tuple

import pytest

ROOT = Path(__file__).resolve().parent.parent
REGISTRY = ROOT / "docs" / "project" / "type-ignores.rst"

# The file, the function or class, and the ignored errors.
Ignore = Tuple[str, str, str]

COMMENT = re.compile(r"#\s*type:\s*ignore(?:\[([^\]]*)\])?")
ENTRY = re.compile(
    r"^\* ``([^`]+\.py)``, ``([^`]+)``, ``([^`]+)``(?:, (\d+) times)?: \S"
)

# The rules of ruff which came later than the code. The older ones are not listed.
LINT_RULE = r"\b(?:PGH|PLE|PLW|RUF)\d+"


def scope_of(tree: ast.Module, line: int) -> str:
    """The dotted name of the innermost function or class around the line."""
    names: List[str] = []
    body: List[ast.AST] = [tree]
    while body:
        node = body.pop()
        for child in ast.iter_child_nodes(node):
            last = getattr(child, "end_lineno", None) or 0
            if getattr(child, "lineno", last + 1) <= line <= last:
                if isinstance(
                    child, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)
                ):
                    names.append(child.name)
                body = [child]
                break
    return ".".join(names) or "-"


def ignores_in(name: str, source: str) -> Iterator[Ignore]:
    """Every type ignore of a module; one without a code has the code ``any``."""
    tree = ast.parse(source)
    for token in tokenize.generate_tokens(io.StringIO(source).readline):
        found = COMMENT.search(token.string) if token.type == tokenize.COMMENT else None
        if found:
            yield name, scope_of(tree, token.start[0]), found[1] or "any"


def ignores_in_the_code() -> CounterType[Ignore]:
    found: CounterType[Ignore] = Counter()
    for folder in ("src", "tests"):
        for path in sorted((ROOT / folder).rglob("*.py")):
            name = path.relative_to(ROOT).as_posix()
            found.update(ignores_in(name, path.read_text(encoding="utf-8")))
    return found


def ignores_in_the_registry() -> CounterType[Ignore]:
    listed: CounterType[Ignore] = Counter()
    for line in REGISTRY.read_text(encoding="utf-8").splitlines():
        entry = ENTRY.match(line)
        if entry:
            listed[(entry[1], entry[2], entry[3])] += int(entry[4] or 1)
    return listed


def test_every_type_ignore_is_in_the_registry_with_a_reason() -> None:
    missing = ignores_in_the_code() - ignores_in_the_registry()
    assert not missing, f"add them with a reason to {REGISTRY.name}: {dict(missing)}"


def test_the_registry_lists_no_type_ignore_which_is_gone() -> None:
    gone = ignores_in_the_registry() - ignores_in_the_code()
    assert not gone, f"remove them from {REGISTRY.name}: {dict(gone)}"


def test_every_type_ignore_names_the_error() -> None:
    assert [i for i in ignores_in_the_code() if i[2] == "any"] == []


def test_every_module_with_an_exemption_is_in_the_registry() -> None:
    settings = (ROOT / "pyproject.toml").read_text(encoding="utf-8")
    legacy = settings.split("# BEGIN LEGACY MYPY")[1].split("# END LEGACY MYPY")[0]
    text = REGISTRY.read_text(encoding="utf-8")
    modules = re.findall(r'"((?:pyreadline3|tests)\.[\w.]+|pyreadline3)"', legacy)
    assert modules
    missing = [
        m for m in modules if m.split(".")[0] != "tests" and f"``{m}``" not in text
    ]
    assert missing == []
    assert "``tests.*``" in text


def lint_exemptions_in_the_code() -> Set[Tuple[str, str]]:
    """The rule and the file of every exemption from the newer rules of ruff."""
    settings = (ROOT / "pyproject.toml").read_text(encoding="utf-8")
    found = {
        (code, path)
        for path, codes in re.findall(r'^"([^"]+)" = \[(.*)\]', settings, re.M)
        for code in re.findall(LINT_RULE, codes)
    }
    for folder in ("src", "tests", "scripts", ".github"):
        for path in sorted((ROOT / folder).rglob("*.py")):
            for comment in re.findall(r"# noqa:(.*)", path.read_text(encoding="utf-8")):
                name = path.relative_to(ROOT).as_posix()
                found.update((code, name) for code in re.findall(LINT_RULE, comment))
    return found


def test_the_registry_lists_the_exemptions_from_the_lint_rules() -> None:
    text = REGISTRY.read_text(encoding="utf-8")
    listed = set(re.findall(rf"^\* ``({LINT_RULE})``, ``([^`]+)``: \S", text, re.M))
    assert listed == lint_exemptions_in_the_code()


@pytest.mark.parametrize(
    ("source", "expected"),
    [
        ("x = 1  # type: ignore[misc]\n", [("m.py", "-", "misc")]),
        ("x = 1  # type: ignore\n", [("m.py", "-", "any")]),
        ("x = '# type: ignore[misc]'\n", []),
        (
            "class A:\n    def f(self):\n        return 1  # type: ignore[a, b]\n",
            [("m.py", "A.f", "a, b")],
        ),
        (
            "class A:\n    def f(self):  # type: ignore[misc]\n        pass\n",
            [("m.py", "A.f", "misc")],
        ),
    ],
)
def test_the_ignores_of_a_module_are_found(source: str, expected: List[Ignore]) -> None:
    assert list(ignores_in("m.py", source)) == expected
