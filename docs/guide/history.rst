History
=======

Which file is used
------------------

Three places can name the history file, and they do not agree:

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - Who
     - File
   * - Python's ``site`` module, at an interactive prompt
     - ``~/.python_history``. It reads this file when the prompt starts and
       writes it when Python exits, passing the name explicitly. Python 3.13
       and later use the file in ``PYTHON_HISTORY`` when that is set.
   * - ``pyreadline3``, when ``read_history_file()`` or
       ``write_history_file()`` is called without a name
     - ``~/.history`` (the library default)
   * - The settings file
     - whatever ``history_filename(path)`` sets. It replaces the library
       default only.

In short: at the interactive prompt, the history is ``~/.python_history``,
whatever the settings file says. A program of your own which calls
``readline.read_history_file()`` with no argument uses ``~/.history`` unless
``history_filename`` says otherwise. ``~`` is your home folder, the same one
the settings file lives in.

The sample settings file sets ``history_filename("~/.pythonhistory")``. That
is not the file ``site`` uses (the name lacks the underscore of
``.python_history``), so copying the sample does not change which file the
prompt uses. It does change how many lines are saved: the sample sets
``history_length(200)``.

.. code-block:: python

   import atexit
   import readline

   HISTORY = "my_program_history.txt"
   try:
       readline.read_history_file(HISTORY)
   except OSError:
       pass
   atexit.register(readline.write_history_file, HISTORY)

Length
------

The default length is 100. ``readline.get_history_length()`` returns it, and
``readline.set_history_length(n)`` or ``history_length(n)`` in the settings
file change it. As in CPython, a negative length, such as -1, means no limit,
and 0 saves no line.

The length limits one thing only: the number of lines which
``write_history_file()`` saves, the newest ones. The history in memory is not
cut, and ``read_history_file()`` loads every line of the file, so a file
written by another program can be longer than the length. Use
``get_current_history_length()`` for the number of lines in memory.

Which lines are kept
--------------------

* ``add_history()`` ignores an empty line and a line equal to the last line
  of the history.
* ``get_history_item(index)`` counts from 1, as in CPython. An index after
  the last line raises ``IndexError``, and 0 or a negative index counts from
  the end of the history, where CPython returns ``None``.
* The file holds one line of text per history line, in UTF-8 and ending in
  ``\n``, as Python's own prompt of 3.13 and later writes it. Lines ending in
  ``\r\n`` are read too. A line which is not UTF-8, as older versions wrote in
  the code page of Windows, is read in that code page.
* ``clear_history()`` empties the history in memory only.

When the file does not exist
----------------------------

``read_history_file()`` on a file which cannot be opened (``OSError``) does
not raise. It empties the history in memory instead. ``write_history_file()``
raises the error when it cannot write.
