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
* **Inserting a key as it is**: ``quoted_insert``, which no key runs by default,
  inserts the next key, also a control character such as :kbd:`Ctrl+A`. It
  failed with a ``TypeError``, and the line was lost.
* **Meta as a key of its own**: ``prefix_meta``, which no key runs by default,
  makes the next key a Meta key, as :kbd:`Esc` does in GNU readline. It failed
  with an ``AttributeError``, and the line was lost.
* **NUL characters** in text which is pasted, or inserted with
  ``insert_text()``, are dropped: Python cannot return them from ``input()``.
  They made it fail with a ``TypeError``, and the line was lost.
* **Back to the end of a word**: ``backward_word_end`` and
  ``backward_word_end_extend_selection``, which no key runs by default, move
  back to the end of the previous word. They moved forward.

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
