Ignored findings
================

The package passes a strict ``mypy``, with the exceptions on this page: every
``# type: ignore`` in the code, with its reason. New code should not need one.
``tests/test_type_ignores.py`` fails when an ignore is missing here, or when
one listed here is gone, so whoever adds an ignore writes down why, and whoever
removes one removes its entry.

An entry names the file, the function or class, or ``-`` for the level of the
module, and the error which is ignored. The number says how many there are,
when there are several.

Known bugs, with a fix ready
----------------------------

``mypy`` is right: the line fails or does nothing when it runs. The pull
request which fixes it removes the ignore, and its entry here.

* ``src/pyreadline3/console/ansi_writer.py``, ``AnsiWriter.__init__``, ``assignment``: checks the type of the global default, not of the argument (:pr:`111`)
* ``src/pyreadline3/console/ansi_writer.py``, ``AnsiWriter.__init__``, ``unreachable``: so the branch for a number never runs (:pr:`111`)
* ``src/pyreadline3/console/console.py``, ``Console.write_plain``, ``name-defined``: ``chunk`` does not exist there (:pr:`110`)
* ``src/pyreadline3/console/console.py``, ``Console.getchar``, ``name-defined``: ``keysym`` is named ``make_key_symbol`` now (:pr:`110`)
* ``src/pyreadline3/console/console.py``, ``Console.peek``, ``comparison-overlap``: compares the ``DWORD`` object with 1, not its value (:pr:`108`)
* ``src/pyreadline3/console/console.py``, ``Console.peek``, ``unreachable``: so it never returns an event (:pr:`108`)
* ``src/pyreadline3/lineeditor/line_positioner.py``, ``LinePositioner.__call__``, ``return``: creates ``NotImplementedError`` without raising it (:pr:`113`)
* ``src/pyreadline3/lineeditor/line_slice.py``, ``LineSlice.__call__``, ``return``: creates ``NotImplementedError`` without raising it (:pr:`113`)
* ``src/pyreadline3/lineeditor/lineobj.py``, ``quote_char``, ``return``: gives ``None`` for a NUL character (:pr:`112`)
* ``src/pyreadline3/lineeditor/lineobj.py``, ``TextLine.quoted_text``, ``arg-type``: ``quote_char`` can give ``None`` (:pr:`112`)
* ``src/pyreadline3/lineeditor/lineobj.py``, ``ReadLineTextBuffer.paste_from_kill_ring``, ``arg-type``: inserts a ``TextLine`` where text is expected (:pr:`71`)
* ``src/pyreadline3/modes/base_mode.py``, ``BaseMode.readline_setup``, ``name-defined``, 2 times: ``traceback`` is not imported (:pr:`66`)
* ``src/pyreadline3/modes/emacs_mode.py``, ``EmacsMode._process_keyevent``, ``misc``: sets ``KeyPress.meta``, which is read-only (:pr:`106`)
* ``src/pyreadline3/modes/emacs_mode.py``, ``EmacsMode._process_keyevent``, ``arg-type``: inserts the ``KeyPress``, not its character (:pr:`105`)
* ``src/pyreadline3/modes/incremental_search_prompt_mode.py``, ``IncrementalSearchPromptMode._init_incremental_search``, ``comparison-overlap``: compares the search of the history with the command (:pr:`74`)
* ``src/pyreadline3/modes/incremental_search_prompt_mode.py``, ``IncrementalSearchPromptMode._init_incremental_search``, ``unreachable``: so the prompt of the reverse search is never shown (:pr:`74`)
* ``src/pyreadline3/modes/search_prompt_mode.py``, ``SearchPromptMode._process_non_incremental_search_keyevent``, ``operator``: adds text to a prompt which can be ``bytes`` (:pr:`76`)
* ``src/pyreadline3/modes/search_prompt_mode.py``, ``SearchPromptMode._init_non_i_search``, ``operator``: adds text to a prompt which can be ``bytes`` (:pr:`76`)
* ``src/pyreadline3/rlmain.py``, ``BaseReadline.keyboard_poll``, ``attr-defined, no-any-return``: no editing mode has this method (:pr:`107`)
* ``src/pyreadline3/rlmain.py``, ``BaseReadline.read_inputrc.set_prompt_color``, ``attr-defined``: the table of the colors is a local name (:pr:`64`)
* ``src/pyreadline3/rlmain.py``, ``BaseReadline.read_inputrc.set_input_color``, ``attr-defined``: the table of the colors is a local name (:pr:`64`)
* ``src/pyreadline3/rlmain.py``, ``BaseReadline.read_inputrc``, ``unreachable``: ``raise`` stands before the report of the error (:pr:`65`)
* ``src/pyreadline3/rlmain.py``, ``Readline.event_available``, ``attr-defined``: the editing mode has this attribute, not ``Readline`` (:pr:`109`)

