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
  editor, creates its temporary file at once with ``tempfile.mkstemp``. It
  only chose a free name before, which another program could take first.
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
* :kbd:`Ctrl+L` redraws the prompt and the line at the top of the cleared
  screen, as GNU readline does. It drew them where they were before, so typing
  went on at the bottom of an empty window, see :issue:`43`.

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
