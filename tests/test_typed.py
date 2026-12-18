"""The package tells type checkers that it has types (PEP 561)."""

import os

import pyreadline3

PACKAGE = os.path.dirname(pyreadline3.__file__)


def test_the_package_has_the_py_typed_marker() -> None:
    # Type checkers look for the marker in the top-level package only.
    assert os.path.isfile(os.path.join(PACKAGE, "py.typed"))


def test_no_subpackage_has_a_marker_of_its_own() -> None:
    markers = [
        os.path.relpath(os.path.join(folder, "py.typed"), PACKAGE)
        for folder, _, files in os.walk(PACKAGE)
        if "py.typed" in files and folder != PACKAGE
    ]
    assert markers == []