Known bugs, without a fix
-------------------------

``mypy`` is right here too. The ``notemacs`` mode uses modules which it does
not import and methods which do not exist, so most of its commands fail. It is
to be repaired or deprecated; the ignores go with it.

* ``src/pyreadline3/modes/not_emacs_mode.py``, ``NotEmacsMode.readline``, ``name-defined``, 2 times: uses a name which is not imported or does not exist
* ``src/pyreadline3/modes/not_emacs_mode.py``, ``NotEmacsMode.readline``, ``attr-defined``: uses an attribute or a method which does not exist
* ``src/pyreadline3/modes/not_emacs_mode.py``, ``NotEmacsMode._i_search``, ``attr-defined``: uses an attribute or a method which does not exist
* ``src/pyreadline3/modes/not_emacs_mode.py``, ``NotEmacsMode._i_search``, ``name-defined``: uses a name which is not imported or does not exist
* ``src/pyreadline3/modes/not_emacs_mode.py``, ``NotEmacsMode.non_incremental_reverse_search_history``, ``attr-defined``: uses an attribute or a method which does not exist
* ``src/pyreadline3/modes/not_emacs_mode.py``, ``NotEmacsMode.non_incremental_forward_search_history``, ``attr-defined``: uses an attribute or a method which does not exist
* ``src/pyreadline3/modes/not_emacs_mode.py``, ``NotEmacsMode.copy_region_to_clipboard``, ``name-defined``: uses a name which is not imported or does not exist
* ``src/pyreadline3/modes/not_emacs_mode.py``, ``NotEmacsMode.paste``, ``name-defined``: uses a name which is not imported or does not exist
* ``src/pyreadline3/modes/not_emacs_mode.py``, ``NotEmacsMode.paste_mulitline_code``, ``name-defined``, 2 times: uses a name which is not imported or does not exist
* ``src/pyreadline3/modes/not_emacs_mode.py``, ``NotEmacsMode.ipython_paste``, ``name-defined``: uses a name which is not imported or does not exist

IronPython only
---------------

These lines run on IronPython, whose modules and values ``mypy`` does not know,
checking CPython as it does. They go when the code for IronPython goes.

* ``src/pyreadline3/console/ironpython_console.py``, ``Console.size``, ``unreachable``: the same condition is tested twice, so the second ``else`` never runs
* ``src/pyreadline3/modes/base_mode.py``, ``BaseMode._display_completions``, ``assignment``: ``sys.ps1`` can be any object
* ``src/pyreadline3/rlmain.py``, ``-``, ``import-not-found``: ``System`` is the .NET library

A function which ends without a value
-------------------------------------

The function gives ``None`` by reaching its end. Its hint says so (``| None``),
but strict ``mypy`` asks for an explicit ``return None``. The ignore stands
because the type hints change no code; adding the ``return None`` removes it.

