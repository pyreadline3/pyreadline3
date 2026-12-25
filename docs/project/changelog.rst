Changelog
=========

What changed for users of ``pyreadline3``, newest first. The sections follow
`Keep a Changelog <https://keepachangelog.com/en/1.1.0/>`_. New
versions are announced on the `releases page
<https://github.com/pyreadline3/pyreadline3/releases>`_, which you can watch.

Unreleased
----------

Deprecated
~~~~~~~~~~

* The old places of the classes which move to modules of their own in 4.0.
  They give the names with a ``DeprecationWarning`` until 5.0:
  ``TextLine``, ``ReadLineTextBuffer``, ``NextWord`` and ``PrevWord`` in
  ``lineeditor.lineobj``, now in ``lineeditor``, and ``ViMode`` and
  ``ViCommand`` in ``modes.vi``, and ``Readline`` and ``BaseReadline`` in
  ``rlmain``. :doc:`migration-4.0` lists the new places.

Removed
~~~~~~~

* Names of other libraries which ``pyreadline3`` only carried along:
  ``pyreadline3.os``, ``re``, ``sys``, ``time``, ``typing`` and ``glob``, and
  the names of ``ctypes`` in ``pyreadline3.console``, such as ``byref`` and
  ``DWORD``. Import them from where they belong.
* Code which nothing in the package used: the modules ``clipboard.obsolete``,
  ``get_doc``, ``console.console_attributes`` and ``console.baseconsole``, and
  the functions ``write_color_old``, ``show_pos`` and ``test_positioner``, see
  :doc:`migration-4.0`.
* The code for **IronPython**: the modules ``console.ironpython_console``,
  ``clipboard.ironpython_clipboard``, ``keysyms.ironpython_constants`` and
  ``keysyms.ironpython_keysyms``. The newest IronPython runs the language of
  Python 3.4, so 4.0 cannot be installed there. ``is_ironpython`` stays and is
  ``False``.
* The old places of the names which moved to modules of their own in 3.x, and
  which warned since: the modules ``pyreadline3.error``,
  ``pyreadline3.console.ansi``, ``pyreadline3.console.consolebase``,
  ``pyreadline3.lineeditor.history``, ``pyreadline3.modes.basemode`` and
  ``pyreadline3.modes.emacs``, and the moved names in ``pyreadline3``,
  ``rlmain``, ``console.console``, ``lineeditor.lineobj`` and ``modes.vi``.
  :doc:`migration-4.0` lists the new place of each. ``import readline`` and
  its names are unchanged.
* The editing mode ``notemacs``, with the modules ``pyreadline3.modes.notemacs``
  and ``pyreadline3.modes.not_emacs_mode`` and the class ``NotEmacsMode``. It
  failed at the first key. A settings file with ``set_mode("notemacs")`` gets
  the ``emacs`` mode and a message; remove that line.
* **Python 3.8, 3.9 and 3.10**: ``pyreadline3`` needs Python 3.11 or newer.
  Python itself no longer fixes security problems of the older versions.
  ``pip`` installs 3.8.1 there, the last release for them.

Changed
~~~~~~~

* Two classes are named as classes usually are: ``vi_list`` is ``ViList``, and
  ``event`` in ``console.console`` is ``ConsoleEvent`` in
  ``console.console_event``.
* ``from module import *`` of a module inside ``pyreadline3`` gives only the
  interface of the module, its ``__all__``. In 3.x it also gave hundreds
  of helpers and constants, such as ``BaseReadline`` from ``rlmain``; import
  those by their name. ``readline`` is unchanged.
* The classes and functions which moved to modules of their own name that
  module in ``__module__``, so in ``repr()``, tracebacks and new pickles:
  ``pyreadline3.errors.readline_error.ReadlineError``, no longer
  ``pyreadline3.error.ReadlineError``.

Versions
--------

.. toctree::
   :maxdepth: 2

   changelog/3.8
   changelog/3.7
   changelog/3.6
   changelog/3.5
   changelog/3.4

Before ``pyreadline3``
----------------------

.. toctree::
   :maxdepth: 1

   changelog/legacy
