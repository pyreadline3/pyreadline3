Development
===========

Setup
-----

The project uses `uv <https://docs.astral.sh/uv/>`_ and a ``Makefile``.
Install ``uv`` and ``make``, clone the repository, and run:

.. code-block:: bash

   make install   # create the environment from uv.lock
   make           # list all targets

All development dependencies are dependency groups in ``pyproject.toml``
(``test``, ``lint``, ``docs`` and ``dev``). The package itself has no
dependencies. The code runs on Windows only, so the tests need Windows.

Make targets
------------

.. list-table::
   :header-rows: 1
   :widths: 25 75

   * - Target
     - What it does
   * - ``install``
     - Create the virtual environment from ``uv.lock`` with all groups.
   * - ``install-test``
     - Install the package and what the tests need only.
   * - ``install-latest``
     - Install what the tests need in its newest versions, ignoring
       ``uv.lock``.
   * - ``lint``
     - Check style and formatting with ``ruff``.
   * - ``format``
     - Format the code and apply the safe lint fixes.
   * - ``typecheck``
     - Check the types with ``mypy`` in strict mode and with ``pyright``.
       :doc:`type-ignores` lists every exception with its reason.
   * - ``test``
     - Run the tests with ``pytest``.
   * - ``test-all``
     - Run the tests on every supported Python version, each in its own
       environment. One failing version does not stop the others.
   * - ``coverage``
     - Run the tests with a coverage report.
   * - ``check``
     - ``lint``, ``typecheck``, ``test`` and ``docs``: run it before you
       open a pull request.
   * - ``docs``
     - Build the HTML documentation into ``docs/_build/html``. Warnings are
       errors.
   * - ``docs-live``
     - Serve the documentation and rebuild it when a file changes.
   * - ``docs-clean``
     - Remove the built documentation.
   * - ``version``
     - Show the version derived from the git tags.
   * - ``build``
     - Build the source distribution and the wheel into ``dist``.
   * - ``check-release``
     - Check that the files in ``dist`` have the version of a tag:
       ``make check-release TAG=v3.5.6``.
   * - ``check-contents``
     - Check that the files in ``dist`` hold the package and nothing else;
       the source distribution also holds the tests.
   * - ``publish``
     - Upload ``dist`` to PyPI. The release workflow runs it; you do not.
   * - ``clean``
     - Remove build, test and cache artifacts.

Layout
------

.. code-block:: text

   src/readline.py          the top-level module, which exports Readline's methods
   src/pyreadline3/
       rlmain.py            the Readline class and the settings file
       console/             the Windows console, through ctypes
       modes/               the editing modes: emacs, notemacs, vi
       lineeditor/          the line buffer and the history
       keysyms/             key names and key presses
       clipboard/           the Windows clipboard
       logger/              the debug log
   tests/                   the tests, in directories like those of
                            src/pyreadline3: tests/modes/ and so on
   tests/terminal/          tests in a real pseudo console
   docs/                    this documentation

Rules for the code
------------------

* No file has more than 300 lines, and a module defines at most one class,
  enums and exceptions included. ``tests/test_repository_rules.py`` checks
  both; older files which break the rules are listed in that test, and the
  list only shrinks.
* Text files have Windows line endings, CRLF, on every machine: git stores
  them with LF and ``.gitattributes`` checks them out with CRLF; only the
  ``Makefile`` keeps LF, for GNU make on Linux. ``tests/test_line_endings.py``
  checks the checkout, and ``make check-line-endings`` the built
  distributions.
* Every file sorts its imports as ruff does: no file is exempt from the
  rule ``I001``. ``tests/test_repository_rules.py`` checks it.
* Inside the package, a module imports the package relatively, its own
  modules and the other subpackages alike: ``from .ansi_state import
  AnsiState``, ``from ..logger import log``; never ``pyreadline3.x``.
  ``tests/test_relative_imports.py`` checks it.
* Code outside a subpackage, such as ``pyreadline3.console``, imports what
  the subpackage exports from the subpackage itself, not from the module
  inside it. ``tests/test_package_imports.py`` checks it.
* A module of the package which defines one class is named after it, in
  snake case: ``AnsiState`` lives in ``ansi_state.py``.
* Functions of ``readline`` behave as in CPython. Names of the internal
  modules are used by other projects, so a moved name stays importable from
  where it was.
* Use American English in code, comments and documentation.
* Every checkout step of the workflows has its own ``timeout-minutes``, so
  that a checkout which stalls on a runner fails in minutes, not at the
  time limit of its job. ``tests/test_workflows.py`` checks it.

Tests
-----

``make test`` runs ``pytest``. The tests are of two kinds:

* ``tests/``: unit tests, in the same directories as the code which they test:
  ``tests/lineeditor`` tests ``src/pyreadline3/lineeditor``, and
  ``tests/rlmain`` tests ``rlmain.py``. Each editing mode has a directory of
  its own in ``tests/modes``, next to the helpers which they share.
  The tests of the small top-level modules, of ``import readline`` and of the
  rules of the repository are in ``tests/`` itself.
