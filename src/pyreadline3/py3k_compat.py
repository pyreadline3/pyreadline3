from collections.abc import Callable
from typing import Any

__all__ = ["execfile", "is_callable", "is_ironpython"]


#: 4.0 does not run on IronPython. Other projects import this name.
is_ironpython = False


def is_callable(x: Any) -> bool:
    return isinstance(x, Callable)  # type: ignore[arg-type]


def execfile(
    fname: str,
    glob: dict[str, Any],
    loc: dict[str, Any] | None = None,
) -> None:
    loc = loc if (loc is not None) else glob

    with open(
        fname,
        encoding="utf-8-sig",
    ) as file:
        file_contents = file.read()

    # pylint: disable=W0122
    exec(
        compile(
            file_contents,
            fname,
            "exec",
        ),
        glob,
        loc,
    )
