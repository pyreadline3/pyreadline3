"""Give the tests a home folder of their own.

``import readline`` runs the settings file of the home folder, and pytest
imports ``readline`` before it loads any ``conftest.py``. So this is a plugin
which ``addopts`` in ``pyproject.toml`` names: pytest imports it first. The
programs which the tests start get the folder too, through the environment.
"""

import atexit
import os
import shutil
import tempfile

__all__ = ["HOME"]

HOME = tempfile.mkdtemp(prefix="pyreadline3-home-")
atexit.register(shutil.rmtree, HOME, ignore_errors=True)
# Not HOME: Python on Windows does not look at it, and git finds its settings there.
os.environ["USERPROFILE"] = HOME
os.environ.pop("PYREADLINERC", None)
