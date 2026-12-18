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
