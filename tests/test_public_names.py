"""Every public name of every module stays importable, from the same place.

Other projects import from the submodules, so a refactoring must keep each
name where it was. ``public_names.json`` records, for every module, each name
which does not start with ``_`` and where its object comes from: the defining
module and qualified name of a class or function of this package, the value
of a number, or the type of text and of any other object of this package.

A name which moved to another module stays importable from its old place with
a ``DeprecationWarning`` until 4.0, served by the module ``__getattr__`` which
``pyreadline3._moved`` builds from the module's ``_MOVED`` mapping. It is
recorded under its old place too, with where it comes from as for any other
name and then where to import it from now::

    "ReadlineError": "pyreadline3.error.ReadlineError (deprecated, now in
    pyreadline3.errors)"

As for any other name, a moved name whose value is not recorded, such as a
module or a regular expression, is not recorded under its old place either.

A change of the file shows in the review of a pull request. A refactoring may
add names, or mark one as deprecated, never remove or change one otherwise.
After a deliberate change, write the file again with
``uv run python -m tests.test_public_names``.
"""

import ctypes
import ctypes.wintypes
import importlib
import inspect
import json
import pkgutil
import subprocess
import sys
from pathlib import Path
from typing import Dict, Optional

import pyreadline3

SNAPSHOT = Path(__file__).with_name("public_names.json")
NUMBERS = (bool, int, float, type(None))


def is_ours(module: object) -> bool:
    return module == "readline" or str(module).split(".")[0] == "pyreadline3"


def from_ctypes(name: str, value: object) -> bool:
    """Tell whether ``from ctypes import *`` brought the name."""
    return any(
        getattr(module, name, None) is value for module in (ctypes, ctypes.wintypes)
    )


def describe(value: object) -> Optional[str]:
    """Return where a value of this package comes from, or what it is.

    Return None for objects of the standard library, which are not recorded:
    the names which ``from ctypes import *`` brings differ between versions
    of Python.
    """
    if inspect.isclass(value) or inspect.isroutine(value):
        module = getattr(value, "__module__", None)
        if not is_ours(module):
            return None
        name = getattr(value, "__qualname__", getattr(value, "__name__", "?"))
        return f"{module}.{name}"
    if isinstance(value, NUMBERS):
        return repr(value)
    kind = type(value)
    if isinstance(value, (str, bytes)) or is_ours(kind.__module__):
        # Text can depend on the machine, such as its code page.
        return f"<{kind.__module__}.{kind.__qualname__}>"
    return None


def module_names() -> "list[str]":
    """Return the modules of the package which import on this system.

    ``readline`` comes first: some modules expect it to be imported.
    """
    names = ["pyreadline3"]
    for info in pkgutil.walk_packages(pyreadline3.__path__, "pyreadline3."):
        if "ironpython" not in info.name:
            names.append(info.name)
    return ["readline", *sorted(names)]


def public_names() -> Dict[str, Dict[str, str]]:
    """Return the public names of every module and where they come from."""
    found = {}
    for name in module_names():
        module = importlib.import_module(name)
        attributes = {}
        for attribute, value in sorted(vars(module).items()):
            if (
                not attribute.startswith("_")
                and not inspect.ismodule(value)
                and not from_ctypes(attribute, value)
            ):
                origin = describe(value)
                if origin is not None:
                    attributes[attribute] = origin
        moved: Dict[str, str] = getattr(module, "_MOVED", {})
        for attribute, new_module in moved.items():
            value = getattr(importlib.import_module(new_module), attribute)
            origin = describe(value)
            if origin is not None:
                attributes[attribute] = f"{origin} (deprecated, now in {new_module})"
        found[name] = dict(sorted(attributes.items()))
    return found


def render(names: Dict[str, Dict[str, str]]) -> str:
    """Return the snapshot with one line per name, so that diffs are short."""
    lines = ["{"]
    for index, (module, attributes) in enumerate(sorted(names.items())):
        lines.append(f"  {json.dumps(module)}: {{")
        items = list(attributes.items())
        for position, (attribute, origin) in enumerate(items):
            comma = "," if position < len(items) - 1 else ""
            lines.append(f"    {json.dumps(attribute)}: {json.dumps(origin)}{comma}")
        lines.append("  }," if index < len(names) - 1 else "  }")
    lines.append("}")
    return "\n".join(lines) + "\n"


def test_public_names_are_unchanged() -> None:
    # A fresh interpreter, as other tests change the modules they use.
    output = subprocess.run(
        [sys.executable, "-m", "tests.test_public_names", "--print"],
        cwd=Path(__file__).parent.parent,
        check=True,
        stdout=subprocess.PIPE,
    ).stdout
    expected = json.loads(SNAPSHOT.read_text(encoding="utf-8"))
    found = json.loads(output)
    problems = []
    for module, attributes in expected.items():
        for attribute, origin in attributes.items():
            now = found.get(module, {}).get(attribute)
            if now != origin:
                problems.append(f"{module}.{attribute}: {origin} is now {now}")
    for module, attributes in found.items():
        for attribute in attributes.keys() - expected.get(module, {}).keys():
            problems.append(f"{module}.{attribute}: new, write the file again")
    assert not problems, "\n".join(problems)


if __name__ == "__main__":
    if sys.argv[1:] == ["--print"]:
        sys.stdout.write(json.dumps(public_names()))
    else:
        SNAPSHOT.write_text(render(public_names()), encoding="utf-8")
