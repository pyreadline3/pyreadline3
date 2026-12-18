Roadmap
=======

What is known to be wrong or missing, in the rough order of the work. Each
item is a pull request of its own. What is finished moves to the
:doc:`changelog`.

Bugs
----

* In Visual Studio Code 1.109 and later, the prompt is not shown after the
  output reaches the bottom of the terminal (:issue:`45`). Not reproduced yet;
  check it again since the fix of :issue:`40`, which changed how the window
  scrolls for the prompt.
* The ``notemacs`` editing mode stops at the first key with "Readline internal
  error": it has no ``process_keyevent``.
* A history length of -1, which means no limit, drops the oldest command at
  every save, and a length of 0 saves everything.
* The history file ends its lines with ``\r\n``. Python's own prompt of 3.13
  and later, which shares ``~/.python_history``, takes a line ending in
  ``\r`` for part of a multi-line entry, so it reads the whole file as one
  entry. It writes ``\n``.
* ``set_mode("vi")`` in the settings file does not make ``bind_key`` bind in
  the vi mode.
* The vi command ``v`` passes ``EDITOR`` and the name of the file to the shell
  without quotes, so a temporary folder with a space in its path breaks it.
* The startup hook runs only before the first input, and a pre-input hook
  which raises is removed. In CPython both run before every input.
* :kbd:`Ctrl+Y` after :kbd:`Ctrl+K` fails with a ``TypeError`` and loses the
  line. Killing a word does not keep it for :kbd:`Ctrl+Y`.
* :kbd:`Ctrl+R` fails with an ``IndexError`` when only the first line of the
  history matches. Pressed again, it stops at lines which do not match, and it
  shows the prompt of the forward search.
* :kbd:`Alt+P` and then :kbd:`Enter`, without a text to search, fails.
* :kbd:`Alt+1` and then :kbd:`Alt+2` repeats a command 2 times, not 12.
* ``parse_and_bind`` ignores ``set editing-mode vi``.
* In the vi mode, :kbd:`Ctrl+D` ends the input although the line has text, and
  ``dd`` does nothing.

The tests in ``tests/unit`` which are marked as expected failures show these
and smaller differences in detail.

Speed
-----

* Loading a long history is slow (:issue:`17`).
* ``import readline`` takes longer than it should.

Compatibility with CPython
--------------------------

* ``get_history_item`` with an index which does not exist raises
  ``IndexError``, and returns the last item for 0, instead of ``None``.
* Functions of ``readline`` which are missing here: ``append_history_file``,
  ``remove_history_item``, ``replace_history_item``, ``set_auto_history``,
  ``get_completion_type`` and ``set_completion_display_matches_hook``.

To be decided
-------------

* The settings file is executed as Python although it is called ``.ini``
  (:issue:`42`).
* The default name and length of the history file (:issue:`4`, :issue:`2`).
* A way to turn the package off and on again in a running program (:issue:`16`).

Structure
---------

* Split the files which are longer than 300 lines or hold several classes.
  ``tests/test_repository_rules.py`` lists them.
* Raise the test coverage, the console code first.
* Type hints for the older modules, which ``mypy`` skips for now.
