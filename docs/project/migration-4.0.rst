Moving to 4.0
=============

Code which uses only ``import readline`` needs no change: every name of
``readline`` is as in 3.x. This page is for code which imports from inside
``pyreadline3``.

Version 4.0 removes the old places of the names which moved in 3.x. The last
3.x release still serves them, and says where to import each from. To find
them in your code before you update, turn the warnings into errors::

    python -W error::DeprecationWarning your_program.py

Every new import below works in the last 3.x release too, so code can change
first and update later. The two classes with a new name are the exception:
``ViList`` and ``ConsoleEvent`` exist only since 4.0. ``pyreadline3.errors``
exists since 3.6.0.

Version 4.0 needs Python 3.11 or newer. On an older Python, ``pip`` installs
3.8.1.

IronPython
----------

Version 4.0 does not run on IronPython, whose newest release runs the language
of Python 3.4, and its modules ``ironpython_console``,
``ironpython_clipboard``, ``ironpython_constants`` and ``ironpython_keysyms``
are gone. ``pyreadline3.py3k_compat.is_ironpython`` stays and is ``False``.

The notemacs mode
-----------------

The editing mode ``notemacs`` is gone, without a replacement: the modules
``pyreadline3.modes.notemacs`` and ``pyreadline3.modes.not_emacs_mode``, and
the class ``NotEmacsMode``. It failed at the first key. Remove
``set_mode("notemacs")`` from your settings file; until then you get the
``emacs`` mode and a message.

Code which nothing used
-----------------------

These are gone without a replacement, as nothing in the package used them:

* the modules ``pyreadline3.clipboard.obsolete``, ``pyreadline3.get_doc`` and
  ``pyreadline3.console.console_attributes``
* the base class ``baseconsole``, with its modules
  ``pyreadline3.console.baseconsole`` and ``pyreadline3.console.consolebase``
* ``write_color_old`` of ``pyreadline3.console.ansi_writer`` and
  ``pyreadline3.console.ansi``; ``write_color`` is still there
* ``show_pos``, ``test_positioner`` and the sample ``q`` of
  ``pyreadline3.lineeditor.lineobj``

Names of other libraries
------------------------

``pyreadline3`` no longer gives ``os``, ``re``, ``sys``, ``time``, ``typing``
and ``glob``, and ``pyreadline3.console`` no longer gives the names of
``ctypes`` and ``ctypes.wintypes``, such as ``byref`` and ``DWORD``. Import
them from the standard library. The names of ``pyreadline3`` itself, such as
``pyreadline3.console.getconsole`` and ``pyreadline3.console.VK_SHIFT``, are
still there. Only ``readline_hook`` and ``readline_ref``, which were always
``None`` in ``pyreadline3.console``, and ``func``, a left-over of a loop, are
gone from it.

Names which move in 4.0
-----------------------

These still work from their old place, with a ``DeprecationWarning`` which
names the new one. Version 5.0 removes the old places.

* ``Readline`` and ``BaseReadline`` of ``pyreadline3.rlmain`` are in
  ``pyreadline3``. The names which ``rlmain`` only imported, such as
  ``ReadlineError`` and ``log``, are there too.
* ``TextLine``, ``ReadLineTextBuffer``, ``NextWord`` and ``PrevWord`` of
  ``pyreadline3.lineeditor.lineobj`` are in ``pyreadline3.lineeditor``.
* ``NextWordLineSlice``, ``PrevWordLineSlice`` and ``quote_char`` of
  ``pyreadline3.lineeditor.lineobj`` are in the modules
  ``next_word_line_slice``, ``prev_word_line_slice`` and ``text_line`` of
  ``pyreadline3.lineeditor``.
* ``biter`` and ``ensure_unicode`` of ``pyreadline3.lineeditor.lineobj`` are
  in ``pyreadline3.unicode_helper``, where they always were.
* ``ViMode`` of ``pyreadline3.modes.vi`` is in ``pyreadline3.modes``.
* ``ViCommand`` of ``pyreadline3.modes.vi`` is in
  ``pyreadline3.modes.vi_command``.

The setting ``pyreadline3.lineeditor.lineobj.kill_ring_to_clipboard`` stays.

