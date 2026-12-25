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

Deprecated
~~~~~~~~~~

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
