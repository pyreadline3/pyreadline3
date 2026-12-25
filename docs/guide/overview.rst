What it is and when you need it
===============================

What it does
------------

CPython on Linux and macOS ships a :mod:`readline` module, which wraps GNU
Readline or libedit. It gives the Python prompt, ``input()`` and the standard
modules ``cmd`` and ``pdb`` line editing, a history of earlier lines and tab
completion. CPython on Windows ships no such module, so on Windows
``import readline`` fails with ``ModuleNotFoundError``.

``pyreadline3`` is a replacement written in Python. It installs a module
named ``readline`` with the same functions, and it works at the same place
GNU Readline does. When ``readline`` is imported, ``pyreadline3`` puts its own
function into CPython's ``PyOS_ReadlineFunctionPointer`` through ``ctypes``.
CPython calls that function whenever it reads an interactive line, for the
prompt of the basic REPL and for ``input()``. The function reads key presses
from the Windows console, edits the line, and returns it.

Why is it needed
----------------

Because code written for Linux and macOS imports ``readline``. Without a
module of that name, such code either fails or has to guard the import.
Installing ``pyreadline3`` makes the import work, and gives Windows users the
editing keys and the history they know from other systems.

Many packages therefore list ``pyreadline3`` as a dependency for Windows. That
is the reason it is installed on so many machines which never named it.

When do you want it
-------------------

You want it if:

* you use the basic Python prompt, ``cmd``, ``pdb`` or ``input()`` on Windows
  and want line editing, history and tab completion
* your program or library imports ``readline`` and should run on Windows

You do not need it if:

* you run Python 3.13 or newer and use the default prompt. It has its own
  editing, which does not use ``readline`` (see :doc:`python-versions`)
* you use another front end, such as IPython or ``ptpython``, which does its
  own line editing
* you run Python in WSL or another Linux environment. It has its own
  ``readline`` and ``pyreadline3`` does not run there

How to depend on it
-------------------

Add it for Windows only, with an environment marker:

.. code-block:: text

   pyreadline3; sys_platform == "win32"

Installing it on another system is harmless to the install itself, but
importing ``pyreadline3`` there raises an ``ImportError``. The marker keeps
the package out of those environments.

Code which uses ``readline`` should still work when no ``readline`` module
exists, because a Windows user may not have installed the package:

.. code-block:: python

   try:
       import readline
   except ImportError:  # no readline on this system
       readline = None

What it does not do
-------------------

* It works on the Windows console and a pseudo console (for example Windows
  Terminal). It does not edit lines in a program which reads from a pipe or a
  file.
* It is not a copy of GNU Readline. It has fewer commands and its own
  settings file. See :doc:`library` for the functions which are missing, and
  :doc:`configuration` for the settings.
