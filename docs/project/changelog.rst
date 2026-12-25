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
* **Package without its metadata**: ``import readline`` no longer fails with
  an ``AttributeError`` when the package is copied into a folder, vendored or
  zipped, so that Python finds no installed distribution. ``__version__`` is
  then ``"0+unknown"``.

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
