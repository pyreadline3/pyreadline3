Configuration
=============

.. warning::

   The settings file is **executed as Python code**, with the full rights of
   the user who runs Python, every time the ``readline`` module is first
   imported. Anyone who can write the file can run code in every Python
   program of that user. Keep it in your home folder, do not copy one from a
   source you do not trust, and do not make it writable by others.

An error in the file, such as a typo, is reported on the standard error with
the file and the line, as GNU readline does for ``~/.inputrc``. The lines
before the error take effect, the rest of the file does not, and
``import readline`` goes on.

The file
--------

The settings file is ``pyreadlinerc.py`` in your home folder
(``~/pyreadlinerc.py``, which is ``%USERPROFILE%\pyreadlinerc.py`` on
Windows). The environment variable ``PYREADLINERC`` names another file, with
its full path or with a path which starts with ``~``; no other settings file
is read then. A relative path is ignored, as it would run a file of whatever
folder Python is started in.

Without the file, or when the environment names no home folder with its drive,
the defaults apply. The file is read once, when ``readline`` is imported;
changes need a new Python process.

.. deprecated:: 5.1
   The settings file was called ``pyreadlineconfig.ini``, although it is not an
   INI file. That name is still read when there is no ``pyreadlinerc.py``, with
   a ``DeprecationWarning``, which Python hides by default. Version 6.0 will not
   read it any more. Rename the file; its contents stay the same.

The file is a Python script. Save it in UTF-8, with or without a byte order
mark; in another encoding, characters outside ASCII are reported as an error.
The functions of this page are available in it as global names, with no
``import``. A sample file is installed with the package, as
``pyreadline3/configuration/pyreadlineconfig.ini`` in ``site-packages``. Copy
it to your home folder as ``pyreadlinerc.py`` and edit it. Lines which start
with ``#`` are comments, as in any Python file.

.. code-block:: python

   # ~/pyreadlinerc.py
   history_filename("~/.my_python_history")
   history_length(1000)
   bind_key("Control-w", "backward_kill_word")
   bell_style("none")

Editing mode
------------

``set_mode(name)``
   Select the editing mode: ``"emacs"`` (the default) or ``"vi"``. See
   :doc:`key-bindings`. The mode ``"notemacs"`` is gone in 4.0: a settings
   file which selects it gets ``"emacs"`` and a message. The lines after
   ``set_mode`` which bind or unbind keys, such as ``bind_key``, change the
   keys of that mode; those before it change the keys of the ``emacs`` mode.
   The other settings hold for both modes.

Key bindings
------------

``bind_key(key, command)``
   Bind a key to a command, in the mode which ``set_mode`` selected on a line
   before, or in the ``emacs`` mode. ``command`` is the name of a method of
   that mode, such as ``"kill_line"`` (the names of :doc:`key-bindings`). It can also be a function which takes the mode and
   the key event as arguments. An unknown name prints a message and binds
   nothing.

``un_bind_key(key)``
   Remove the binding of a key.

``bind_exit_key(key)``
   Make a key end the input when it is pressed on an empty line. By default
   these are :kbd:`Ctrl-D` and :kbd:`Ctrl-Z`.

``un_bind_exit_key(key)``
   Remove such a key.

A key is written as a string. It is a single character (``"x"``), or the name
of a key: ``"Return"``, ``"Tab"``, ``"Escape"``, ``"Space"``, ``"BackSpace"``,
``"Delete"``, ``"Insert"``, ``"Home"``, ``"End"``, ``"Left"``, ``"Right"``,
``"Up"``, ``"Down"``, ``"Prior"`` (page up), ``"Next"`` (page down),
``"F1"`` to ``"F24"``, ``"numpad0"`` to ``"numpad9"``, and a few more. The
case of key names does not matter. Any number of the prefixes ``Control-``
(or ``Ctrl-``), ``Alt-`` (or ``Meta-``) and ``Shift-`` can come before it,
for example ``"Control-Shift-v"``. For ``bind_key`` to a letter, the letter is
lowercased, so ``"Control-W"`` and ``"Control-w"`` are the same key.

Completion
----------

``completer_delims(characters)``
   The characters which end a word for tab completion. The default in the
   code is the string ``" \t\n\"\\'`@$><=;|&{("``. The sample file adds ``?``.

``show_all_if_ambiguous(value)``
   ``"on"`` (the default) lists all matches when more than one remains after
   the common prefix is inserted. With any other value the bell rings.

``mark_directories(value)``
   ``"on"`` (the default) adds the path separator to the directories among
   file name completions. It applies to ``complete_filesystem`` only.

``complete_filesystem(value)``
   ``"on"`` completes file names when the completer function of the program
   gives no match. The default is ``"off"``.

Appearance and bell
-------------------

``bell_style(style)``
   ``"none"`` (the default), ``"audible"`` or ``"visible"``. ``"visible"`` rings
   the audible bell, as GNU readline does in a terminal without a visible one.
   Any other value raises ``ReadlineError`` when the bell would ring.

``set_prompt_color(name)``, ``set_input_color(name)``
   The color of the prompt and of the text typed. The names are ``black``,
   ``gray``, ``white``, the dark colors ``darkred``, ``darkgreen``,
   ``darkyellow``, ``darkblue``, ``darkmagenta``, ``darkcyan``, and the bright
   colors ``red``, ``green``, ``yellow``, ``blue``, ``magenta``, ``cyan``. An
   unknown name gives gray.

History
-------

``history_filename(path)``
   The file which ``read_history_file()`` and ``write_history_file()`` use
   when called without a name. A leading ``~`` is expanded. See
   :doc:`history`.

``history_length(count)``
   The number of lines ``write_history_file()`` saves. See :doc:`history`.

Clipboard and interrupts
------------------------

``allow_ctrl_c(value)``
   With ``True``, a single :kbd:`Ctrl-C` is passed to the editor as a key,
   so it can be bound, for example to copy the selection, and two presses
   within ``ctrl_c_tap_time_interval`` raise ``KeyboardInterrupt``. The
   default is ``False``: every :kbd:`Ctrl-C` raises it.

``ctrl_c_tap_time_interval(seconds)``
   The time window for the double press, 0.3 by default.

``kill_ring_to_clipboard(value)``
   With ``True``, text which a kill command removes is also copied to the
   Windows clipboard. The default is ``False``.

``enable_ipython_paste_for_paths(value)``
   With ``True`` (the default), the paste command ``ipython_paste`` changes
   a short clipboard text of one line (under 300 characters, no tab) to
   forward slashes and escapes its spaces. Whatever this is set to, text
   with tabs, such as cells of a spreadsheet, is pasted as a Python list of
   lists.

Switching it off and debugging
------------------------------

``disable_readline(value)``
   With ``True``, ``import readline`` still succeeds, but the functions of
   the module do nothing, and the prompt functions of Python are not replaced.
   The functions give what they give before the first input: for example,
   ``get_current_history_length()`` gives 0.

``debug_output(mode, filename="pyreadline_debug_log.txt")``
   ``"on"`` writes a log to ``filename`` in the current folder and to a
   socket on the local machine; ``"on_nologfile"`` uses the socket only;
   any other value switches logging off. It is meant for the development of
   this package.

Names for use in the file
-------------------------

``version``
   The version of ``pyreadline3`` as a string.

``mode``, ``modes``
   The name of the ``emacs`` mode, and a dictionary of the editing modes
   by name.
