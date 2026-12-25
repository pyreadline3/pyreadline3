"""Tests of TestsSelectionMovement."""

import unittest

from .common_emacs_mode import EmacsModeTest


class TestsSelectionMovement(unittest.TestCase):
    def test_cursor(self):
        r = EmacsModeTest()
        self.assertEqual(r.line, "")
        r.input('"First Second Third"')
        self.assertEqual(r.line, "First Second Third")
        self.assertEqual(r.line_cursor, 18)
        self.assertEqual(r.l_buffer.selection_mark, -1)
        r.input("Home")
        r.input("Shift-Right")
        self.assertEqual(r.line, "First Second Third")
        self.assertEqual(r.line_cursor, 1)
        self.assertEqual(r.l_buffer.selection_mark, 0)
        r.input("Shift-Control-Right")
        self.assertEqual(r.line, "First Second Third")
        self.assertEqual(r.line_cursor, 5)
        self.assertEqual(r.l_buffer.selection_mark, 0)
        r.input('"a"')
        self.assertEqual(r.line, "a Second Third")
        self.assertEqual(r.line_cursor, 1)
        self.assertEqual(r.l_buffer.selection_mark, -1)
        r.input("Shift-End")
        self.assertEqual(r.line, "a Second Third")
        self.assertEqual(r.line_cursor, 14)
        self.assertEqual(r.l_buffer.selection_mark, 1)
        r.input("Delete")
        self.assertEqual(r.line, "a")
        self.assertEqual(r.line_cursor, 1)
        self.assertEqual(r.l_buffer.selection_mark, -1)
