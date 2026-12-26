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

* **Callback interface**: ``callback_read_char()`` reads a key, and calls the
  handler when the line is complete. It always failed with an
  ``AttributeError``.
* **Console events**: ``Console.peek()`` gives the next event when there is
  one. It always gave ``None``.
* **Waiting input**: ``event_available()`` of ``pyreadline3.Readline``
  tells whether there is input, as ``True`` or ``False``. It failed with an
  ``AttributeError`` when there was none.
* **Console functions**: ``Console.getchar()`` and ``Console.write_plain()``
  work. They always failed with a ``NameError``.
* **Default color as a number**: ``AnsiWriter(0x4F)`` works. Its
  ``write_color`` failed with an ``AttributeError``.
* **Own positions in the line**: a subclass of ``LinePositioner`` or
  ``LineSlice`` without ``__call__`` raises ``NotImplementedError`` when it is
  used. It gave ``None``, which failed later in another place.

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
