# *****************************************************************************
#       Copyright (C) 2020 Bassem Girgis. <brgirgis@gmail.com>
#
#  Distributed under the terms of the BSD License.  The full license is in
#  the file COPYING, distributed as part of this software.
# *****************************************************************************

"""Keep the names which moved to other modules importable from their old place.

An old module declares which of its names moved and where, and gets a module
``__getattr__`` and ``__dir__`` (PEP 562) which serve them with a
``DeprecationWarning``, until 5.0 removes them. ``lineeditor/lineobj.py``::

    import typing

    from .._moved import moved_names as _moved_names

    _MOVED = {"TextLine": "pyreadline3.lineeditor"}

    if typing.TYPE_CHECKING:
        from .text_line import TextLine as TextLine
    else:
        __getattr__, __dir__ = _moved_names(__name__, _MOVED)

``tests/test_public_names.py`` reads ``_MOVED``. Hiding ``__getattr__`` from
mypy keeps its checks of the module: it knows the moved names from the
imports above, and still reports any other name as missing. The private
aliases keep the old module from gaining public names.
"""

import importlib
import sys
import warnings
from collections.abc import Callable

__all__ = ["moved_names"]


def moved_names(
    module: str, moved: dict[str, str]
) -> tuple[Callable[[str], object], Callable[[], list[str]]]:
    """Return ``__getattr__`` and ``__dir__`` for the module named ``module``.

    ``moved`` maps each moved name to the module to import it from now, under
    the same name.
    """

    def __getattr__(name: str) -> object:
        new_module = moved.get(name)
        if new_module is None:
            raise AttributeError(f"module {module!r} has no attribute {name!r}")
        warnings.warn(
            f"{module}.{name} is deprecated and will be removed in 5.0; "
            f"import it from {new_module}",
            DeprecationWarning,
            stacklevel=2,
        )
        value: object = getattr(importlib.import_module(new_module), name)
        return value

    def __dir__() -> list[str]:
        return sorted(set(vars(sys.modules[module])) | set(moved))

    return __getattr__, __dir__
