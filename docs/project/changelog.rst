Changelog
=========

What changed for users of ``pyreadline3``, newest first. The sections follow
`Keep a Changelog <https://keepachangelog.com/en/1.1.0/>`_. New
versions are announced on the `releases page
<https://github.com/pyreadline3/pyreadline3/releases>`_, which you can watch.

Unreleased
----------

Added
~~~~~

* **A new name of the settings file**: ``~/pyreadlinerc.py``, since the file is
  executed as Python, see :issue:`42`. The environment variable ``PYREADLINERC``
  names a file in another place, see :doc:`/guide/configuration`.

Deprecated
~~~~~~~~~~

* **pyreadlineconfig.ini**: the old name of the settings file still works when
  there is no ``pyreadlinerc.py``, until 6.0. Rename the file.

Fixed
~~~~~

* **Any character in the name of the history file**: ``history_filename`` in the
  settings file takes a name such as ``~/José.txt`` also when the output of the
  program goes to a file or a pipe. It went through the code page of the output,
  and reading or writing the history then failed with a ``UnicodeDecodeError``.
* **Security**: ``import readline`` runs only the settings file of the home
  folder. When the environment names no home folder, that is without
  ``USERPROFILE`` and ``HOMEPATH``, it ran ``pyreadlineconfig.ini`` of a folder
  named ``~`` in the current folder, which somebody else can have put there.
* **Settings file with a byte order mark**: a settings file saved as "UTF-8 with
  BOM", as some Windows editors do, is run. It was refused with a
  ``SyntaxError``, and none of its settings took effect.
* **Switching readline off**: with ``disable_readline(True)`` in the settings
  file, Python's own prompt of 3.13 and later loads its history again,
  ``readline.backend`` is the text ``"pyreadline"``, and functions such as
  ``get_line_buffer()`` and ``get_current_history_length()`` give an empty text
  or 0. ``backend`` was a function, and all of them gave ``None``.
* **The vi mode in the settings file**: after ``set_mode("vi")``, the functions
  ``bind_key``, ``un_bind_key``, ``bind_exit_key`` and ``un_bind_exit_key``
  change the keys of the vi mode. They changed those of the emacs mode, which
  had no effect. Settings on the lines before ``set_mode("vi")``, such as
  ``history_length``, hold too; they were lost.
* **Visible bell**: with ``bell_style("visible")`` in the settings file, the
  audible bell rings, as in GNU readline in a terminal without a visible one. It
  failed with a ``NotImplementedError``, and the line was lost.
* **parse_and_bind("set ...")**: ``set bell-style audible`` works; it was
  ignored. ``off`` switches off what is on or off, such as
  ``set allow-ctrl-c off``, and numbers are numbers: some settings took any text
  as on, or failed later. A line with the name of something else, such as
  ``set complete on``, is ignored. It replaced that part of the editing mode,
  and the next :kbd:`Tab` failed.
* **parse_and_bind("set editing-mode vi")** selects the vi mode, and
  ``set editing-mode emacs`` the emacs mode. The history, the completer and the
  hooks stay. The line was ignored.
* **parse_and_bind** takes ``"\t"`` in quotes for :kbd:`Tab`, ``"\r"`` for
  :kbd:`Enter` and ``"\e"`` for :kbd:`Escape`, as GNU readline does. It ignores a
  key which it does not know, such as ``"\e[1;5C"``, as it does an unknown
  command. All of these raised an ``IndexError``.
* **Ctrl+C in the callback interface**: with ``allow_ctrl_c(True)``, the first
  :kbd:`Ctrl+C` is a key, as in ``input()``. It failed with an
  ``AttributeError`` when no ``input()`` had run before.
* **Characters which the keyboard does not have**, such as ``€`` on an American
  one, are inserted when a terminal sends them or when they are typed as
  :kbd:`Alt` and digits of the number pad. They were lost.
* **Emoji** and other characters above ``U+FFFF`` are inserted when they are
  typed or pasted into the terminal. They became ``??``.
* **Text after an emoji** in the prompt or the line is shown whole. The last
  character was missing for every emoji before it.
* **Long lines with wide characters**, such as Chinese ones, taken from the
  history at the bottom of the window no longer leave a second prompt on the
  screen.
* **A second Console object** no longer takes the console from the program when
  it is deleted, or when it replaces the first one. Output and ``input()``
  failed after that.
* **Clipboard**: copied text no longer stays locked in memory, and a paste
  reads only the text. Text without an end, which another program may put
  there, gave the memory behind it too or stopped Python.
* **Names of keys**: ``bind_key`` and ``parse_and_bind`` know ``ESC``,
  ``RET``, ``RUBOUT``, ``SPC`` and ``DEL`` of GNU readline, ``Enter``, and the
  arrow keys as ``"\e[A"`` to ``"\e[D"``. A key bound as ``num_lock`` works. They
  were no valid keys, or had no effect.
