"""Tests of TestsHistory."""

import unittest

import pyreadline3.logger as logger
from pyreadline3.logger import log

from .common_emacs_mode import EmacsModeTest


class TestsHistory(unittest.TestCase):
    def test_history_1(self):
        r = EmacsModeTest()
        r.add_history("aa")
        r.add_history("bbb")
        self.assertEqual(r.line, "")
        r.input("Up")
        self.assertEqual(r.line, "bbb")
        self.assertEqual(r.line_cursor, 3)
        r.input("Up")
        self.assertEqual(r.line, "aa")
        self.assertEqual(r.line_cursor, 2)
        r.input("Up")
        self.assertEqual(r.line, "aa")
        self.assertEqual(r.line_cursor, 2)
        r.input("Down")
        self.assertEqual(r.line, "bbb")
        self.assertEqual(r.line_cursor, 3)
        r.input("Down")
        self.assertEqual(r.line, "")
        self.assertEqual(r.line_cursor, 0)

    def test_history_2(self):
        r = EmacsModeTest()
        r.add_history("aaaa")
        r.add_history("aaba")
        r.add_history("aaca")
        r.add_history("akca")
        r.add_history("bbb")
        r.add_history("ako")
        self.assert_line(r, "", 0)
        r.input('"a"')
        r.input("Up")
        self.assert_line(r, "ako", 1)
        r.input("Up")
        self.assert_line(r, "akca", 1)
        r.input("Up")
        self.assert_line(r, "aaca", 1)
        r.input("Up")
        self.assert_line(r, "aaba", 1)
        r.input("Up")
        self.assert_line(r, "aaaa", 1)
        r.input("Right")
        self.assert_line(r, "aaaa", 2)
        r.input("Down")
        self.assert_line(r, "aaba", 2)
        r.input("Down")
        self.assert_line(r, "aaca", 2)
        r.input("Down")
        self.assert_line(r, "aaca", 2)
        r.input("Left")
        r.input("Left")
        r.input("Down")
        r.input("Down")
        self.assert_line(r, "bbb", 3)
        r.input("Left")
        self.assert_line(r, "bbb", 2)
        r.input("Down")
        self.assert_line(r, "bbb", 2)
        r.input("Up")
        self.assert_line(r, "bbb", 2)

    def test_history_3(self):
        r = EmacsModeTest()
        r.add_history("aaaa")
        r.add_history("aaba")
        r.add_history("aaca")
        r.add_history("akca")
        r.add_history("bbb")
        r.add_history("ako")
        self.assert_line(r, "", 0)
        r.input("")
        r.input("Up")
        self.assert_line(r, "ako", 3)
        r.input("Down")
        self.assert_line(r, "", 0)
        r.input("Up")
        self.assert_line(r, "ako", 3)

    def test_history_4(self):
        r = EmacsModeTest()
        r.add_history("aaaa")
        r.add_history("aaba")
        r.add_history("aaca")
        r.add_history("akca")
        r.add_history("bbb")
        r.add_history("ako")
        self.assert_line(r, "", 0)
        r.input("k")
        r.input("Up")
        self.assert_line(r, "k", 1)

    def test_complete(self):
        import rlcompleter

        logger.sock_silent = False

        log("-" * 50)
        r = EmacsModeTest()
        completerobj = rlcompleter.Completer()

        def _nop(_, word):
            return word

        completerobj._callable_postfix = _nop
        r.completer = completerobj.complete
        r._bind_key("tab", r.complete)
        r.input('"exi(ksdjksjd)"')
        r.input("Control-a")
        r.input("Right")
        r.input("Right")
        r.input("Right")
        r.input("Tab")
        self.assert_line(r, "exit(ksdjksjd)", 4)

        r.input("Escape")
        r.input('"exi"')
        r.input("Control-a")
        r.input("Right")
        r.input("Right")
        r.input("Right")
        r.input("Tab")
        self.assert_line(r, "exit", 4)

    def assert_line(self, r, line, cursor):
        self.assertEqual(r.line, line)
        self.assertEqual(r.line_cursor, cursor)
