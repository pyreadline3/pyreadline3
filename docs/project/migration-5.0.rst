Moving to 5.0
=============

Code which uses only ``import readline`` needs no change: every name of
``readline`` is as in 4.0. This page is for code which imports from inside
``pyreadline3``.

Version 5.0 removes the old places of the names which moved in 4.0. Version
4.0 still serves them, with a ``DeprecationWarning``. Every new import below
works in 4.0 too, so code can change first and update later. To find the old
ones in your code, run it on 4.0 and turn the warnings into errors::

    python -W error::DeprecationWarning your_program.py

If you come from 3.x, read :doc:`migration-4.0` first.

.. list-table::
   :header-rows: 1
   :widths: 50 50

   * - Old import
     - New import
   * - ``from pyreadline3.lineeditor.lineobj import NextWord``
     - ``from pyreadline3.lineeditor import NextWord``
   * - ``from pyreadline3.lineeditor.lineobj import NextWordLineSlice``
     - ``from pyreadline3.lineeditor.next_word_line_slice import NextWordLineSlice``
   * - ``from pyreadline3.lineeditor.lineobj import PrevWord``
     - ``from pyreadline3.lineeditor import PrevWord``
   * - ``from pyreadline3.lineeditor.lineobj import PrevWordLineSlice``
     - ``from pyreadline3.lineeditor.prev_word_line_slice import PrevWordLineSlice``
   * - ``from pyreadline3.lineeditor.lineobj import ReadLineTextBuffer``
     - ``from pyreadline3.lineeditor import ReadLineTextBuffer``
   * - ``from pyreadline3.lineeditor.lineobj import TextLine``
     - ``from pyreadline3.lineeditor import TextLine``
   * - ``from pyreadline3.lineeditor.lineobj import biter``
     - ``from pyreadline3.unicode_helper import biter``
   * - ``from pyreadline3.lineeditor.lineobj import ensure_unicode``
     - ``from pyreadline3.unicode_helper import ensure_unicode``
   * - ``from pyreadline3.lineeditor.lineobj import quote_char``
     - ``from pyreadline3.lineeditor.text_line import quote_char``
   * - ``from pyreadline3.modes.vi import ViCommand``
     - ``from pyreadline3.modes.vi_command import ViCommand``
   * - ``from pyreadline3.modes.vi import ViMode``
     - ``from pyreadline3.modes import ViMode``
   * - ``from pyreadline3.rlmain import BaseReadline``
     - ``from pyreadline3 import BaseReadline``
   * - ``from pyreadline3.rlmain import GetSetError``
     - ``from pyreadline3.errors import GetSetError``
   * - ``from pyreadline3.rlmain import Readline``
     - ``from pyreadline3 import Readline``
   * - ``from pyreadline3.rlmain import ReadlineError``
     - ``from pyreadline3.errors import ReadlineError``
   * - ``from pyreadline3.rlmain import ensure_str``
     - ``from pyreadline3.unicode_helper import ensure_str``
   * - ``from pyreadline3.rlmain import ensure_unicode``
     - ``from pyreadline3.unicode_helper import ensure_unicode``
   * - ``from pyreadline3.rlmain import execfile``
     - ``from pyreadline3.py3k_compat import execfile``
   * - ``from pyreadline3.rlmain import is_callable``
     - ``from pyreadline3.py3k_compat import is_callable``
   * - ``from pyreadline3.rlmain import log``
     - ``from pyreadline3.logger import log``
   * - ``from pyreadline3.rlmain import make_key_press_from_key_description``
     - ``from pyreadline3.keysyms import make_key_press_from_key_description``

The modules themselves stay. ``import pyreadline3.rlmain`` works, so a startup
file with this line needs no change, and so does the setting
``pyreadline3.lineeditor.lineobj.kill_ring_to_clipboard``.
