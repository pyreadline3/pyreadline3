pyreadline3
===========

|tests| |pypi| |pyversions| |monthly| |license|

.. |tests| image:: https://github.com/pyreadline3/pyreadline3/actions/workflows/tests.yml/badge.svg
    :target: https://github.com/pyreadline3/pyreadline3/actions/workflows/tests.yml
    :alt: Tests

.. |pypi| image:: https://img.shields.io/pypi/v/pyreadline3
    :target: https://pypi.org/project/pyreadline3/
    :alt: PyPI version

.. |pyversions| image:: https://img.shields.io/pypi/pyversions/pyreadline3
    :target: https://pypi.org/project/pyreadline3/
    :alt: Python versions

.. |monthly| image:: https://img.shields.io/pypi/dm/pyreadline3?label=downloads%2Fmonth
    :target: https://pypistats.org/packages/pyreadline3
    :alt: Monthly downloads

.. |license| image:: https://img.shields.io/pypi/l/pyreadline3
    :target: https://github.com/pyreadline3/pyreadline3/blob/master/LICENSE.md
    :alt: License

``pyreadline3`` gives Python on Windows the :mod:`readline` module which it
does not have: line editing, a history and tab completion at the prompt of the
console. It is written in Python on top of ``ctypes`` and has no dependencies.

.. code-block:: bash

   pip install pyreadline3

After that, ``import readline`` works on Windows, and the programs which use
it, such as ``cmd``, ``pdb`` and ``rlcompleter``, get their line editing.

New here? :doc:`guide/overview` explains what the package does and when you
need it.

.. toctree::
   :maxdepth: 1
   :caption: Getting started

   getting-started/installation
   getting-started/quickstart

.. toctree::
   :maxdepth: 1
   :caption: Guide

   guide/overview
   guide/python-versions
   guide/key-bindings
   guide/configuration
   guide/history
   guide/library

.. toctree::
   :maxdepth: 1
   :caption: Reference

   reference/index

.. toctree::
   :maxdepth: 1
   :caption: Project

   project/development
   project/type-ignores
   project/changelog
   project/migration-5.0
   project/migration-4.0
   project/roadmap
   project/license