Classes which have a new name
-----------------------------

* ``vi_list`` of ``pyreadline3.modes.vi_list`` is ``ViList``.
* ``event`` of ``pyreadline3.console.console`` is ``ConsoleEvent`` of
  ``pyreadline3.console.console_event``. ``pyreadline3.console`` gives it
  under the new name too. There, ``pyreadline3.console.event`` is now
  the module with the base class ``Event``, no longer the class.

Modules which have a new name
-----------------------------

.. list-table::
   :header-rows: 1
   :widths: 50 50

   * - Old module
     - New module
   * - ``pyreadline3.console.ansi``
     - ``pyreadline3.console.ansi_writer``
   * - ``pyreadline3.error``
     - ``pyreadline3.errors``
   * - ``pyreadline3.lineeditor.history``
     - ``pyreadline3.lineeditor.line_history``
   * - ``pyreadline3.modes.basemode``
     - ``pyreadline3.modes.base_mode``
   * - ``pyreadline3.modes.emacs``
     - ``pyreadline3.modes.emacs_mode``

Names which moved
-----------------

The modules ``history`` and ``basemode`` have a new name, ``line_history``
and ``base_mode``. The warnings of 3.x name the module which holds the old
one, which is gone too: follow this table.

.. list-table::
   :header-rows: 1
   :widths: 50 50

   * - Old import
     - New import
   * - ``from pyreadline3 import MockConsole``
     - ``from pyreadline3.console import MockConsole``
   * - ``from pyreadline3 import MockConsoleError``
     - ``from pyreadline3.errors import MockConsoleError``
   * - ``from pyreadline3.console.ansi import AnsiState``
     - ``from pyreadline3.console import AnsiState``
   * - ``from pyreadline3.console.ansi import AnsiWriter``
     - ``from pyreadline3.console import AnsiWriter``
   * - ``from pyreadline3.console.ansi import defaultstate``
     - ``from pyreadline3.console.ansi_writer import defaultstate``
   * - ``from pyreadline3.console.ansi import escape_parts``
     - ``from pyreadline3.console.ansi_writer import escape_parts``
   * - ``from pyreadline3.console.ansi import terminal_escape``
     - ``from pyreadline3.console.ansi_writer import terminal_escape``
   * - ``from pyreadline3.console.ansi import trtable``
     - ``from pyreadline3.console.ansi_writer import trtable``
   * - ``from pyreadline3.console.ansi import write_color``
     - ``from pyreadline3.console.ansi_writer import write_color``
   * - ``from pyreadline3.console.console import COORD``
     - ``from pyreadline3.console import COORD``
   * - ``from pyreadline3.console.console import SMALL_RECT``
     - ``from pyreadline3.console import SMALL_RECT``
   * - ``from pyreadline3.console.console import CONSOLE_SCREEN_BUFFER_INFO``
     - ``from pyreadline3.console import CONSOLE_SCREEN_BUFFER_INFO``
   * - ``from pyreadline3.console.console import CHAR_UNION``
     - ``from pyreadline3.console import CHAR_UNION``
   * - ``from pyreadline3.console.console import CHAR_INFO``
     - ``from pyreadline3.console import CHAR_INFO``
   * - ``from pyreadline3.console.console import KEY_EVENT_RECORD``
     - ``from pyreadline3.console import KEY_EVENT_RECORD``
   * - ``from pyreadline3.console.console import MOUSE_EVENT_RECORD``
     - ``from pyreadline3.console import MOUSE_EVENT_RECORD``
   * - ``from pyreadline3.console.console import WINDOW_BUFFER_SIZE_RECORD``
     - ``from pyreadline3.console import WINDOW_BUFFER_SIZE_RECORD``
   * - ``from pyreadline3.console.console import MENU_EVENT_RECORD``
     - ``from pyreadline3.console import MENU_EVENT_RECORD``
   * - ``from pyreadline3.console.console import FOCUS_EVENT_RECORD``
     - ``from pyreadline3.console import FOCUS_EVENT_RECORD``
   * - ``from pyreadline3.console.console import INPUT_UNION``
     - ``from pyreadline3.console import INPUT_UNION``
   * - ``from pyreadline3.console.console import INPUT_RECORD``
     - ``from pyreadline3.console import INPUT_RECORD``
   * - ``from pyreadline3.console.console import CONSOLE_CURSOR_INFO``
     - ``from pyreadline3.console import CONSOLE_CURSOR_INFO``
   * - ``from pyreadline3.error import GetSetError``
     - ``from pyreadline3.errors import GetSetError``
   * - ``from pyreadline3.error import ReadlineError``
     - ``from pyreadline3.errors import ReadlineError``
   * - ``from pyreadline3.lineeditor.history import EscapeHistory``
     - ``from pyreadline3.errors import EscapeHistory``
   * - ``from pyreadline3.lineeditor.history import LineHistory``
     - ``from pyreadline3.lineeditor.line_history import LineHistory``
   * - ``from pyreadline3.lineeditor.history import ensure_str``
     - ``from pyreadline3.unicode_helper import ensure_str``
   * - ``from pyreadline3.lineeditor.history import ensure_unicode``
     - ``from pyreadline3.unicode_helper import ensure_unicode``
   * - ``from pyreadline3.lineeditor.history import lineobj``
     - ``from pyreadline3.lineeditor import lineobj``
   * - ``from pyreadline3.lineeditor.history import log``
     - ``from pyreadline3.logger import log``
   * - ``from pyreadline3.lineeditor.lineobj import CurrentWord``
     - ``from pyreadline3.lineeditor import CurrentWord``
   * - ``from pyreadline3.lineeditor.lineobj import EndOfLine``
     - ``from pyreadline3.lineeditor import EndOfLine``
   * - ``from pyreadline3.lineeditor.lineobj import LinePositioner``
     - ``from pyreadline3.lineeditor import LinePositioner``
   * - ``from pyreadline3.lineeditor.lineobj import LineSlice``
     - ``from pyreadline3.lineeditor import LineSlice``
   * - ``from pyreadline3.lineeditor.lineobj import Mark``
     - ``from pyreadline3.lineeditor import Mark``
   * - ``from pyreadline3.lineeditor.lineobj import NextChar``
     - ``from pyreadline3.lineeditor import NextChar``
   * - ``from pyreadline3.lineeditor.lineobj import NextWordEnd``
     - ``from pyreadline3.lineeditor import NextWordEnd``
   * - ``from pyreadline3.lineeditor.lineobj import NextWordStart``
     - ``from pyreadline3.lineeditor import NextWordStart``
   * - ``from pyreadline3.lineeditor.lineobj import NotAWordError``
     - ``from pyreadline3.errors import NotAWordError``
   * - ``from pyreadline3.lineeditor.lineobj import Point``
     - ``from pyreadline3.lineeditor import Point``
   * - ``from pyreadline3.lineeditor.lineobj import PointSlice``
     - ``from pyreadline3.lineeditor import PointSlice``
   * - ``from pyreadline3.lineeditor.lineobj import PrevChar``
     - ``from pyreadline3.lineeditor import PrevChar``
   * - ``from pyreadline3.lineeditor.lineobj import PrevSpace``
     - ``from pyreadline3.lineeditor import PrevSpace``
   * - ``from pyreadline3.lineeditor.lineobj import PrevWordEnd``
     - ``from pyreadline3.lineeditor import PrevWordEnd``
   * - ``from pyreadline3.lineeditor.lineobj import PrevWordStart``
     - ``from pyreadline3.lineeditor import PrevWordStart``
   * - ``from pyreadline3.lineeditor.lineobj import StartOfLine``
     - ``from pyreadline3.lineeditor import StartOfLine``
   * - ``from pyreadline3.lineeditor.lineobj import WordEnd``
     - ``from pyreadline3.lineeditor import WordEnd``
   * - ``from pyreadline3.lineeditor.lineobj import WordStart``
     - ``from pyreadline3.lineeditor import WordStart``
   * - ``from pyreadline3.modes.basemode import BaseMode``
     - ``from pyreadline3.modes.base_mode import BaseMode``
   * - ``from pyreadline3.modes.basemode import ReadlineError``
     - ``from pyreadline3.errors import ReadlineError``
   * - ``from pyreadline3.modes.basemode import clipboard``
     - ``from pyreadline3 import clipboard``
   * - ``from pyreadline3.modes.basemode import commonprefix``
     - ``from pyreadline3.modes.base_mode import commonprefix``
   * - ``from pyreadline3.modes.basemode import ensure_str``
     - ``from pyreadline3.unicode_helper import ensure_str``
   * - ``from pyreadline3.modes.basemode import ensure_unicode``
     - ``from pyreadline3.unicode_helper import ensure_unicode``
   * - ``from pyreadline3.modes.basemode import history``
     - ``from pyreadline3.lineeditor import line_history``
   * - ``from pyreadline3.modes.basemode import is_callable``
     - ``from pyreadline3.py3k_compat import is_callable``
   * - ``from pyreadline3.modes.basemode import is_ironpython``
     - ``from pyreadline3.py3k_compat import is_ironpython``
   * - ``from pyreadline3.modes.basemode import lineobj``
     - ``from pyreadline3.lineeditor import lineobj``
   * - ``from pyreadline3.modes.basemode import log``
     - ``from pyreadline3.logger import log``
   * - ``from pyreadline3.modes.basemode import make_key_press_from_key_description``
     - ``from pyreadline3.keysyms import make_key_press_from_key_description``
   * - ``from pyreadline3.modes.emacs import DigitArgumentMode``
     - ``from pyreadline3.modes.digit_argument_mode import DigitArgumentMode``
   * - ``from pyreadline3.modes.emacs import EmacsMode``
     - ``from pyreadline3.modes.emacs_mode import EmacsMode``
   * - ``from pyreadline3.modes.emacs import IncrementalSearchPromptMode``
     - ``from pyreadline3.modes.incremental_search_prompt_mode import IncrementalSearchPromptMode``
   * - ``from pyreadline3.modes.emacs import LeaveModeTryNext``
     - ``from pyreadline3.errors import LeaveModeTryNext``
   * - ``from pyreadline3.modes.emacs import Point``
     - ``from pyreadline3.lineeditor import Point``
   * - ``from pyreadline3.modes.emacs import SearchPromptMode``
     - ``from pyreadline3.modes.search_prompt_mode import SearchPromptMode``
   * - ``from pyreadline3.modes.emacs import basemode``
     - ``from pyreadline3.modes import base_mode``
   * - ``from pyreadline3.modes.emacs import commonprefix``
     - ``from pyreadline3.modes.emacs_mode import commonprefix``
   * - ``from pyreadline3.modes.emacs import lineobj``
     - ``from pyreadline3.lineeditor import lineobj``
   * - ``from pyreadline3.modes.emacs import log``
     - ``from pyreadline3.logger import log``
   * - ``from pyreadline3.modes.vi import ViEvent``
     - ``from pyreadline3.modes.vi_event import ViEvent``
   * - ``from pyreadline3.modes.vi import ViExternalEditor``
     - ``from pyreadline3.modes.vi_external_editor import ViExternalEditor``
   * - ``from pyreadline3.modes.vi import vi_list``
     - ``from pyreadline3.modes.vi_list import ViList``
   * - ``from pyreadline3.rlmain import MockConsole``
     - ``from pyreadline3.console import MockConsole``
   * - ``from pyreadline3.rlmain import MockConsoleError``
     - ``from pyreadline3.errors import MockConsoleError``

Star imports
------------

``from module import *`` gives only the interface of a module, its
``__all__``. Every other name is still there, but you import it by its name:
instead of ``from pyreadline3.rlmain import *`` for ``BaseReadline``, write
``from pyreadline3 import BaseReadline``. This makes no difference for
``from readline import *``.

Pickles and names of classes
----------------------------

The classes which moved name their new module in ``__module__``, and so in
``repr()`` and in tracebacks. A pickle of such a class which 3.x wrote names
the old module, so 4.0 cannot read it: read it with 3.x and save the data in
another form first. Code which compares the text of ``repr()`` or
``__module__`` needs the new name, such as
``pyreadline3.errors.readline_error``.
