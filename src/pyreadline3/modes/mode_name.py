"""The names of the editing modes in a settings file."""

import sys

__all__ = ["present_mode_name"]


def present_mode_name(name: str) -> str:
    """Give the name of the mode, or ``emacs`` for ``notemacs``, which 4.0 removed."""
    if name != "notemacs":
        return name
    if sys.stderr is not None:
        sys.stderr.write(
            'pyreadline3: the editing mode "notemacs" is gone, using "emacs". '
            "Remove set_mode from your pyreadlineconfig.ini.\n"
        )
    return "emacs"
