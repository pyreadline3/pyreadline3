Changelog
=========

What changed for users of ``pyreadline3``, newest first. The sections follow
`Keep a Changelog <https://keepachangelog.com/en/1.1.0/>`_. New
versions are announced on the `releases page
<https://github.com/pyreadline3/pyreadline3/releases>`_, which you can watch.

Unreleased
----------

Changed
~~~~~~~

* **Line endings**: every text file of the wheel and of the source
  distribution ends its lines with CRLF, as on Windows. Most had LF before.
* **Workflows**: a step which checks out the repository stops after five
  minutes, so a checkout which stalls on a runner fails then, not after the
  30 minutes of its job.

Deprecated
~~~~~~~~~~

* Names which moved to modules of their own still import from their old
  places, with a ``DeprecationWarning``. Version 4.0 removes the old places:
  import these names from their new modules. Every exception of the
  package imports from ``pyreadline3.errors``.

  * ``pyreadline3.console.ansi``: ``AnsiState`` from
    ``pyreadline3.console.ansi_state``.
  * ``pyreadline3.error``: ``ReadlineError`` and ``GetSetError`` from
    ``pyreadline3.errors``.
  * ``pyreadline3.lineeditor.history``: ``EscapeHistory`` from
    ``pyreadline3.errors``.

Fixed
~~~~~

* **Types**: type checkers such as mypy use the types of ``pyreadline3``. The
  ``py.typed`` marker was only in three of its subpackages, where type
  checkers do not look, so they treated the whole package as untyped.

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
