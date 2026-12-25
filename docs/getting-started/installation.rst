Installation
============

Install the package with ``pip`` into the environment of the Python you use:

.. code-block:: bash

   pip install pyreadline3

The package works on Windows only. Importing it on another system raises a
``RuntimeError`` (``pyreadline3 is for Windows only``), because it calls the
Windows console API. It needs Python 3.11 or newer and has no dependencies.
See :doc:`../guide/python-versions` for what each version does with it.

Installing it as a dependency
-----------------------------

If your own package or application uses the ``readline`` module and runs on
Windows too, depend on ``pyreadline3`` for Windows only. The environment
marker keeps it away from every other system:

.. code-block:: toml

   # pyproject.toml
   [project]
   dependencies = [
       "pyreadline3; sys_platform == 'win32'",
   ]

or, in a ``requirements.txt``:

.. code-block:: text

   pyreadline3; sys_platform == "win32"

Check the installation
----------------------

.. code-block:: bash

   python -c "import readline; print(readline.get_history_length())"

This prints ``100`` on Windows when the package is installed. Without it, the
command fails with ``ModuleNotFoundError: No module named 'readline'``.

Uninstall
---------

.. code-block:: bash

   pip uninstall pyreadline3

The package installs two top-level names, the ``readline`` module and the
``pyreadline3`` package. Uninstalling removes both. Your history and settings
files in your home folder stay (see :doc:`../guide/history` and
:doc:`../guide/configuration`).