* **Color escapes** in the prompt: ``ESC[m`` resets the colors, as ``ESC[0m``
  does, and ``ESC[01;32m`` is bold. Both were ignored in part, so a color went
  on after its end, or was not bright.
* **Debug log**: the log file of ``debug_output`` holds the messages as text,
  in UTF-8. Each line was written as ``b'...'``.
* **PYREADLINE_LOG**: a number, such as 1, a level in small letters or an
  unknown word in this environment variable no longer makes
  ``import readline`` fail with a ``ValueError``.
* **Pasting a table as a list**, with ``ipython_paste``, keeps the spaces in
  its texts: ``New York`` became ``NewYork``. Lines which end with ``\n`` only
  become rows too.
* **Up and Down** keep the text which was killed, so :kbd:`Ctrl+Y` still
  inserts it. They put a new line without it in the place of the line, and
  settings of the line were lost too.
* **Ctrl+K at the end of the line**, and :kbd:`Escape` on an empty line, kill
  nothing and keep the text killed before, as in GNU readline. They dropped
  it, so :kbd:`Ctrl+Y` had nothing to insert.
* **Ctrl+W and Alt+D** keep the word which they kill, and :kbd:`Ctrl+Y`
  inserts it, as in GNU readline. The commands ``backward_kill_word``,
  ``unix_line_discard`` and ``backward_kill_line``, which no key runs by
  default, do so too. The text was lost.
* **Undo** ends at the start of the line. :kbd:`Ctrl+Z` went on to the lines
  typed before, so an earlier answer to ``input()`` could come back.
* **Errors in the completer** end the list of completions, as in CPython, and
  the line goes on. An error in the function given to ``set_completer`` ended
  ``input()``, and the line was lost. A result which is not a string ends the
  list too.
* **The line after Ctrl+C** starts afresh. When :kbd:`Ctrl+C` interrupted a
  search with :kbd:`Ctrl+R` or :kbd:`Alt+P`, the next line was still in the
  search; a count such as that of :kbd:`Alt+3` applied to it, and :kbd:`Up`
  went on from the line of the history shown before.
* **Counts of several digits**: :kbd:`Alt+1` and then :kbd:`Alt+2` is a count
  of 12, as in GNU readline, and :kbd:`Alt+-` and then :kbd:`2` one of -2.
  They gave 2 and -8.
* **Keys after a count**: :kbd:`Enter` drops the count, which applied to the
  first key of the next line, so :kbd:`Alt+3`, :kbd:`Enter` and :kbd:`x` typed
  ``xxx``. The arrow keys, :kbd:`Backspace`, :kbd:`Space` and other keys with
  a name take the count. They did nothing.
* **The line being typed** comes back with :kbd:`Down`, :kbd:`Ctrl+N` and
  :kbd:`Alt+>` after a look at the history. :kbd:`Down` stayed on the last
  line which it found, or emptied the line, and :kbd:`Alt+>` gave the last
  line of the history, or failed with an ``IndexError`` and lost the line when
  the history was empty. :kbd:`Ctrl+P` no longer leaves the unfinished line
  in the history.
* **Alt+<** shows the first line of the history, as in GNU readline. The line
  did not change.
* **Lines given to the history as an object**, which only programs using the
  parts of the package do, are copied. ``callback_read_char()`` hands over the
  line buffer itself, which goes on changing with the next line.
* **Ctrl+Shift+V** with a clipboard which is empty or has only blank lines
  does nothing. It failed with an ``IndexError``, and the line was lost.
* **A search without a match** keeps the line, as in GNU readline.
  :kbd:`Ctrl+R`, and :kbd:`Alt+P` or :kbd:`Alt+N` with :kbd:`Enter` or
  :kbd:`Escape`, failed with an ``IndexError`` when no line of the history
  matched, and the line was lost.
* **A new search for the same text** finds the newest line again.
  :kbd:`Ctrl+R` or :kbd:`Alt+P` skipped it when the search before was for the
  same text. :kbd:`Alt+P` and :kbd:`Enter` without a text, again and again,
  go on to every match; they stopped at the second one.
* **Spaces in the text searched for** with :kbd:`Ctrl+R`, :kbd:`Ctrl+S`,
  :kbd:`Alt+P` and :kbd:`Alt+N` count. They were ignored, and so were the keys
  of the number pad.
* **Editing the line found** with :kbd:`Ctrl+R` or :kbd:`Ctrl+S`:
  :kbd:`Escape` ends the search and leaves the line found, and a key with a
  command, such as :kbd:`Left`, does so and runs its command. :kbd:`Ctrl+G`
  gives the line before the search back, also after :kbd:`Alt+P` and
  :kbd:`Alt+N`. This is as in GNU readline. :kbd:`Escape` accepted the line
  before the search as if :kbd:`Enter` were pressed, and the other keys did
  nothing.
* **Overwriting past the end of the line**, as with ``insert_text()`` after the
  vi command ``R``, appends the rest of the text. It failed with an
  ``IndexError``.
* **The last letter of a word** belongs to the word for the commands which
  change or delete the word at the cursor, such as ``upcase_word``. With the
  cursor on it, the word was changed without that letter.
* **transpose_words** swaps the word at the cursor with the word before it, as
  in GNU readline. With the cursor at the start of a word or in it, it swapped
  others.
* **Alt+F** moves to the end of the word, as in GNU readline and as its
  description says. It moved to the start of the next word.
* **Ctrl+U**, :kbd:`Ctrl+T`, :kbd:`Alt+T`, :kbd:`Alt+U`, :kbd:`Alt+L` and
  :kbd:`Alt+C` run the commands of GNU readline in the Emacs mode: kill the
  text before the cursor, swap characters or words, and change the case of a
  word. They did nothing.
* **Any character in the vi mode**: characters outside ASCII, such as ``é``, can
  be typed. The insert mode dropped them.
* **Ctrl+D in the vi mode** accepts a line with text, as in GNU readline, and so
  does :kbd:`Ctrl+Z`. They end the input only on an empty line. They always
  ended it, so the line was lost and the interactive prompt closed.
* **Counts of a yank in the vi mode**: ``2y2w`` yanks 4 words, as ``2d2w``
  deletes 4. It yanked 22.
* **The whole line in the vi mode**: ``dd`` deletes it, ``yy`` yanks it and
  ``cc`` changes it, as in vi. They did nothing.
* **After the last character in the vi mode**: ``p`` on an empty line, and
  ``a`` or ``p`` after :kbd:`End`, insert the text. They failed with an
  ``AssertionError``, and the line was lost. :kbd:`End` and :kbd:`Right` of the
  command mode stop on the last character, as in vi, and ``5|`` on an empty
  line stays at its start.
* **Text deleted in the vi mode** with ``D``, ``C``, ``s`` or ``S`` can be
  inserted with ``p``. It was not kept. A deletion which deletes nothing, such as
  ``x`` on an empty line, no longer clears the text kept before.
* **After R in the vi mode**, ``p`` and ``P`` insert the text. They wrote it over
  the line, and failed with an ``IndexError`` at its end.
* **Canceled commands in the vi mode**: :kbd:`Escape`, an arrow key or a key
  which makes no sense there ends a command such as ``d``, ``3`` or ``f`` which
  waits for more, and so does a motion which fails, such as ``fz`` without a
  ``z``. The command went on with the next keys: ``d``, :kbd:`Escape`, ``w``
  deleted a word.
* **dF in the vi mode**: ``dFx`` deletes back to the ``x`` and no further, and so
  do ``cFx`` and ``yFx``. They took one character more, before the ``x``.
* **; and , in the vi mode** also repeat ``t`` and ``T``. They repeated only ``f``
  and ``F``. After ``d``, ``c`` or ``y`` they take the character found, as ``f``
  does; ``d;`` left it.
* **Characters such as ² in the vi command mode** ring the bell, as other keys
  without a meaning do. They were taken for a count, and the next command
  failed with a ``ValueError``, which lost the line.
* **Backspace in the vi command mode** moves to the left, as ``h`` does, also
  after a command such as ``x``. There it ran that command again.
* **cw in the vi mode** on a word of one letter, or on the last letter of a
  word, changes only that. It changed the next word too. On a space, it changes
  that space.
* **r in the vi mode** takes only a character. A function key put a NUL character
  into the line. ``5rx`` replaces up to the end of the line and does not make it
  longer, and ``rx`` on an empty line does nothing.
* **Ctrl and Alt in the vi mode**: :kbd:`Ctrl+W` deletes the word before the
  cursor, :kbd:`Ctrl+U` everything before it, and :kbd:`Ctrl+H` one character, as
  in GNU readline. Other keys with :kbd:`Ctrl` or :kbd:`Alt` which have no meaning
  ring the bell. All of them typed their letter: :kbd:`Ctrl+W` typed ``W``.
* **The vi command v** works when the path of the temporary folder has a space or
  a sign such as ``&``, and when ``EDITOR`` is such a path without quotes.
  ``EDITOR`` may still have arguments, such as ``code --wait``.
* **The vi command v and any character**: the text goes to the editor in UTF-8.
  A character outside the code page of Windows made the command fail with a
  ``UnicodeEncodeError``, and the line was lost.
* **The end of the line after the vi command v**: the line which comes back from
  the editor no longer has the line end which most editors add to a file.
* **u after the vi command v** takes back only the edit in the editor. It took
  back the change before it as well.
* **A long history** loads about five times faster, and with it the interactive
  prompt starts sooner, see :issue:`17`.

Versions
--------

.. toctree::
   :maxdepth: 2

   changelog/5.0
   changelog/4.0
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
