Changelog
=========

What changed for users of ``pyreadline3``, newest first. The sections follow
`Keep a Changelog <https://keepachangelog.com/en/1.1.0/>`_. New
versions are announced on the `releases page
<https://github.com/pyreadline3/pyreadline3/releases>`_, which you can watch.

Unreleased
----------

The code which runs at your prompt is identical to that of 3.5.6.

Added
~~~~~

* **Python 3.13, 3.14 and 3.15** are declared as supported, and the tests run
  on every version from 3.8 on, see :issue:`48`.

Changed
~~~~~~~

* **Trusted publishing**: releases are uploaded to PyPI by GitHub, without a
  stored password, see :issue:`46`.
* The package is built with ``hatchling``. The ``dev`` extra is replaced by
  dependency groups, which concern only those who develop the package.
* The metadata names the license as ``BSD-3-Clause``, in the new
  ``License-Expression`` field. The license is the same.
* For distributors: a build from source needs ``hatchling`` and ``hatch-vcs``
  instead of ``setuptools``, and the license file is ``LICENSE.md``.

Documentation
~~~~~~~~~~~~~

* A new guide covers the settings file, the key bindings, the history and the
  supported Python versions, see :issue:`1`, :issue:`7` and :issue:`8`.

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
