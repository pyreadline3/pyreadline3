"""Tests of Test_copy."""

import unittest

from pyreadline3.lineeditor import lineobj


class Test_copy(unittest.TestCase):
    def test_copy1(self):
        t_line = lineobj.ReadLineTextBuffer("first second")
        q = t_line.copy()
        self.assertEqual(q.get_line_text(), t_line.get_line_text())
        self.assertEqual(q.point, t_line.point)
        self.assertEqual(q.mark, t_line.mark)

    def test_copy2(self):
        t_line = lineobj.ReadLineTextBuffer("first second", point=5)
        q = t_line.copy()
        self.assertEqual(q.get_line_text(), t_line.get_line_text())
        self.assertEqual(q.point, t_line.point)
        self.assertEqual(q.mark, t_line.mark)
