#!/usr/bin/env python3
"""Check that the built distributions hold the package and nothing else.

The wheel installs the module ``readline`` and the package ``pyreadline3``:
its Python files, ``py.typed`` and ``pyreadlineconfig.ini``. The source
distribution holds the same under ``src``, with what a build of the wheel
needs, ``pyproject.toml``, ``README.md`` and ``LICENSE.md``, and the tests,
for those who build from it and run them. Docs, workflows and caches stay
out of both::

    python .github/scripts/check_contents.py dist/*

The metadata which the build tool writes, ``PKG-INFO`` and the
``.dist-info`` directory of the wheel, passes, and so does ``.gitignore``,
which hatchling adds to every source distribution. It needs the standard
library only.
"""

import argparse
import sys
import tarfile
import zipfile
from pathlib import Path
from typing import List

# Files of the package which are not Python files.
PACKAGE_DATA = (
    "pyreadline3/py.typed",
    "pyreadline3/configuration/pyreadlineconfig.ini",
)

# Files which a distribution must have, besides the package data.
REQUIRED = ("readline.py", "pyreadline3/__init__.py")

# Files of the source distribution outside src, beside the package.
SDIST_FILES = ("PKG-INFO", "pyproject.toml", "README.md", "LICENSE.md", ".gitignore")
SDIST_REQUIRED = ("PKG-INFO", "pyproject.toml", "README.md", "LICENSE.md")


def is_test_file(name: str) -> bool:
    """Tell whether ``name``, relative to the sdist, is a file of the tests."""
    parts = name.split("/")
    return (
        parts[0] == "tests"
        and len(parts) > 1
        and "__pycache__" not in parts
        and not name.endswith(".pyc")
    )


def is_package_file(name: str) -> bool:
    """Tell whether ``name``, relative to ``src``, belongs to the package."""
    if name == "readline.py" or name in PACKAGE_DATA:
        return True
    parts = name.split("/")
    return (
        parts[0] == "pyreadline3"
        and name.endswith(".py")
        and "__pycache__" not in parts
    )


def wheel_files(path: Path) -> List[str]:
    """Return the names of the files of the wheel at ``path``."""
    with zipfile.ZipFile(path) as wheel:
        return [info.filename for info in wheel.infolist() if not info.is_dir()]


def sdist_files(path: Path) -> List[str]:
    """Return the names of the files of the sdist, without its top directory."""
    with tarfile.open(path) as sdist:
        return [
            member.name.split("/", 1)[1] if "/" in member.name else member.name
            for member in sdist.getmembers()
            if not member.isdir()
        ]


def problems(path: Path) -> List[str]:
    """Return what is wrong with the files of the distribution at ``path``."""
    if path.suffix == ".whl":
        names = wheel_files(path)
        package = names
        extra = [
            name
            for name in names
            if not is_package_file(name)
            and not (name.split("/")[0].endswith(".dist-info") and "/" in name)
        ]
        required: List[str] = []
    else:
        names = sdist_files(path)
        package = [name[4:] for name in names if name.startswith("src/")]
        extra = [
            name
            for name in names
            if name not in SDIST_FILES
            and not is_test_file(name)
            and not (name.startswith("src/") and is_package_file(name[4:]))
        ]
        required = [name for name in SDIST_REQUIRED if name not in names]
    required += [name for name in REQUIRED + PACKAGE_DATA if name not in package]
    return [f"not part of the package: {name}" for name in extra] + [
        f"missing: {name}" for name in required
    ]


def main(argv: List[str]) -> int:
    """Check the distributions named in ``argv``; return 1 if one fails."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("distributions", nargs="+", type=Path)
    args = parser.parse_args(argv)
    failed = False
    for path in args.distributions:
        found = problems(path)
        for problem in found:
            print(f"{path.name}: {problem}")
        if not found:
            print(f"{path.name}: the package and nothing else")
        failed = failed or bool(found)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
