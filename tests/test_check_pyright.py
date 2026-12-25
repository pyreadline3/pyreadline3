"""``.github/scripts/check_pyright.py`` compares pyright with the registry."""

import importlib.util
from collections import Counter
from pathlib import Path
from types import ModuleType
from typing import Any, Dict, List

import pytest

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / ".github" / "scripts" / "check_pyright.py"
FILE = "src/pyreadline3/a.py"

# The source distribution holds the tests, but not the scripts.
pytestmark = pytest.mark.skipif(not SCRIPT.exists(), reason="needs the repository")


@pytest.fixture(name="script")
def load_script() -> ModuleType:
    spec = importlib.util.spec_from_file_location("check_pyright", SCRIPT)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def diagnostics(count: int) -> List[Dict[str, Any]]:
    return [
        {
            "file": str(ROOT / FILE),
            "rule": "reportCallIssue",
            "message": "wrong",
            "range": {"start": {"line": line}},
        }
        for line in range(count)
    ]


def test_the_entries_of_the_registry_are_read(script: ModuleType) -> None:
    text = (
        "* ``reportA``, ``a.py``, 3 times: a reason\n"
        "* ``reportB``, ``a.py``: a reason\n"
        "* ``reportC``, ``a.py``:\n"
        "* ``PLW0603``, ``a.py``: not of pyright\n"
    )
    assert script.known_findings(text) == {
        ("reportA", "a.py"): 3,
        ("reportB", "a.py"): 1,
    }


def test_the_known_findings_pass(script: ModuleType) -> None:
    known = Counter({("reportCallIssue", FILE): 2})
    assert script.differences(diagnostics(2), known, ROOT) == []


def test_a_new_finding_is_reported_with_its_line(script: ModuleType) -> None:
    assert script.differences(diagnostics(1), Counter(), ROOT) == [
        f"{FILE}:1: wrong [reportCallIssue]",
        f"{FILE}: 1 reportCallIssue, 0 known",
    ]


def test_a_finding_which_is_gone_is_reported(script: ModuleType) -> None:
    known = Counter({("reportCallIssue", FILE): 2})
    (problem,) = script.differences(diagnostics(1), known, ROOT)
    assert problem.startswith(f"{FILE}: 1 reportCallIssue, not 2: lower the number")


def test_every_file_of_the_registry_exists(script: ModuleType) -> None:
    known = script.known_findings(script.REGISTRY.read_text(encoding="utf-8"))
    assert known
    assert [path for _, path in known if not (ROOT / path).exists()] == []
