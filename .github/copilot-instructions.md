# Instructions for coding agents

`pyreadline3`: the `readline` module for Python on Windows, in pure Python on `ctypes`, without dependencies. Over a million downloads a month, and `import readline` runs in every interactive Python which has it: **correctness comes first**.

This is the only file for agent instructions; `CLAUDE.md` just includes it. Put standing rules of the maintainer here, not in a memory. Keep it short: it is read in every session.

## Tokens

- Never read raw logs or full output. Redirect to a file; read the summary, the failures or a `grep` of it, 40 lines at most. Use quiet flags (`pytest -q --tb=short`, `git diff --stat`).
- Search first, read only the lines needed, batch independent calls, do not reread what you wrote.
- Delegate self-contained work to the cheapest model which can do it. Brief: files owned, rules, what done looks like, report under 30 lines.
  - Haiku: test matrix, collecting facts, mechanical edits
  - Sonnet: tests of existing behavior, docs, workflows
  - Opus: console behavior, compatibility, design, final review
- Do not delegate what takes a few commands. One writer per file. Check the diff and run the checks on delegated work.

## Commands

`uv` and `make` only; `make` lists the targets. `make check` before finishing, `make test-all` for every Python version. Workflows call make targets.

## Compatibility

- Python 3.11 to the newest release, all tested. Only the maintainer drops one.
- `readline` behaves as CPython documents it; document deliberate differences.
- Other projects import from the submodules: moved names stay importable from the old place, with a `DeprecationWarning`, until 4.0.
- `import readline` never raises, prints or stalls because of the user's machine.

## Code

- At most 300 lines per file and one class (enums and exceptions too) per module, checked by `tests/test_repository_rules.py`. Its list of older exceptions only shrinks.
- A new public name goes into the `__all__` of its module.
- A module with one class is named after it, in snake case: `AnsiState` in `ansi_state.py`.
- An instance never takes the name of its class (`Point = Point()`): name them apart, `Point = PointPositioner()`.
- Exception classes live in `pyreadline3.errors`, one module each.
- Outside a subpackage, import what it exports from the subpackage: `from pyreadline3.console import AnsiState`, not from `ansi_state`. Checked by `tests/test_package_imports.py`.
- Split an older file only once tests cover it.
- `ruff`, strict `mypy`, `pytest`; American English.
- Text files have Windows line endings (CRLF); git stores them with LF through `.gitattributes`, the `Makefile` excepted. Checked by `tests/test_line_endings.py`, and the distributions by `make check-line-endings`.
- Imports are sorted by ruff in every file: no exemption from `I001`.
- Inside the package, every import of it is relative: `from .ansi_state import AnsiState`, `from ..logger import log`; never `pyreadline3.x`. Checked by `tests/test_relative_imports.py`.

## Tests

- A fix comes with a test which fails without it. Coverage never goes down.
- Tests are in the same directories as the code which they test: `tests/modes` for `src/pyreadline3/modes`, `tests/rlmain` for `rlmain.py`; each editing mode has its own in `tests/modes`.
- Test console behavior in the real pseudo console of `tests/terminal`, not with a stand-in.
- Never touch the history, settings or clipboard of the user.

## Docs and git

- One improvement per pull request, small enough to review closely. Never mix a refactoring, tooling or docs with a change of behavior.
- A refactoring changes no behavior at all, and proves it: same tests before and after, and `tests/public_names.json` only gains names. A moved class keeps its old `__module__`. Report a bug found on the way; fix it in its own pull request.
- In the same change, update `docs/project/changelog.rst` ("Unreleased") for what users notice, and `docs/project/roadmap.rst` for what is finished, found or put off. Setup and releases: `docs/project/development.rst`.
- Versions are `MAJOR.MINOR.PATCH`: major for a break, minor for something new, a deprecation or a move, patch for a fix, packaging, workflows or docs. Read the sections of "Unreleased" to pick; the rule: "Releases" in `development.rst`.
- Commit, push, open pull requests or answer issues only when asked. `master` takes squashed pull requests, merged by the maintainer.
- Never claim a fix for a problem which was not reproduced.
