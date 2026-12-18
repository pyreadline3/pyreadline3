pyreadline, 2006 to 2021
========================

The old ``ChangeLog`` file of ``pyreadline``, newest first, without the
e-mail addresses.

.. toctree::
   :maxdepth: 1

   legacy-2007
   legacy-2006

Entries from 2008
-----------------

2021-01-24, Bassem Girgis
~~~~~~~~~~~~~~~~~~~~~~~~~

- Many cleanups using pull requests from https://github.com/pyreadline/pyreadline
- Drop support for python version less than 3.5

2021-01-23, Bassem Girgis
~~~~~~~~~~~~~~~~~~~~~~~~~

- Migrate to pyreadline3/pyreadline3.

2020-10-21, Bassem Girgis
~~~~~~~~~~~~~~~~~~~~~~~~~

- Fork pyreadline and update/release pyreadline3.

2011-04-10, Takayuki SHIMIZUKAWA
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

- Python3 ready.

2008-08-25, Jörgen Stenarson
~~~~~~~~~~~~~~~~~~~~~~~~~~~~

- Merging tab insert patch from Vivian De Smedt. Removed comments
  with vds initials.

2008-02-21, Jörgen Stenarson
~~~~~~~~~~~~~~~~~~~~~~~~~~~~

- unicodehelper functions now defaults to ascii if supplied pyreadline_encoding is not a valid encoding. This is a brute force solution to ticket #228 it fixes immediate symptom but may not be the correct solution to the underlying problem.

2008-01-07, Jörgen Stenarson
~~~~~~~~~~~~~~~~~~~~~~~~~~~~

- Reintroduced code to make pyreadline work with emacs. Not tested.
  Requested by Frank Wang.

2008-01-04, Jörgen Stenarson
~~~~~~~~~~~~~~~~~~~~~~~~~~~~

- Chunking calls to WriteConsoleW to ensure not exceeding 64k limit
