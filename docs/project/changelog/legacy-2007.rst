Legacy changelog, 2007
======================

Part of the :doc:`legacy changelog <legacy>`.

2007-11-28, Jörgen Stenarson
~~~~~~~~~~~~~~~~~~~~~~~~~~~~

- Warning messages for failed calls to parse_and_bind now disabled by default
  Can be enabled by call to debug_output("on_nologfile") in pyreadlineconfig.ini

2007-11-20, Jörgen Stenarson
~~~~~~~~~~~~~~~~~~~~~~~~~~~~

- Applying patch from pan to fix flickering cursor problem when doing input
  of chinese.

2007-11-09, Jörgen Stenarson
~~~~~~~~~~~~~~~~~~~~~~~~~~~~

- make all conversion is done by ensure_unicode or ensure_str to ensure uniform
  handling of unicode issues.

2007-11-09, Jörgen Stenarson
~~~~~~~~~~~~~~~~~~~~~~~~~~~~

- More fixes to unicode handling.

2007-11-09, Jörgen Stenarson
~~~~~~~~~~~~~~~~~~~~~~~~~~~~

- Fixes to make clipboard play nice with unicode. Quick that treats the clipboard as
  being str with pyreadline_encoding data. Thus convert to unicode when pasting and
  converting to str when copying.

2007-11-09, Jörgen Stenarson
~~~~~~~~~~~~~~~~~~~~~~~~~~~~

- More fixes to ensure unicode works when completing on filepaths with non ascii symbols.
  This fix assumes sys.stdout.encoding is valid for the filesystem. A more correct fix
  must be applied to the completer code which is outside pyreadline.
  Any str characters fed into pyreadline should be converted to unicode using
  unicode_helper.ensure_unicode.
- The encoding assumed of strings is sys.stdout.encoding this can be changed by:
  e.g. pyreadline.unicode_helper.pyreadline_codepage="utf8"

2007-10-30, Jörgen Stenarson
~~~~~~~~~~~~~~~~~~~~~~~~~~~~

- Fixing console.title to work with wide characters
- Fixing wide character bug for log_sock

2007-10-30, Jörgen Stenarson
~~~~~~~~~~~~~~~~~~~~~~~~~~~~

- Add tests for history buffer. Add ignore_leading_spaces option for
  history searches for forward_search_history, and reverse_search_history.

2007-10-29, Jörgen Stenarson
~~~~~~~~~~~~~~~~~~~~~~~~~~~~

- Patch as provided by pan. Changed ensure_text to decode to
  consoles codepage instead of utf8, to ensure proper printing
  of tab completion of files/directories with non ascii characters

2007-07-19, Jörgen Stenarson
~~~~~~~~~~~~~~~~~~~~~~~~~~~~

- Fix bug that made copying fail in some cases
- Fix bug in parse_and_bind, reported by Michael Graz.
- Change version string to 1.5.svn

2007-05-29, Jörgen Stenarson
~~~~~~~~~~~~~~~~~~~~~~~~~~~~

- Increasing version number to 1.4.4
- Fixing typo in changelog

2007-05-29, Jörgen Stenarson
~~~~~~~~~~~~~~~~~~~~~~~~~~~~

- Fixing bug in copy_selection_to_clipboard. Didn't work
  when selection started at beginning of line

2007-05-24, Jörgen Stenarson
~~~~~~~~~~~~~~~~~~~~~~~~~~~~

- Additions to manual

2007-05-14, Jörgen Stenarson
~~~~~~~~~~~~~~~~~~~~~~~~~~~~

- Fixing pageup pagedown scrolling of window
- Begining work on killring. ctrl-k ctrl-y will not use clipboard anymore

2007-05-14, Jörgen Stenarson
~~~~~~~~~~~~~~~~~~~~~~~~~~~~

- pre_inputhook and startup_hook were not functioning properly.

2007-05-09, Jörgen Stenarson
~~~~~~~~~~~~~~~~~~~~~~~~~~~~

- Fix ticket #153, python2.3 installation problem
- Updates to documentation

2007-04-20, Jörgen Stenarson
~~~~~~~~~~~~~~~~~~~~~~~~~~~~

- Change in how Ironpython proagates keyboardinterrupts in console. Still
  some issues to resolve to get same traceback as for plain ironpython when
  pressing ctrl-c.

2007-04-18, Jörgen Stenarson
~~~~~~~~~~~~~~~~~~~~~~~~~~~~

- Removing some test methods that should not have been comitted at rev 2246

2007-04-17, Jörgen Stenarson
~~~~~~~~~~~~~~~~~~~~~~~~~~~~

- When allowing to bind ctrl-c we now issue a KeyBoardInterrupt if
  control-c is pressed twice within ctrl_c_tap_time_interval which
  is defaulted to 0.3 s and can be set from the configfile.

2007-04-16, Jörgen Stenarson
~~~~~~~~~~~~~~~~~~~~~~~~~~~~

- doctest imports pdb which imports readline, this means readline
  can be imported when a dummy object has replaced stdout. The dummy
  might miss the encoding property. We now assume stdout.encoding=="ascii"
  in this case.

2007-04-14, Jörgen Stenarson
~~~~~~~~~~~~~~~~~~~~~~~~~~~~

- Changing binding for control-delete to forward_delete_word, adding tests to verify binding

2007-04-11

- In revisions 2237-2239
- Fix to setup.py for new package structure
- add clear_history all the way to top_level. Patch provided by Aldarion

2007-03-15, Jörgen Stenarson
~~~~~~~~~~~~~~~~~~~~~~~~~~~~

- Fix buggy get_begidx, get_endidx
- Fix to ensure unicode strings can print something using the write_x methods on Console.

2007-03-06, Jörgen Stenarson
~~~~~~~~~~~~~~~~~~~~~~~~~~~~

- Changed tests for ironpython
- Added possibility to bind ctrl-c to a function
- Refactor clipboard handling
- Restructured example config file