* ``src/pyreadline3/console/console.py``, ``Console.peek``, ``return``: no event is waiting
* ``src/pyreadline3/console/console.py``, ``Console.title``, ``return``: the title was set, or could not be read
* ``src/pyreadline3/modes/base_mode.py``, ``BaseMode.paste_mulitline_code``, ``return``: the clipboard is switched off
* ``src/pyreadline3/modes/digit_argument_mode.py``, ``DigitArgumentMode._process_digit_argument_keyevent``, ``return``: the mode waits for another key
* ``src/pyreadline3/modes/incremental_search_prompt_mode.py``, ``IncrementalSearchPromptMode._process_incremental_search_keyevent``, ``return``: the mode waits for another key
* ``src/pyreadline3/modes/not_emacs_mode.py``, ``NotEmacsMode.paste_mulitline_code``, ``return``: the clipboard is switched off
* ``src/pyreadline3/modes/search_prompt_mode.py``, ``SearchPromptMode._process_non_incremental_search_keyevent``, ``return``: the mode waits for another key

Windows functions through ``ctypes``
------------------------------------

``ctypes`` creates these types and functions at run time, and what they return
has the type ``Any``.

* ``src/pyreadline3/console/console.py``, ``-``, ``assignment``: ``ctypes.wintypes`` has a ``SMALL_RECT`` of its own; this one is ours
* ``src/pyreadline3/console/console.py``, ``Console.scroll``, ``no-any-return``: a Windows function returns ``Any``
* ``src/pyreadline3/console/console.py``, ``Console.get``, ``arg-type``: the address is an ``int`` once the console is set up; its type allows ``None``
* ``src/pyreadline3/console/console.py``, ``-``, ``misc``, 2 times: a name for a ``ctypes`` type, which ``ctypes.wintypes`` defines as well
* ``src/pyreadline3/console/console.py``, ``-``, ``assignment, misc``: a name for a ``ctypes`` type, which ``ctypes.wintypes`` defines as well

``None`` until it is set
------------------------

The attribute or the argument is ``None`` at first, and has its value when this
line runs.

* ``src/pyreadline3/console/console.py``, ``Console.pos``, ``arg-type``: the callers which give ``x`` give ``y`` too
* ``src/pyreadline3/console/console.py``, ``event.__init__``, ``assignment``: set right after, for the events which have a key
* ``src/pyreadline3/console/console.py``, ``hook_wrapper_23``, ``misc``: Python calls it only after the hook is installed
* ``src/pyreadline3/console/event.py``, ``Event.__repr__``, ``str-format``: an event of this type always has a size
* ``src/pyreadline3/modes/vi.py``, ``ViCommand.__init__``, ``assignment``: every command which reads it moves first
* ``src/pyreadline3/modes/vi.py``, ``ViCommand.motion_find_char_forward``, ``arg-type``: the character to find is always given; only the signature allows ``None``
* ``src/pyreadline3/modes/vi.py``, ``ViCommand.motion_find_char_backward``, ``arg-type``: the character to find is always given; only the signature allows ``None``
* ``src/pyreadline3/modes/vi.py``, ``ViCommand.motion_to_char_forward``, ``arg-type``: the character to find is always given; only the signature allows ``None``
* ``src/pyreadline3/modes/vi.py``, ``ViCommand.motion_to_char_backward``, ``arg-type``: the character to find is always given; only the signature allows ``None``
* ``src/pyreadline3/rlmain.py``, ``BaseReadline.callback_read_char``, ``misc``: the callback is set by ``callback_handler_install``
* ``src/pyreadline3/rlmain.py``, ``Readline.callback_read_char``, ``misc``: the callback is set by ``callback_handler_install``

Values which are wider than the hint
------------------------------------

The code accepts more at run time than the called function says, or tests the
type in a way which ``mypy`` does not follow.

