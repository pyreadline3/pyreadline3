"""Tests of the vi mode, part 7."""

import unittest

from .common_vi_editor import ViExternalEditorTest
from .common_vi_mode import ViModeTest


class Tests(unittest.TestCase):
    def test_history_cursor_j_and_k(self):
        r = ViModeTest()
        r.add_history("aaa")
        r.input("Escape")
        r.input('"kiz"')
        self.assertEqual(r.line, "zaaa")
        r.input("Escape")
        r.input('"j"')
        self.assertEqual(r.line, "")

    def test_history_input_j_and_k(self):
        r = ViModeTest()
        r.add_history("aaa")
        r.input("Escape")
        r.input('"kAjk"')
        self.assertEqual(r.line, "aaajk")

    def test_history_cursor_search(self):
        r = ViModeTest()
        r.add_history("aaa")
        r.input("Escape")
        r.input('"/a"')
        r.input("Return")
        self.assertEqual(r.line, "aaa")
        r.input('"iz"')
        self.assertEqual(r.line, "zaaa")
        self.assertEqual(r.console.bell_count, 0)
        r.input("Escape")
        r.input('"j"')
        self.assertEqual(r.line, "zaaa")

        # TODO check bell ringing
        # self.assertEqual (r.console.bell_count, 1)

    def test_history_undo(self):
        r = ViModeTest()
        r.add_history("aaa")
        r.input("Escape")
        r.input('"k"')
        r.input('"A b"')
        r.input("Escape")
        r.input('"A c"')
        r.input("Escape")
        self.assertEqual(r.line, "aaa b c")
        r.input('"U"')
        self.assertEqual(r.line, "aaa")

    def test_history_arrow_undo(self):
        r = ViModeTest()
        r.add_history("aaa")
        r.input("Up")
        r.input('" zz"')
        self.assertEqual(r.line, "aaa zz")
        r.input("Escape")
        r.input('"u"')
        self.assertEqual(r.line, "aaa")

    # TODO: mode support?
    #     def test_mode (self):
    #         r = ViModeTest ()
    #         self.assertEqual (r.editing_mode, Readline.mode_vi)
    #         self.assertEqual (r.mode (verbose=False), Readline.mode_vi)
    #         self.assertEqual (r.count_vi_editing_mode, 1)
    #         self.assertEqual (r.count_emacs_editing_mode, 0)
    #         r.vi ()
    #         self.assertEqual (r.editing_mode, Readline.mode_vi)
    #         self.assertEqual (r.mode (verbose=False), Readline.mode_vi)
    #         self.assertEqual (r.count_vi_editing_mode, 1)
    #         self.assertEqual (r.count_emacs_editing_mode, 0)
    #         r.emacs ()
    #         self.assertEqual (r.editing_mode, Readline.mode_emacs)
    #         self.assertEqual (r.mode (verbose=False), Readline.mode_emacs)
    #         self.assertEqual (r.count_vi_editing_mode, 1)
    #         self.assertEqual (r.count_emacs_editing_mode, 1)
    #         r.emacs ()
    #         self.assertEqual (r.editing_mode, Readline.mode_emacs)
    #         self.assertEqual (r.mode (verbose=False), Readline.mode_emacs)
    #         self.assertEqual (r.count_vi_editing_mode, 1)
    #         self.assertEqual (r.count_emacs_editing_mode, 1)
    #         r.vi ()
    #         self.assertEqual (r.editing_mode, Readline.mode_vi)
    #         self.assertEqual (r.mode (verbose=False), Readline.mode_vi)
    #         self.assertEqual (r.count_vi_editing_mode, 2)
    #         self.assertEqual (r.count_emacs_editing_mode, 1)
    #
    #     def test_switch_mode (self):
    #         r = ViModeTest ()
    #         r._set_line ('')
    #         r.input ('Escape')
    #         self.assertEqual (r.editing_mode, Readline.mode_vi)
    #         self.assertEqual (r.count_vi_editing_mode, 1)
    #         self.assertEqual (r.count_emacs_editing_mode, 0)
    #         r.input ('"abc"')
    #         r.input ('Control-e')
    #         self.assertEqual (r.editing_mode, Readline.mode_emacs)
    #         self.assertEqual (r.count_vi_editing_mode, 1)
    #         self.assertEqual (r.count_emacs_editing_mode, 1)
    #         r.input ('Meta-Control-j')
    #         self.assertEqual (r.editing_mode, Readline.mode_vi)
    #         self.assertEqual (r.count_vi_editing_mode, 2)
    #         self.assertEqual (r.count_emacs_editing_mode, 1)

    # TODO: show history support?
    #     def test_history_output (self):
    #         import StringIO
    #         sio = StringIO.StringIO ()
    #         r = ViModeTest ()
    #         r.add_history ('abc')
    #         r.add_history ('def')
    #         r.add_history ('ghi')
    #         r.show_history (sio)
    #         sio.seek (0)
    #         self.assertEqual (sio.read(), '  1 abc\n  2 def\n  3 ghi\n')

    def test_editor(self):
        vee = ViExternalEditorTest("qwerty before")
        self.assertTrue(vee.sio_write.closed)
        self.assertEqual(vee.command, "vim.exe temp.py")
        self.assertTrue(vee.sio_read.closed)
        self.assertEqual(vee.remove, "temp.py")
        self.assertEqual(vee.result, "qwerty after")

    def test_completer(self):
        r = ViModeTest()
        r.lst_completions = [
            "aab",
            "aac",
            "aad",
        ]
        r.input('"aa"')
        r.input("Tab")
        self.assertEqual(r.line, "aa")
        self.assertEqual(r.console.text, "\naab \naac \naad \n")

    def test_completer_star(self):
        r = ViModeTest()
        r.lst_completions = [
            "bbc",
            "bbd",
            "bbe",
        ]
        r.input('"aa bb"')
        r.input("Escape")
        self.assertTrue(not r.vi_is_insert_mode)
        r.input('"*"')
        self.assertEqual(r.line, "aa bbc bbd bbe ")
        self.assertEqual(r.line_cursor, 15)
        self.assertTrue(r.vi_is_insert_mode)
        self.assertEqual(r.console.text, "")
        r.input('" "')
        r.input("Escape")
        self.assertEqual(r.line, "aa bbc bbd bbe  ")
        self.assertEqual(r.line_cursor, 15)
        r.input('"."')
        self.assertEqual(r.line, "aa bbc bbd bbe bbc bbd bbe ")
        self.assertEqual(r.line_cursor, 27)

    def test_completer_beginning_of_line(self):
        r = ViModeTest()
        r.input("Tab")
        self.assertEqual(r.line, "    ")
        self.assertEqual(r.line_cursor, 4)
        r.input("Space")
        self.assertEqual(r.line, "     ")
        self.assertEqual(r.line_cursor, 5)
        r.input("Tab")
        self.assertEqual(r.line, "        ")
        self.assertEqual(r.line_cursor, 8)
        r.input("Space")
        r.input("Space")
        r.input("Space")
        self.assertEqual(r.line, "           ")
        self.assertEqual(r.line_cursor, 11)
        r.input("Tab")
        self.assertEqual(r.line, "            ")
        self.assertEqual(r.line_cursor, 12)
        r.input("Tab")
        self.assertEqual(r.line, "                ")
        self.assertEqual(r.line_cursor, 16)

    def test_replace_lower(self):
        r = ViModeTest()
        r._set_line("aaa bbb ccc")
        r.input("Escape")
        r.input('"0ry"')
        self.assertEqual(r.line, "yaa bbb ccc")
        self.assertEqual(r.line_cursor, 0)
        self.assertTrue(not r.vi_is_insert_mode)
        r.input('"i"')
        self.assertEqual(r.line, "yaa bbb ccc")
        self.assertEqual(r.line_cursor, 0)
        self.assertTrue(r.vi_is_insert_mode)
        r.input('"x"')
        self.assertEqual(r.line, "xyaa bbb ccc")
        self.assertEqual(r.line_cursor, 1)
        self.assertTrue(r.vi_is_insert_mode)
        r.input("Escape")
        self.assertEqual(r.line, "xyaa bbb ccc")
        self.assertEqual(r.line_cursor, 0)
        self.assertTrue(not r.vi_is_insert_mode)
        r.input('"ll"')
        r.input('"2rz"')
        self.assertEqual(r.line, "xyzz bbb ccc")
        self.assertEqual(r.line_cursor, 3)
        self.assertTrue(not r.vi_is_insert_mode)
        r.input('"w7."')
        self.assertEqual(r.line, "xyzz zzzzzzz")
        self.assertEqual(r.line_cursor, 11)
        self.assertTrue(not r.vi_is_insert_mode)

    def test_replace_lower_undo(self):
        r = ViModeTest()
        r._set_line("aaa")
        r.input("Escape")
        # print(
        #     'xx',
        #     sys._getframe().f_lineno,
        #     r._vi_undo_cursor,
        #     r._vi_undo_stack,
        # )
        r.input('"0rz"')
        self.assertEqual(r.line, "zaa")
        r.input('"u"')
        self.assertEqual(r.line, "aaa")
        r.input('"2."')
        self.assertEqual(r.line, "zza")
        r.input('"u"')
        self.assertEqual(r.line, "aaa")

    def test_replace_lower_escape(self):
        r = ViModeTest()
        r._set_line("aaa")
        r.input("Escape")
        r.input('"0r"')
        self.assertEqual(r.line, "aaa")
        r.input("Escape")
        self.assertEqual(r.line, "aaa")
        r.input('"r"')
        self.assertEqual(r.line, "aaa")
        r.input('"z"')
        self.assertEqual(r.line, "zaa")

    def test_replace_lower_escape_undo(self):
        r = ViModeTest()
        r._set_line("aa bb cc")
        r.input("Escape")
        r.input('"0cwdd"')
        r.input("Escape")
        self.assertEqual(r.line, "dd bb cc")
        r.input('"wr"')
        r.input("Escape")
        self.assertEqual(r.line, "dd bb cc")
        r.input('"."')
        self.assertEqual(r.line, "dd dd cc")
        r.input('"u"')
        self.assertEqual(r.line, "dd bb cc")
        r.input('"u"')
        self.assertEqual(r.line, "aa bb cc")
