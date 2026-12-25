Key bindings
============

This page lists the keys which are bound when no settings file changes them.
It was written from the key tables of the editing modes in the source
(``modes/emacs_mode.py`` and ``modes/vi_mode.py``). To see the bindings of your own installation, including your changes, look at
``readline.rl.mode.key_dispatch``. To change them, see
:doc:`configuration`.

The package has two editing modes: ``emacs`` (the default) and ``vi``. The mode is chosen in the settings file with ``set_mode`` (see
:doc:`configuration`).

Keys which end the line or the program
--------------------------------------

.. list-table::
   :header-rows: 1
   :widths: 25 75

   * - Key
     - Effect
   * - :kbd:`Return`
     - Accepts the line.
   * - :kbd:`Ctrl-D`, :kbd:`Ctrl-Z`
     - On an empty line (emacs mode): end of input, which makes
       ``input()`` raise ``EOFError``. On a line with text, :kbd:`Ctrl-D`
       deletes the character at the cursor and :kbd:`Ctrl-Z` undoes the last
       change.
   * - :kbd:`Ctrl-C`
     - Raises ``KeyboardInterrupt``. If the setting ``allow_ctrl_c(True)`` is
       made, one press does nothing by default, and two presses within
       ``ctrl_c_tap_time_interval`` seconds (0.3 by default) raise it.

:kbd:`Tab` has no binding in emacs mode, so it does nothing until a program
binds it with ``readline.parse_and_bind("tab: complete")``. Python's ``site``
module does that at an interactive prompt, and ``cmd`` does it in
``cmdloop()``.

Emacs mode
----------

Moving
~~~~~~

.. list-table::
   :header-rows: 1
   :widths: 40 60

   * - Keys
     - Command
   * - :kbd:`Left`, :kbd:`Ctrl-B`
     - ``backward_char``
   * - :kbd:`Right`, :kbd:`Ctrl-F`
     - ``forward_char``
   * - :kbd:`Home`, :kbd:`Ctrl-A`
     - ``beginning_of_line``
   * - :kbd:`End`, :kbd:`Ctrl-E`
     - ``end_of_line``
   * - :kbd:`Alt-B`, :kbd:`Ctrl-Left`
     - ``backward_word``
   * - :kbd:`Alt-F`
     - ``forward_word`` (to the end of the word)
   * - :kbd:`Ctrl-Right`
     - ``forward_word_end`` (to the end of the word)
   * - :kbd:`Ctrl-L`, :kbd:`Clear`
     - ``clear_screen``

History
~~~~~~~

.. list-table::
   :header-rows: 1
   :widths: 40 60

   * - Keys
     - Command
   * - :kbd:`Up`
     - ``history_search_backward``: the previous line which starts with the
       text before the cursor (any line when the cursor is at the start)
   * - :kbd:`Down`
     - ``history_search_forward``: the same, in the other direction
   * - :kbd:`Ctrl-P`, :kbd:`Ctrl-N`
     - ``previous_history``, ``next_history``: step through the lines
   * - :kbd:`Alt-<`, :kbd:`Alt->`
     - ``beginning_of_history``, ``end_of_history``
   * - :kbd:`Ctrl-R`
     - ``reverse_search_history``: incremental search, backward.
       :kbd:`Return` accepts the line found, :kbd:`Escape` and any key with
       a command go on editing it, and :kbd:`Ctrl-G` gives the line before the
       search back.
   * - :kbd:`Ctrl-S`, :kbd:`Ctrl-Shift-R`
     - ``forward_search_history``: incremental search, forward
   * - :kbd:`Alt-P`, :kbd:`Alt-N`
     - ``non_incremental_reverse_search_history``,
       ``non_incremental_forward_search_history``

Changing text
~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1
   :widths: 40 60

   * - Keys
     - Command
   * - :kbd:`Delete`, :kbd:`Ctrl-D`
     - ``delete_char``
   * - :kbd:`Backspace`, :kbd:`Ctrl-H`
     - ``backward_delete_char``
   * - :kbd:`Ctrl-Backspace`
     - ``backward_delete_word``
   * - :kbd:`Ctrl-Delete`
     - ``forward_delete_word``
   * - :kbd:`Ctrl-K`
     - ``kill_line``: delete to the end of the line, into the kill ring
   * - :kbd:`Alt-D`
     - ``kill_word``
   * - :kbd:`Ctrl-W`
     - ``unix_word_rubout``: delete the word before the cursor
   * - :kbd:`Ctrl-U`
     - ``unix_line_discard``: delete the text before the cursor, into the kill
       ring
   * - :kbd:`Ctrl-T`, :kbd:`Alt-T`
     - ``transpose_chars``, ``transpose_words``: swap the two characters or
       words at the cursor
   * - :kbd:`Alt-U`, :kbd:`Alt-L`, :kbd:`Alt-C`
     - ``upcase_word``, ``downcase_word``, ``capitalize_word``: change the
       case of the word at the cursor
   * - :kbd:`Escape`
     - ``kill_whole_line``: clears the line (this differs from GNU Readline,
       where :kbd:`Esc` is the Meta prefix)
   * - :kbd:`Ctrl-Y`
     - ``yank``: insert the last killed text
   * - :kbd:`Ctrl-Z`, :kbd:`Ctrl-_`
     - ``undo``
   * - :kbd:`Alt-0` to :kbd:`Alt-9`, :kbd:`Alt--`
     - ``digit_argument``: a count for the next command

