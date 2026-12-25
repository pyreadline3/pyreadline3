The readline module
===================

.. _library-functions:

``pyreadline3`` installs a top-level module named ``readline``. Its functions
follow CPython's :mod:`readline` module: the same names, the same arguments,
and the same results, except where this page says otherwise. The Python
documentation of that module applies to the functions listed first below.

Functions of CPython which are present
--------------------------------------

``parse_and_bind``, ``get_line_buffer``, ``insert_text``, ``redisplay``,
``read_init_file``, ``read_history_file``, ``write_history_file``,
``clear_history``, ``get_current_history_length``, ``get_history_length``,
``set_history_length``, ``get_history_item``, ``add_history``,
``set_startup_hook``, ``set_pre_input_hook``, ``set_completer``,
``get_completer``, ``get_begidx``, ``get_endidx``, ``set_completer_delims``,
``get_completer_delims``.

Differences from CPython:

* ``read_init_file()`` does nothing. Settings come from the file described in
  :doc:`configuration`.
* ``redisplay()`` does nothing; the line is redrawn after every key.
* ``parse_and_bind()`` understands ``"key: command"`` lines (for example
  ``"tab: complete"``) and ``"set variable value"`` lines. The command is the
  name of a method of the current editing mode, written with ``-``
  instead of ``_``: ``kill-line``, not ``kill_line``. A line with ``_``, or
  with an unknown key or command, is ignored without a message.
  A ``set`` line knows the variables ``bell-style``, ``editing-mode``,
  ``mark-directories`` and ``show-all-if-ambiguous`` of GNU Readline, and as
  its own ``allow-ctrl-c``, ``complete-filesystem``, ``completer-delims``,
  ``ctrl-c-tap-time-interval``, ``enable-ipython-paste-for-paths``,
  ``enable-ipython-paste-list-of-lists``, ``enable-win32-clipboard`` and
  ``tabstop``. Other variables are ignored.
* ``get_history_item()`` raises ``IndexError`` for an index after the last
  line, and counts from the end for 0 and below, where CPython returns
  ``None``.
* The history file default is ``~/.history``; see :doc:`history`.
* ``read_history_file()`` with a file which cannot be opened, for example one
  which does not exist, empties the history and does not raise. CPython raises
  ``OSError`` and keeps the history.

Functions of CPython which are not implemented
----------------------------------------------

These names do not exist in the module, so ``hasattr(readline, name)`` is
``False`` and a call raises ``AttributeError``:

* ``append_history_file``
* ``remove_history_item``
* ``replace_history_item``
* ``set_auto_history``
* ``get_completion_type``
* ``set_completion_display_matches_hook``

Code which needs them should test with ``hasattr``.

Additions of this package
-------------------------

``backend``
   The string ``"pyreadline"``. Code which tells GNU Readline from libedit reads
   ``readline.backend``; ``cmd`` and ``site`` do in Python 3.13.

``callback_handler_install(prompt, callback)``, ``callback_handler_remove()``, ``callback_read_char()``
   The callback interface: install a handler which gets each finished line.
   They are modeled on the functions of the same name of GNU Readline.

``GetOutputFile()``
   The console object, which can print in color.

``rl``
   The ``Readline`` object which holds the state of the module. Its
   ``mode`` attribute is the current editing mode.

Where readline is used
----------------------

The module hooks CPython's own prompt function (see :doc:`overview`), so
``input()`` and the basic REPL need no code of yours. What the user types is
read from the Windows console; a key press which has no binding does nothing.

A completer function is called as ``function(text, state)`` for ``state`` 0,
1, 2 and so on, until it returns ``None``, as described in the Python
documentation. ``rlcompleter.Completer.complete`` works as a completer.
