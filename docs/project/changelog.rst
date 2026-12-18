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
