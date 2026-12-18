Changelog
=========

What changed for users of ``pyreadline3``, newest first. The sections follow
`Keep a Changelog <https://keepachangelog.com/en/1.1.0/>`_. New
versions are announced on the `releases page
<https://github.com/pyreadline3/pyreadline3/releases>`_, which you can watch.

Unreleased
----------

Fixed
~~~~~

* **Security**: the vi command ``v``, which edits the line in an external
  editor, creates its temporary file at once with ``tempfile.mkstemp``,
  readable by the user only. It only chose a free name before, which another
  program could take first.
* **Processor time**: waiting for a key no longer keeps a core busy, as it did
  since 3.5.6. A key still ends the wait at once, and Python gets control back
  every 50 ms, so :kbd:`Ctrl+C` still interrupts at once and an input hook such
  as that of ``tkinter`` still runs, see :issue:`47`.
* **Input from NUL**: ``input()`` raises ``EOFError`` at once, as Python does
  without ``readline``, when the standard input is ``NUL``, as in
  ``python script.py < NUL``. It waited for ever.
* **Scrollback**: no line of output is lost any more when the prompt reaches
  the bottom of the window. Each time the window scrolled to keep a free line
  below the prompt, its top line was dropped instead of moving to the
  scrollback, see :issue:`40`.
* **Ctrl+L** redraws the prompt and the line at the top of the cleared screen,
  as GNU readline does. It drew them where they were before, so typing went on
  at the bottom of an empty window, see :issue:`43`.
* **Colors in the settings file**: ``set_prompt_color`` and
  ``set_input_color`` color the prompt and the text typed. They raised
  ``AttributeError``, which made ``import readline`` fail, and the colors
  they set were reset afterwards.
* **Errors in the settings file** are reported on the standard error with the
  file and the line, and ``import readline`` goes on with the lines before
  the error, as GNU readline does. Any error, such as a typo, made
  ``import readline`` fail, and with it the interactive prompt.
* **Hooks which raise**: an error in the function given to
  ``set_startup_hook`` or ``set_pre_input_hook`` is ignored, as in CPython,
  and ``input()`` goes on. It printed the error, then a ``NameError``, and
  ``input()`` returned an empty line at once.
* **Any character in the history file**: the history is saved in UTF-8, the
  encoding of Python's own prompt of 3.13 and later. Characters outside the
  code page of Windows, such as Chinese ones on a Western system, were saved
  as ``?``. Files of older versions still load, see :issue:`3`.
* **History length**: a negative length, such as the -1 of
  ``set_history_length(-1)``, saves the whole history, and a length of 0
  saves no line, as in CPython. -1 dropped the oldest line at every save, other
  negative lengths saved too few lines, and 0 saved everything.
* **Package without its metadata**: ``import readline`` no longer fails with
  an ``AttributeError`` when the package is copied into a folder, vendored or
  zipped, so that Python finds no installed distribution. ``__version__`` is
  then ``"0+unknown"``.
* **History shared with Python's own prompt**: the history file ends its
  lines with ``\n``, as Python's own prompt of 3.13 and later does. That
  prompt read a file ending its lines with ``\r\n`` as one multi-line entry.
  Files with either line end are still read.
* **Ctrl+Y** inserts the text which :kbd:`Ctrl+K` or :kbd:`Escape` killed, as
  in GNU readline. It failed with a ``TypeError``, and the line was lost.
* **Ctrl+R** searches the first line of the history too. When only that line
  matched, it failed with an ``IndexError`` and the line was lost; pressed
  again, it stopped at the line after it, which did not match.
* **Ctrl+R and Ctrl+S pressed again** stay on the last match when no line
  further on matches, as in GNU readline. They went to a line which did not
  match, and :kbd:`Enter` took it.
* **Ctrl+R** shows the prompt ``reverse-i-search``. It showed
  ``forward-i-search``, although it searched backward.
* **Alt+P and Alt+N** search the history for a text which you type. They
  failed at once with a ``TypeError``, and the line was lost.
* **Alt+P or Alt+N and then Enter without a text** search again for the
  previous text, as in GNU readline, or keep the line if there was none. They
  failed with an ``UnboundLocalError``, and the line was lost.

Versions
--------

.. toctree::
   :maxdepth: 2

   changelog/3.5
   changelog/3.4

Before ``pyreadline3``
----------------------

.. toctree::
   :maxdepth: 1

   changelog/legacy
