#!/usr/bin/env python3
"""Check the types with pyright, apart from the findings which are known.

``docs/project/type-ignores.rst`` lists the known findings, by rule and file,
with their number and the reason. This script runs pyright and fails when it
finds more than that, or less, so a new finding is fixed or gets a reason, and
an entry goes when its finding does::

    python .github/scripts/check_pyright.py

``pyrightconfig.json`` says what pyright checks.
"""

import json
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path
from typing import Any, Dict, List, Tuple
from typing import Counter as CounterType

ROOT = Path(__file__).resolve().parent.parent.parent
REGISTRY = ROOT / "docs" / "project" / "type-ignores.rst"

# The rule and the file.
Finding = Tuple[str, str]

ENTRY = re.compile(r"^\* ``(report\w+)``, ``([^`]+)``(?:, (\d+) times)?: \S", re.M)


def known_findings(registry: str) -> CounterType[Finding]:
    """Read the findings which the registry lists, with their number."""
    return Counter({(m[1], m[2]): int(m[3] or 1) for m in ENTRY.finditer(registry)})


def finding_of(diagnostic: Dict[str, Any], root: Path) -> Finding:
    """Give the rule and the file of a diagnostic; a syntax error has no rule."""
    path = Path(diagnostic["file"]).resolve().relative_to(root).as_posix()
    return diagnostic.get("rule", "syntax"), path


def differences(
    diagnostics: List[Dict[str, Any]], known: CounterType[Finding], root: Path
) -> List[str]:
    """List the findings of a pair which has too many, and the pairs with less."""
    found = Counter(finding_of(d, root) for d in diagnostics)
    lines = []
    for diagnostic in diagnostics:
        pair = finding_of(diagnostic, root)
        if found[pair] > known[pair]:
            line = diagnostic["range"]["start"]["line"] + 1
            lines.append(f"{pair[1]}:{line}: {diagnostic['message']} [{pair[0]}]")
    for pair in sorted(found):
        if found[pair] > known[pair]:
            lines.append(f"{pair[1]}: {found[pair]} {pair[0]}, {known[pair]} known")
    for pair in sorted(known):
        if found[pair] < known[pair]:
            lines.append(
                f"{pair[1]}: {found[pair]} {pair[0]}, not {known[pair]}: "
                f"lower the number in {REGISTRY.name}, or remove the entry"
            )
    return lines


def main() -> int:
    """Run pyright and compare its findings with the registry."""
    result = subprocess.run(
        ["pyright", "--outputjson"], cwd=ROOT, stdout=subprocess.PIPE, check=False
    )
    try:
        output = json.loads(result.stdout)
    except ValueError:
        print("pyright gave no result", file=sys.stderr)
        return 1
    if not output["summary"]["filesAnalyzed"]:
        print("pyright checked no file", file=sys.stderr)
        return 1
    known = known_findings(REGISTRY.read_text(encoding="utf-8"))
    problems = differences(output["generalDiagnostics"], known, ROOT)
    print(
        "\n".join(problems) or f"pyright: only the {sum(known.values())} known findings"
    )
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
