Python versions
===============

The package requires Python 3.11 or newer (``requires-python = ">=3.11"``).
On Python 3.8, 3.9 and 3.10, ``pip`` installs 3.8.1, the last release for them.
The test suite runs on every version of the table below. When a new Python
version is released, it is added to the tests.

.. list-table::
   :header-rows: 1
   :widths: 14 22 64

   * - Python
     - Interactive prompt
     - Notes
   * - 3.11 and 3.12
     - uses ``readline``
     - The basic REPL reads its lines through the module, so everything in
       this guide applies to the prompt, to ``input()``, ``cmd`` and ``pdb``.
   * - 3.13 and newer
     - own REPL, unless ``PYTHON_BASIC_REPL`` is set
     - See below. ``input()``, ``pdb``, ``cmd`` and ``code`` still use
       ``readline``.

Python 3.13 and the new REPL
----------------------------

Python 3.13 has a new interactive prompt, written in Python (``_pyrepl``),
with its own line editing, history and completion. It does not use the
``readline`` module. A Python 3.13 or newer which starts the default prompt
therefore ignores ``pyreadline3``, its key bindings and its settings file.

To use ``pyreadline3`` at the prompt of these versions, start the basic REPL
by setting the environment variable ``PYTHON_BASIC_REPL`` to any non-empty
value:

.. code-block:: bat

   set PYTHON_BASIC_REPL=1
   python

What still uses ``readline`` on 3.13 and newer, whatever the REPL:

* ``input()``
* ``pdb`` (``breakpoint()``), which is built on ``cmd``
* ``cmd.Cmd.cmdloop()``
* the ``code`` module, for example ``code.interact()``

These read their lines through the module, so the key bindings, the history
and the settings of this guide apply to them.

Using a version which is not in the table
-----------------------------------------

If a newer Python version breaks the package, please
`open an issue <https://github.com/pyreadline3/pyreadline3/issues>`_ with the
version and the traceback. The package calls into CPython through ``ctypes``
(see :doc:`overview`), so a change in the interpreter can break it without a
change in the package.
