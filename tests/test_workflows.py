"""Every checkout step of the workflows has a time limit of its own.

A checkout which stalls on a runner would otherwise wait for the time limit
of its job, 30 minutes, before the run fails.
"""

from collections.abc import Iterator
from pathlib import Path

WORKFLOWS = Path(__file__).resolve().parent.parent / ".github" / "workflows"


def steps(text: str) -> Iterator[list[str]]:
    """Yield the lines of each step of the workflow ``text``."""
    step: list[str] = []
    indent = -1
    for line in text.splitlines():
        stripped = line.lstrip()
        depth = len(line) - len(stripped)
        if stripped.startswith("- ") and (indent < 0 or depth <= indent):
            if step:
                yield step
            step, indent = [line], depth
        elif step and stripped and depth <= indent:
            yield step
            step, indent = [], -1
        elif step:
            step.append(line)
    if step:
        yield step


def checkouts_without_time_limit(text: str) -> list[str]:
    """Return the first line of each checkout step with no ``timeout-minutes``."""
    return [
        step[0].strip()
        for step in steps(text)
        if any("uses: actions/checkout@" in line for line in step)
        and not any(line.strip().startswith("timeout-minutes:") for line in step)
    ]


def test_every_checkout_step_has_a_time_limit() -> None:
    found = {
        path.name: checkouts_without_time_limit(path.read_text(encoding="utf-8"))
        for path in sorted(WORKFLOWS.glob("*.yml"))
    }
    assert {name: lines for name, lines in found.items() if lines} == {}


def test_the_check_finds_a_checkout_without_a_time_limit() -> None:
    text = """\
jobs:
  test:
    steps:
      - name: Check out the repository
        uses: actions/checkout@v7

      - name: Check out again
        uses: actions/checkout@v7
        timeout-minutes: 5
        with:
          fetch-depth: 0

      - name: Run the tests
        run: make test
"""
    assert checkouts_without_time_limit(text) == ["- name: Check out the repository"]


def test_the_check_reads_every_step() -> None:
    text = "steps:\n  - uses: a\n  - uses: b\n    with:\n      x: 1\n  - run: c\n"
    assert [step[0].strip() for step in steps(text)] == [
        "- uses: a",
        "- uses: b",
        "- run: c",
    ]