* ``tests/terminal``: tests which start Python in a real Windows pseudo
  console, press keys and read the screen, with the ``pyte`` terminal
  emulator. Console behavior is tested this way, because a stand-in for the
  console proves nothing about the console.

A test never reads or writes the history, the settings or the clipboard of the
user who runs it: the terminal tests give each program a temporary folder as
its home.

A fix comes with a test which fails without it. The coverage requirement
only goes up.

Other projects import from the submodules. ``tests/public_names.json``
records every public name of every module and where it is defined, and
``tests/test_public_names.py`` checks that it still holds. A refactoring may
only add to the file, or mark a name as deprecated;
``uv run python -m tests.test_public_names`` writes it again. A class moved to
a module of its own sets ``__module__`` to its old module, so that its
``repr()``, tracebacks and pickles stay the same.

Every exception class of the package has a module of its own in the
``pyreadline3.errors`` package, which imports them all and lists them in
its ``__all__``; code imports them from ``pyreadline3.errors``.

A moved name stays importable from its old place, with a
``DeprecationWarning``, until 4.0. The old module lists it in ``_MOVED``,
which ``pyreadline3._moved`` turns into a module ``__getattr__``; the package
itself imports every name from its new place, so that ``import readline``
does not warn. A module which copies the names of an old module with
``from ... import *`` needs a ``_MOVED`` of its own, as the star import does
not copy the names which ``__getattr__`` serves.

Every module lists its interface in ``__all__``: what the other modules of
the package import from it, what the documentation describes and what other
projects are known to import. A new public name goes into ``__all__``, and a
deprecated one never does. The other names which a star import of the module
gave before it had ``__all__`` are added to it below, as a literal list, which
type checkers can read, until 4.0; ``tests/test_module_all.py`` checks both. A shim, an old module whose
whole content moved, is the exception: its ``__all__`` lists the moved names
which its star import gave before, so that the star import still gives them,
each with its ``DeprecationWarning``.

Documentation
-------------

The documentation is built with Sphinx and the Furo theme. ``make docs``
builds it and fails on any warning, including a broken cross-reference.

The logo
--------

``docs/_static/logo.svg`` is written by hand: two prompts, the line before and
the current one, which form a 3, and the cursor. The other files are
renderings of it, to make again when it changes: ``logo.png`` for the README;
``avatar.png``, without rounded corners, for the organization on GitHub; and
``social-preview.png`` for links to the repository. The last two are uploaded
by hand in the settings of the organization and of the repository.

Releases
--------

The version is not written in any file. It is derived from the git tag: the
tag ``v3.5.6`` gives the version ``3.5.6``.

A version is ``MAJOR.MINOR.PATCH``, as in `Semantic Versioning
<https://semver.org/>`_. Pick the part to raise from the largest change
since the last release:

* **Major**, such as 4.0.0: a name or a behavior goes away or changes in a
  way which breaks code that uses it, such as the removal of the old places
  of moved names.
* **Minor**, such as 3.7.0: something new for users, a deprecation, a name
  which moves with a ``DeprecationWarning``, or a new supported Python
  version. Code which works with the last release keeps working.
* **Patch**, such as 3.6.1: a fix of a bug, or a change of the packaging,
  the workflows or the docs, which leaves the behavior and the names alone.

When a release is asked for, read "Unreleased" in the changelog: a section
"Removed", or a change which breaks code, makes it major; a section "Added"
or "Deprecated" makes it minor; anything else makes it a patch. Only the
maintainer drops a Python version, and only in a minor or major release. To
release:

1. In a pull request, move the text under "Unreleased" in
   ``docs/project/changelog.rst`` to the page of its minor version,
   ``docs/project/changelog/3.5.rst`` for 3.5.x, under a heading with the
   version and the date, such as ``3.5.7 (2026-06-01)``. Use the section names
   "Added", "Changed", "Fixed" and "Documentation". Start a new page for a
   new minor version and list it in ``changelog.rst``. Run ``make check``,
   and merge the pull request.
2. After the merge, create a GitHub release on ``master``. Its tag and its
   title are ``vX.Y.Z``, for example ``v3.5.7``; a release candidate is
   ``v3.6.0rc1``, without a hyphen. A commit can have one tag only. The notes are an optional
   sentence which summarizes the release, then the sections ``## Added``,
   ``## Changed``, ``## Fixed`` and ``## Documentation`` with bullets
   written for users, not a list of pull requests, and end with a line of
   this form:

   .. code-block:: text

      Full changelog: https://pyreadline3.readthedocs.io/en/latest/project/changelog/X.Y.html

3. Publishing the release runs the ``Publish`` workflow. It builds the
   distributions, checks that their version equals the tag (``make
   check-release``), and uploads them to PyPI through Trusted Publishing.
   There is no token to manage; PyPI trusts the workflow of this repository
   in its ``pypi`` environment.

Then check that the new version is on PyPI and that ``pip install
pyreadline3==X.Y.Z`` works on Windows.