* ``src/pyreadline3/keysyms/key_press.py``, ``KeyPress.__repr__``, ``arg-type``: ``ensure_unicode`` gets the ``bool`` values of the key too, and returns them as they are
* ``src/pyreadline3/lineeditor/line_history.py``, ``LineHistory.add_history``, ``arg-type``, 2 times: tells a line from a text with ``hasattr``
* ``src/pyreadline3/modes/vi_external_editor.py``, ``ViExternalEditor.__init__``, ``arg-type``: tests for a list with ``type([])``
* ``src/pyreadline3/py3k_compat.py``, ``is_callable``, ``arg-type``: ``isinstance(x, Callable)`` works; ``callable(x)`` would need no ignore
* ``src/pyreadline3/rlmain.py``, ``BaseReadline.read_history_file``, ``arg-type``: the name of the file can be a path object, which goes to the log only
* ``src/pyreadline3/rlmain.py``, ``BaseReadline.read_inputrc.bind_key``, ``arg-type``, 3 times: tells a function from a name with ``is_callable``
* ``src/pyreadline3/rlmain.py``, ``BaseReadline.read_inputrc``, ``arg-type``: the path can be ``bytes``, which ``open`` accepts
* ``src/pyreadline3/rlmain.py``, ``Readline.handle_ctrl_c``, ``arg-type``: ``KeyPress`` accepts ``None`` as the name of a key without one

Ways to write Python which ``mypy`` does not follow
---------------------------------------------------

The code is correct.

* ``src/pyreadline3/configuration/startup.py``, ``-``, ``attr-defined``: replaces a private method of ``rlcompleter``, so that Tab adds no parenthesis
* ``src/pyreadline3/console/console.py``, ``-``, ``assignment``: replaces the imported ``log`` by a function which does nothing
* ``src/pyreadline3/lineeditor/lineobj.py``, ``TextLine.visible_line_width``, ``no-any-return``: an index of a line gives another type for each kind of index, so its result is ``Any``
* ``src/pyreadline3/modes/base_mode.py``, ``BaseMode._gs``, ``misc``: a helper which runs while the class is created, not a method
* ``src/pyreadline3/modes/base_mode.py``, ``BaseMode._g``, ``misc``: a helper which runs while the class is created, not a method
* ``src/pyreadline3/modes/vi_list.py``, ``vi_list``, ``type-arg``: ``list[...]`` as a base class failed on Python 3.8; it can come with the newer syntax
* ``src/pyreadline3/rlmain.py``, ``BaseReadline.read_inputrc.setbellstyle``, ``no-redef``: the function is defined twice, with the same body; one can go
* ``src/readline.py``, ``GetOutputFile``, ``no-any-return``: ``rl.console`` has the type ``Any``, since there are several consoles

Tests
-----

The tests give the code stand-ins, or wrong values on purpose.

* ``tests/lineeditor/test_lineobj_positioners.py``, ``test_line_slice_selects_word``, ``index``: a slice is a function to ``mypy`` in the list of the cases
* ``tests/modes/basemode/test_basemode_commands.py``, ``test_self_insert_inserts_the_character``, ``arg-type``: a stand-in, or a wrong value on purpose
* ``tests/modes/basemode/test_basemode_commands.py``, ``test_self_insert_ignores_null_and_empty_characters``, ``arg-type``: a stand-in, or a wrong value on purpose
* ``tests/modes/basemode/test_basemode_commands.py``, ``test_bind_key_rejects_something_that_is_not_callable``, ``arg-type``: a stand-in, or a wrong value on purpose
* ``tests/modes/basemode/test_basemode_commands.py``, ``test_dump_functions_prints_the_settings_and_the_prompt``, ``attr-defined``: the attribute is a mock, which has the ``assert_called`` methods
* ``tests/modes/basemode/test_basemode_completion.py``, ``test_complete_with_several_matches_inserts_common_prefix_and_lists``, ``attr-defined``: the attribute is a mock, which has the ``assert_called`` methods
* ``tests/modes/basemode/test_basemode_completion.py``, ``test_complete_rings_bell_when_listing_is_off``, ``attr-defined``: the attribute is a mock, which has the ``assert_called`` methods
* ``tests/modes/basemode/test_basemode_completion.py``, ``test_complete_rings_bell_without_matches``, ``attr-defined``: the attribute is a mock, which has the ``assert_called`` methods
* ``tests/modes/emacs/common_emacs_mode.py``, ``EmacsModeTest.__init__``, ``arg-type``: a stand-in, or a wrong value on purpose
* ``tests/modes/emacs/test_emacs_keys.py``, ``test_abort_rings_the_bell``, ``attr-defined``: the attribute is a mock, which has the ``assert_called`` methods
* ``tests/modes/emacs/test_emacs_search.py``, ``test_incremental_search_escape_restores_the_original_line``, ``attr-defined``: the attribute is a mock, which has the ``assert_called`` methods
* ``tests/modes/emacs/test_emacs_search_keys.py``, ``test_incremental_search_backspace_to_an_empty_query_clears_the_line``, ``attr-defined``: the attribute is a mock, which has the ``assert_called`` methods
* ``tests/modes/notemacs/test_notemacs.py``, ``test_self_insert_inserts_a_character``, ``arg-type``: a stand-in, or a wrong value on purpose
* ``tests/modes/vi/common_vi_mode.py``, ``ViModeTest.__init__``, ``arg-type``: a stand-in, or a wrong value on purpose
* ``tests/modes/vi/test_vi_keys.py``, ``test_escape_in_command_mode_rings_the_bell``, ``attr-defined``: the attribute is a mock, which has the ``assert_called`` methods
* ``tests/modes/vi/test_vi_keys.py``, ``test_unknown_command_key_rings_the_bell``, ``attr-defined``: the attribute is a mock, which has the ``assert_called`` methods
* ``tests/rlmain/test_rlmain_mock_console.py``, ``test_the_mock_console_cursor_does_nothing``, ``func-returns-value``, 2 times: checks that the function returns ``None``