Selection and clipboard
~~~~~~~~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1
   :widths: 40 60

   * - Keys
     - Command
   * - :kbd:`Shift-Left`, :kbd:`Shift-Right`
     - extend the selection by a character
   * - :kbd:`Ctrl-Shift-Left`, :kbd:`Ctrl-Shift-Right`
     - extend the selection by a word
   * - :kbd:`Shift-Home`, :kbd:`Shift-End`
     - extend the selection to the start or the end of the line
   * - :kbd:`Ctrl-M`
     - ``set_mark``
   * - :kbd:`Ctrl-Q`
     - ``copy_region_to_clipboard``: copy the text between mark and cursor
   * - :kbd:`Ctrl-V`
     - ``paste``: paste the first line of the clipboard
   * - :kbd:`Ctrl-Shift-V`
     - ``paste_mulitline_code`` (the name is spelled so in the source): paste
       the lines of the clipboard, without empty lines, one line at a time
   * - :kbd:`Alt-V`
     - ``ipython_paste``: paste, and change a short path to forward slashes
       with escaped spaces, or text with tabs to a Python list of lists (see
       ``enable_ipython_paste_for_paths``)

``copy_selection_to_clipboard`` and ``cut_selection_to_clipboard`` exist but
have no key by default; the sample settings file binds them to
:kbd:`Ctrl-Shift-X` and :kbd:`Ctrl-X`.

Number pad keys, :kbd:`Space`, :kbd:`Shift-Space` and :kbd:`Ctrl-Space`
insert their character. Every other key without a binding does nothing, and a
plain character inserts itself.

Vi mode
-------

The line starts in insert mode. :kbd:`Escape` switches to command mode. The
cursor is thin in insert mode and a block in command mode.

.. list-table::
   :header-rows: 1
   :widths: 40 60

   * - Keys
     - Effect
   * - :kbd:`Return`
     - accept the line, from either mode
   * - :kbd:`Ctrl-D`, :kbd:`Ctrl-Z`
     - end of input (``EOFError``) on an empty line; on a line with text, accept
       it
   * - :kbd:`Tab`
     - complete the word, when the line has text; on an empty line it types
       spaces up to the next tab stop of four
   * - :kbd:`Up`, :kbd:`Down`
     - previous and next history line, and a switch to insert mode
   * - :kbd:`Ctrl-P`, :kbd:`Ctrl-N`
     - previous and next history line
   * - :kbd:`Ctrl-W`, :kbd:`Ctrl-U`
     - delete the word, or everything, before the cursor
   * - :kbd:`Ctrl-H`
     - the same as :kbd:`BackSpace`
   * - :kbd:`Ctrl-R`
     - redo
   * - :kbd:`Left`, :kbd:`Right`, :kbd:`Home`, :kbd:`End`, :kbd:`Delete`
     - move, and delete the character

In command mode, these keys work as in vi, with a count before them where it
makes sense:

* motions: ``h`` ``l`` ``0`` ``^`` ``$`` ``|`` ``w`` ``W`` ``e`` ``E``
  ``b`` ``B`` ``f`` ``F`` ``t`` ``T`` ``;`` ``,`` ``%``; ``j`` and ``k``
  step through the history
* insert: ``i`` ``I`` ``a`` ``A``; ``R`` overwrites, ``r`` replaces one
  character
* change and delete: ``x`` ``X`` ``d`` ``D`` ``s`` ``S`` ``c`` ``C`` ``~``
* copy: ``y`` ``Y`` ``p`` ``P``
* the whole line: ``dd`` ``cc`` ``yy``
* ``u`` undo, ``U`` undo all changes of the line, ``.`` repeat the last
  edit
* ``/`` search the history, ``n`` and ``N`` repeat the search
* ``*`` insert all completions of the word
* ``v`` edit the line in an external editor (the one named by the
  environment variable ``EDITOR``, otherwise ``notepad``)

Other keys ring the bell (see ``bell_style`` in :doc:`configuration`).
