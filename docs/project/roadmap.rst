Roadmap
=======

What is known to be wrong or missing, in the rough order of the work. Each
item is a pull request of its own. What is finished moves to the
:doc:`changelog`.

Order of the releases
---------------------

1. **3.x**: the refactoring, which changes no behavior. Names which move to
   modules of their own stay importable from their old place, with a
   ``DeprecationWarning``.
2. **4.0**: the reorganization of the package, and the break of its API: the
   deprecated names are removed. It needs Python 3.11 or newer: 3.8, 3.9 and
   3.10 are past their support, and the last 3.x release stays for them.
3. **4.x**: the bug fixes, after the break of the API. Their pull requests
   wait until then.

Bugs
----

* Waiting for a key keeps the processor busy (:issue:`47`), and an empty
  standard input, such as ``NUL``, makes ``input()`` hang.
* A line of output is lost from the scrollback when the prompt reaches the
  bottom of the window (:issue:`40`). The trouble in
  Visual Studio Code (:issue:`45`) may have the same
  cause.
* :kbd:`Ctrl+L` clears the screen but leaves the prompt where it was
  (:issue:`43`).
* The history file is written in the encoding of the system, which loses
  other characters (:issue:`3`).
* A history length of -1, which means no limit, drops the oldest command at
  every save, and a length of 0 saves everything.
* ``set_prompt_color`` and ``set_input_color`` in the settings file fail.
* An error in the settings file makes ``import readline`` fail.
* ``set_mode("vi")`` in the settings file does not make ``bind_key`` bind in
  the vi mode.
* A startup hook which fails hides its traceback behind a ``NameError``.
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

The tests which are marked as expected failures, ``xfail``, show these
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
* One public function per module; its helpers stay in it, with a leading
  underscore. 18 modules have several public functions, among them the
  clipboard and key backends, which pair functions such as
  ``get_clipboard_text`` and ``set_clipboard_text``, and so need a design
  first. Maybe before 4.0, with a ``DeprecationWarning`` on the old names,
  which 4.0 removes.

Version 4.0
-----------

* Remove the old places of the names which moved to modules of their own:
  they warn since 3.6.0 or 3.7.0, see the :doc:`changelog`.
* Drop the names which ``__all__`` keeps only for star imports, so that ``from module import *``
  gives only the interface of a module, its ``__all__``.
