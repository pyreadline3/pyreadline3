#!/usr/bin/env python3
"""Check that the text files of the built distributions end lines with CRLF.

pyreadline3 runs only on Windows, so its files have Windows line endings.
``.gitattributes`` checks every text file out with CRLF, on any machine, and
the distributions are built from the checkout::

    python .github/scripts/check_line_endings.py dist/*

Files which the build tool writes itself, such as ``PKG-INFO`` and the
``.dist-info`` directory of the wheel, and the ``Makefile``, which GNU make
on Linux needs with LF, are not checked. It needs the standard library only.
"""

import argparse
import sys
import tarfile
import zipfile
from pathlib import Path
from typing import Iterator, List, Tuple


def is_generated(name: str) -> bool:
    """Tell whether the member ``name`` is written by the build tool."""
    parts = name.split("/")
    if any(part.endswith(".dist-info") for part in parts[:-1]):
        return True
    return parts[-1] in ("PKG-INFO", "Makefile") and len(parts) <= 2


def ends_lines_with_crlf(data: bytes) -> bool:
    """Tell whether every line of ``data`` ends with CRLF.

    Binary data, and data with no line end, pass.
    """
    if b"\0" in data:
        return True
    try:
        data.decode("utf-8")
    except UnicodeDecodeError:
        return True
    lines = data.count(b"\n")
    return data.count(b"\r\n") == lines and data.count(b"\r") == lines


def members(path: Path) -> Iterator[Tuple[str, bytes]]:
    """Yield the name and the content of each file of a distribution."""
    if path.suffix == ".whl":
        with zipfile.ZipFile(path) as wheel:
            for info in wheel.infolist():
                if not info.is_dir():
                    yield info.filename, wheel.read(info)
    else:
        with tarfile.open(path) as sdist:
            for member in sdist.getmembers():
                content = sdist.extractfile(member) if member.isfile() else None
                if content is not None:
                    yield member.name, content.read()


def wrong_files(path: Path) -> List[str]:
    """Return the names of the text files of ``path`` without CRLF."""
    return [
        name
        for name, data in members(path)
        if not is_generated(name) and not ends_lines_with_crlf(data)
    ]


def main(argv: List[str]) -> int:
    """Check the distributions named in ``argv``; return 1 if one fails."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("distributions", nargs="+", type=Path)
    args = parser.parse_args(argv)
    failed = False
    for path in args.distributions:
        wrong = wrong_files(path)
        for name in wrong:
            print(f"{path.name}: {name} does not end its lines with CRLF")
        failed = failed or bool(wrong)
        if not wrong:
            print(f"{path.name}: every text file ends its lines with CRLF")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
