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

* **Any character in the history file**: the history is saved in UTF-8, the
  encoding of Python's own prompt of 3.13 and later. Characters outside the
  code page of Windows, such as Chinese ones on a Western system, were saved
  as ``?``. Files of older versions still load, see :issue:`3`.
* **History length**: a negative length, such as the -1 of
  ``set_history_length(-1)``, saves the whole history, and a length of 0
  saves no line, as in CPython. -1 dropped the oldest line at every save, other
  negative lengths saved too few lines, and 0 saved everything.
* **History shared with Python's own prompt**: the history file ends its
  lines with ``\n``, as Python's own prompt of 3.13 and later does. That
  prompt read a file ending its lines with ``\r\n`` as one multi-line entry.
  Files with either line end are still read.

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
