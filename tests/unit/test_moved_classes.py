"""Classes moved to modules of their own look as before to their users."""

import pickle
from typing import Type

import pytest

from pyreadline3.error import GetSetError, ReadlineError
from pyreadline3.lineeditor.history import EscapeHistory

MOVED = [
    (ReadlineError, "pyreadline3.error"),
    (GetSetError, "pyreadline3.error"),
    (EscapeHistory, "pyreadline3.lineeditor.history"),
]


@pytest.mark.parametrize("cls, module", MOVED)
def test_the_class_names_its_old_module(cls: Type[Exception], module: str) -> None:
    assert cls.__module__ == module
    assert repr(cls) == f"<class '{module}.{cls.__name__}'>"
    assert cls.__doc__ is None


@pytest.mark.parametrize("cls, module", MOVED)
def test_an_error_survives_pickling(cls: Type[Exception], module: str) -> None:
    copy = pickle.loads(pickle.dumps(cls("text")))
    assert type(copy) is cls
    assert copy.args == ("text",)


def test_get_set_error_is_still_a_readline_error() -> None:
    assert issubclass(GetSetError, ReadlineError)
