Reference
=========

The ``readline`` module and the ``pyreadline3`` package can be imported on
Windows only, so this reference is written by hand and not generated from the
source. For the functions which CPython's :mod:`readline` module has too, the
Python documentation is the full description; this page lists what this
package does.

Module ``readline``
-------------------

.. py:module:: readline
   :synopsis: Line editing, history and completion on Windows

.. py:function:: parse_and_bind(string)

   Run one line of an init file: ``"key: command"`` binds a key,
   ``"set name value"`` sets a variable of the editing mode.

.. py:function:: get_line_buffer()

   Return the text of the line being edited.

.. py:function:: insert_text(string)

   Insert text at the cursor.

.. py:function:: read_init_file(filename=None)

   Accepted for compatibility. It does nothing.

.. py:function:: read_history_file(filename=None)

   Load a history file; ``~/.history`` by default. A file which cannot be
   opened empties the history.

.. py:function:: write_history_file(filename=None)

   Save the newest ``get_history_length()`` lines; ``~/.history`` by default.

.. py:function:: add_history(line)

   Append a line, unless it is empty or equal to the last one.

.. py:function:: clear_history()

   Empty the history.

.. py:function:: get_current_history_length()

   Return the number of lines in the history.

.. py:function:: get_history_length()
.. py:function:: set_history_length(length)

   The number of lines which :func:`write_history_file` saves. The default
   is 100.

.. py:function:: get_history_item(index)

   Return the line at ``index``, counted from 1. Raises :exc:`IndexError`
   when there is none.

.. py:function:: set_completer(function=None)
.. py:function:: get_completer()

   Set, remove and return the function ``function(text, state)`` which
   produces completions.

.. py:function:: set_completer_delims(string)
.. py:function:: get_completer_delims()

   The characters which separate words for completion.

.. py:function:: get_begidx()
.. py:function:: get_endidx()

   The start and end of the word being completed, in the line.

.. py:function:: set_startup_hook(function=None)

   Call ``function()`` before the first prompt.

.. py:function:: set_pre_input_hook(function=None)

   Call ``function()`` after the prompt is printed, before the keys are read.

.. py:function:: redisplay()

   Accepted for compatibility. It does nothing.

.. py:function:: callback_handler_install(prompt, callback)
.. py:function:: callback_handler_remove()
.. py:function:: callback_read_char()

   The callback interface. ``callback`` is called with each finished line,
   which ends in a newline.

.. py:function:: GetOutputFile()

   Return the console object, which can print in color.

.. py:data:: backend
   :type: str

   The string ``"pyreadline"``.

.. py:data:: rl

   The ``Readline`` object which holds the state: ``rl.mode`` is the current
   editing mode, and ``rl.mode.key_dispatch`` maps key tuples to commands.

Package ``pyreadline3``
-----------------------

.. py:module:: pyreadline3
   :synopsis: The implementation behind the readline module

.. py:data:: __version__
   :type: str

   The installed version of the package. The attribute is missing when the
   package is not installed as a distribution.

Importing the package on a system other than Windows raises
:exc:`RuntimeError`. The other modules (``pyreadline3.rlmain``,
``pyreadline3.console``, ``pyreadline3.modes``, ``pyreadline3.lineeditor``,
``pyreadline3.keysyms`` and ``pyreadline3.clipboard``) are not a supported
interface. Other projects import them, and the maintainers keep their names
working, but they can change.

Package ``pyreadline3.errors``
------------------------------

.. py:module:: pyreadline3.errors
   :synopsis: The exceptions of the package

Every exception of the package, each in a module of its own. Import them
from the package: ``from pyreadline3.errors import ReadlineError``. Their
``__module__`` names the module which defined them before, so that
``repr()``, tracebacks and pickles stay the same.

.. py:exception:: ReadlineError

   The base class of the errors of the package.

.. py:exception:: GetSetError

   A :exc:`ReadlineError` for a setting which cannot be read or written.

.. py:exception:: EscapeHistory

   An exception of the history, which nothing raises at present.

.. py:exception:: MockConsoleError

   Raised by the stand-in console when something tries to change it.

.. py:exception:: LeaveModeTryNext

   Raised by a key prompt of the Emacs mode to leave and pass the key to
   the mode below.

.. py:exception:: NotAWordError

   An :exc:`IndexError` which a positioner raises when the point is not in
   a word.
