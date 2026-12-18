Changelog
=========

What changed for users of ``pyreadline3``, newest first. The sections follow
`Keep a Changelog <https://keepachangelog.com/en/1.1.0/>`_. New
versions are announced on the `releases page
<https://github.com/pyreadline3/pyreadline3/releases>`_, which you can watch.

Unreleased
----------

Changed
~~~~~~~

* Every module of the package lists its interface in ``__all__``. A
  ``from module import *`` still gives every name of the package which it
  gave before, until 4.0, but no longer the names which a module only
  imported, such as standard modules and the names of ``ctypes`` and
  ``typing``; they stay attributes of the module. ``import readline``, the
  names of ``readline``, and those of ``pyreadline3`` and
  ``pyreadline3.console``, with or without a star import, are unchanged.

Deprecated
~~~~~~~~~~

* Names which moved to modules of their own still import from their old
  places, with a ``DeprecationWarning``. Version 4.0 removes the old places:
  import these names from their new modules. Every exception of the
  package imports from ``pyreadline3.errors``. A star import of a module
  whose names all moved, such as ``pyreadline3.error``, still gives them,
  each with its warning.

  * ``pyreadline3.console.ansi``: ``AnsiState`` from
    ``pyreadline3.console.ansi_state``. The module is renamed after its
    class: every other name of it, ``AnsiWriter``, ``defaultstate``,
    ``write_color`` and the rest, from ``pyreadline3.console.ansi_writer``.
  * ``pyreadline3.console.console`` and ``pyreadline3.console``: the ctypes
    structures ``CHAR_INFO``, ``CHAR_UNION``, ``CONSOLE_CURSOR_INFO``,
    ``CONSOLE_SCREEN_BUFFER_INFO``, ``COORD``, ``FOCUS_EVENT_RECORD``,
    ``INPUT_RECORD``, ``INPUT_UNION``, ``KEY_EVENT_RECORD``,
    ``MENU_EVENT_RECORD``, ``MOUSE_EVENT_RECORD``, ``SMALL_RECT`` and
    ``WINDOW_BUFFER_SIZE_RECORD``, each from the module of the same name in
    lowercase in ``pyreadline3.console``, such as
    ``pyreadline3.console.coord``.
  * ``pyreadline3.console.consolebase``: the module is renamed after its
    class, ``baseconsole`` imports from ``pyreadline3.console.baseconsole``.
  * ``pyreadline3.error``: ``ReadlineError`` and ``GetSetError`` from
    ``pyreadline3.errors``.
  * ``pyreadline3.lineeditor.history``: ``EscapeHistory`` from
    ``pyreadline3.errors``. The module is renamed after its class:
    ``LineHistory`` and every other name of it from
    ``pyreadline3.lineeditor.line_history``.
  * ``pyreadline3.lineeditor.lineobj``: ``NotAWordError`` from
    ``pyreadline3.errors``; ``CurrentWord``, ``EndOfLine``,
    ``LinePositioner``, ``LineSlice``, ``Mark``, ``NextChar``, ``NextWordEnd``,
    ``NextWordStart``, ``Point``, ``PointSlice``,
    ``PrevChar``, ``PrevSpace``, ``PrevWordEnd``, ``PrevWordStart``,
    ``StartOfLine``, ``WordEnd`` and ``WordStart``, each from the module of
    the same name in snake case in ``pyreadline3.lineeditor``, such as
    ``pyreadline3.lineeditor.end_of_line``.
  * ``pyreadline3.modes.basemode``: the module is renamed after its class,
    ``BaseMode``, ``commonprefix`` and every other name of it import from
    ``pyreadline3.modes.base_mode``.
  * ``pyreadline3.modes.emacs``: ``LeaveModeTryNext`` from
    ``pyreadline3.errors``; ``DigitArgumentMode``,
    ``IncrementalSearchPromptMode`` and
    ``SearchPromptMode``, each from the module of the same name in snake case
    in ``pyreadline3.modes``, such as
    ``pyreadline3.modes.digit_argument_mode``. The module is renamed after
    its class: ``EmacsMode`` and every other name of it from
    ``pyreadline3.modes.emacs_mode``.
  * ``pyreadline3.modes.notemacs``: the module is renamed after its class,
    ``NotEmacsMode`` and every other name of it import from
    ``pyreadline3.modes.not_emacs_mode``.
  * ``pyreadline3.modes.vi``: ``ViEvent`` from
    ``pyreadline3.modes.vi_event``, ``ViExternalEditor`` from
    ``pyreadline3.modes.vi_external_editor``, ``vi_list`` from
    ``pyreadline3.modes.vi_list``.
  * ``pyreadline3.rlmain`` and ``pyreadline3``: ``MockConsole`` from
    ``pyreadline3.mock_console``, ``MockConsoleError`` from
    ``pyreadline3.errors``.

Fixed
~~~~~

* **Types**: type checkers such as mypy use the types of ``pyreadline3``. The
  ``py.typed`` marker was only in three of its subpackages, where type
  checkers do not look, so they treated the whole package as untyped.

Versions
--------

.. toctree::
   :maxdepth: 2

   changelog/3.5
   changelog/3.4

Before ``pyreadline3``
----------------------

.. toctree::
   :maxdepth: 1

   changelog/legacy
