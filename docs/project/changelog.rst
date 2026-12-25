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

* The ``DeprecationWarning`` of ``pyreadline3.console.ansi.AnsiState`` says
  to import it from ``pyreadline3.console``, which exports it, instead of
  ``pyreadline3.console.ansi_state``. Both give the same class.
* The ready-made positioners and slices of the line editor, such as
  ``Point`` and ``CurrentWord``, no longer hide their classes: ``Point`` is
  the one instance of ``PointPositioner``, ``CurrentWord`` that of
  ``CurrentWordLineSlice``. The names you import are the same objects as
  before; only the names and modules of their classes changed, as
  ``repr()`` shows.
* Every module of the package lists its interface in ``__all__``. A
  ``from module import *`` still gives every name of the package which it
  gave before, until 4.0, except the names which moved to another module,
  see "Deprecated". It no longer gives the names which a module only
  imported, such as standard modules and the names of ``ctypes`` and
  ``typing``; they stay attributes of the module. ``import readline`` and
  the names of ``readline`` are unchanged.

Deprecated
~~~~~~~~~~

* ``pyreadline3.modes.notemacs``: the module is renamed after its class,
  ``NotEmacsMode`` and ``commonprefix`` import from
  ``pyreadline3.modes.not_emacs_mode``. The old place still gives every name
  it gave, and its warning says where to import each from, until 4.0 removes
  it.
* ``pyreadline3.modes.emacs``: the module is renamed after its class,
  ``EmacsMode`` and ``commonprefix`` import from
  ``pyreadline3.modes.emacs_mode``. The old place still gives every name it
  gave, and its warning says where to import each from, until 4.0 removes it.
* ``pyreadline3.modes.basemode``: the module is renamed after its class,
  ``BaseMode`` and ``commonprefix`` import from
  ``pyreadline3.modes.base_mode``. The old place still gives every name it
  gave, and its warning says where to import each from, until 4.0 removes it.
* ``pyreadline3.lineeditor.history``: the module is renamed after its class,
  ``LineHistory`` imports from ``pyreadline3.lineeditor.line_history``. The
  old place still gives every name it gave, and its warning says where to
  import each from, until 4.0 removes it.
* ``pyreadline3.console.consolebase``: the module is renamed after its class,
  ``baseconsole`` imports from ``pyreadline3.console.baseconsole``. The old
  place warns until 4.0 removes it.
* ``pyreadline3.console.ansi``: the module is renamed after its class.
  ``AnsiWriter`` imports from ``pyreadline3.console``, which exports it;
  ``defaultstate``, ``write_color`` and the rest from
  ``pyreadline3.console.ansi_writer``. The old place warns until 4.0 removes
  it. A star import of such a module, whose names all moved, still gives
  them, each with its warning; ``pyreadline3.error`` is another. Assigning to
  a name of an old module no longer changes what the package uses; assign it
  in the new module.
* ``pyreadline3.console.console``: the ctypes structures ``CHAR_INFO``,
  ``CHAR_UNION``, ``CONSOLE_CURSOR_INFO``, ``CONSOLE_SCREEN_BUFFER_INFO``,
  ``COORD``, ``FOCUS_EVENT_RECORD``, ``INPUT_RECORD``, ``INPUT_UNION``,
  ``KEY_EVENT_RECORD``, ``MENU_EVENT_RECORD``, ``MOUSE_EVENT_RECORD``,
  ``SMALL_RECT`` and ``WINDOW_BUFFER_SIZE_RECORD`` import from
  ``pyreadline3.console``, which exports them as before. The old place warns
  until 4.0 removes it.
* ``pyreadline3.lineeditor.lineobj``: ``NotAWordError`` imports from
  ``pyreadline3.errors``; ``CurrentWord``, ``EndOfLine``, ``LinePositioner``,
  ``LineSlice``, ``Mark``, ``NextChar``, ``NextWordEnd``, ``NextWordStart``,
  ``Point``, ``PointSlice``, ``PrevChar``, ``PrevSpace``, ``PrevWordEnd``,
  ``PrevWordStart``, ``StartOfLine``, ``WordEnd`` and ``WordStart`` from
  ``pyreadline3.lineeditor``. The old places warn until 4.0 removes them.
* ``pyreadline3.modes.emacs``: ``LeaveModeTryNext`` imports from
  ``pyreadline3.errors``; ``DigitArgumentMode``, ``IncrementalSearchPromptMode``
  and ``SearchPromptMode`` each from the module of the same name in snake
  case in ``pyreadline3.modes``, such as
  ``pyreadline3.modes.digit_argument_mode``. The old places warn until 4.0
  removes them.
* ``pyreadline3.modes.vi``: ``ViEvent`` imports from
  ``pyreadline3.modes.vi_event``, ``ViExternalEditor`` from
  ``pyreadline3.modes.vi_external_editor`` and ``vi_list`` from
  ``pyreadline3.modes.vi_list``. The old places warn until 4.0 removes them.
* ``pyreadline3.rlmain`` and ``pyreadline3``: ``MockConsole`` imports from
  ``pyreadline3.console`` and ``MockConsoleError`` from
  ``pyreadline3.errors``. The old places warn until 4.0 removes them.

Versions
--------

.. toctree::
   :maxdepth: 2

   changelog/3.6
   changelog/3.5
   changelog/3.4

Before ``pyreadline3``
----------------------

.. toctree::
   :maxdepth: 1

   changelog/legacy