Exemptions of whole modules
---------------------------

``pyproject.toml`` switches errors off for whole modules, between ``BEGIN
LEGACY MYPY`` and ``END LEGACY MYPY``. That list only shrinks.

* ``pyreadline3.clipboard.ironpython_clipboard``, ``pyreadline3.console.ironpython_console``, ``pyreadline3.keysyms.ironpython_constants``, ``pyreadline3.keysyms.ironpython_keysyms``: use the .NET library, which only IronPython has
* ``pyreadline3.console``: gives the console of the running Python, one of several classes, the same name
* ``pyreadline3.console.console``: sets the Windows functions as attributes of ``Console`` in a loop, so ``mypy`` does not see them
* ``tests.*``: the oldest tests and their helpers have no type hints yet

Exemptions from the lint rules
------------------------------

The rules ``PGH``, ``PLE``, ``PLW`` and ``RUF100`` of ``ruff`` came later than
the code. These files break one, and are exempted in ``pyproject.toml`` or, for
a known bug, with a ``noqa`` in the line. An entry names the rule and the file.

* ``PLE0605``, ``src/pyreadline3/keysyms/win32_constants.py``: adds a computed list to ``__all__``, which ``ruff`` cannot read
* ``PLW0120``, ``src/pyreadline3/lineeditor/line_history.py``: an ``else`` of a loop without a ``break``, which always runs; it can lose its ``else``
* ``PLW0133``, ``src/pyreadline3/lineeditor/line_positioner.py``: a known bug, creates ``NotImplementedError`` without raising it (:pr:`113`)
* ``PLW0133``, ``src/pyreadline3/lineeditor/line_slice.py``: a known bug, creates ``NotImplementedError`` without raising it (:pr:`113`)
* ``PLW0603``, ``src/pyreadline3/clipboard/no_clipboard.py``: keeps the text of the clipboard in a global, since there is no other clipboard
* ``PLW0603``, ``src/pyreadline3/console/console.py``: keeps the hook of Python in a global, so that it stays alive as long as Python calls it
* ``PLW0603``, ``src/pyreadline3/logger/control.py``: keeps the handlers of the log in globals, to remove them when the log stops
* ``PLW0603``, ``scripts/**``: an example, kept short with globals
* ``PLW1641``, ``src/pyreadline3/keysyms/key_press.py``: defines ``__eq__`` without ``__hash__``, so a key cannot be in a ``set``; nothing puts it there
* ``PLW2901``, ``src/pyreadline3/console/ansi_writer.py``: gives the variable of a loop a new value on purpose

Findings of ``pyright``
-----------------------

``pyright`` checks the package besides ``mypy``. It has these findings, by rule
and file. ``make typecheck`` fails when there is one more or one less, see
``.github/scripts/check_pyright.py``.

* ``reportArgumentType``, ``src/pyreadline3/lineeditor/line_history.py``, 3 times: the cursor of the history is a ``property()``, whose type ``pyright`` does not know to be ``int``
* ``reportAttributeAccessIssue``, ``src/pyreadline3/clipboard/obsolete.py``: tests with ``hasattr`` for the ``tolist`` of a ``numpy`` array
* ``reportAttributeAccessIssue``, ``src/pyreadline3/configuration/startup.py``, 4 times: takes ``readline`` for the module of Unix, which Windows lacks; it is ours
* ``reportAttributeAccessIssue``, ``src/pyreadline3/console/console.py``, 92 times: the Windows functions become attributes of ``Console`` in a loop
* ``reportAttributeAccessIssue``, ``src/pyreadline3/console/ironpython_console.py``, 6 times: runs on IronPython only
* ``reportAttributeAccessIssue``, ``src/pyreadline3/lineeditor/line_history.py``, 2 times: tells a line from a text with ``hasattr``
* ``reportCallIssue``, ``src/pyreadline3/lineeditor/line_history.py``, 2 times: the cursor of the history is a ``property()``, whose type ``pyright`` does not know to be ``int``
* ``reportFunctionMemberAccess``, ``src/pyreadline3/console/ironpython_console.py``, 5 times: runs on IronPython only
* ``reportIncompatibleVariableOverride``, ``src/pyreadline3/modes/emacs_mode.py``: the prompt is ``bytes`` in some of its base classes and text in others
* ``reportMissingImports``, ``src/pyreadline3/clipboard/ironpython_clipboard.py``, 2 times: runs on IronPython only
* ``reportMissingImports``, ``src/pyreadline3/console/ironpython_console.py``, 3 times: runs on IronPython only
* ``reportMissingImports``, ``src/pyreadline3/keysyms/ironpython_constants.py``: runs on IronPython only
* ``reportMissingImports``, ``src/pyreadline3/keysyms/ironpython_keysyms.py``: runs on IronPython only
* ``reportOperatorIssue``, ``src/pyreadline3/lineeditor/line_history.py``, 4 times: the cursor of the history is a ``property()``, whose type ``pyright`` does not know to be ``int``
* ``reportOperatorIssue``, ``src/pyreadline3/modes/not_emacs_mode.py``: the cursor of the history is a ``property()``, whose type ``pyright`` does not know to be ``int``
* ``reportOptionalOperand``, ``src/pyreadline3/lineeditor/line_history.py``, 4 times: the cursor of the history is a ``property()``, whose type ``pyright`` does not know to be ``int``
* ``reportOptionalOperand``, ``src/pyreadline3/modes/vi.py``, 2 times: the cursor of the history is a ``property()``, whose type ``pyright`` does not know to be ``int``
* ``reportPossiblyUnboundVariable``, ``src/pyreadline3/modes/search_prompt_mode.py``: a known bug, :kbd:`Alt+P` and :kbd:`Enter` without a text fails (:pr:`77`)
* ``reportRedeclaration``, ``src/pyreadline3/rlmain.py``: ``setbellstyle`` is defined twice, with the same body; one can go
* ``reportReturnType``, ``src/pyreadline3/lineeditor/line_history.py``, 2 times: tells a line from a text with ``hasattr``
* ``reportUndefinedVariable``, ``src/pyreadline3/console/ironpython_console.py``, 4 times: runs on IronPython only
* ``reportUnsupportedDunderAll``, ``src/pyreadline3/__init__.py``, 2 times: names submodules, which exist once they are imported
* ``reportUnsupportedDunderAll``, ``src/pyreadline3/keysyms/win32_constants.py``: adds a computed list to ``__all__``
* ``reportUnsupportedDunderAll``, ``src/pyreadline3/lineeditor/__init__.py``, 4 times: names submodules, which exist once they are imported
* ``reportWildcardImportFromLibrary``, ``src/pyreadline3/console/console.py``, 2 times: imports everything from ``ctypes``, which other projects import from here
