"""Tests of Test_linepos."""

import unittest

from pyreadline3.lineeditor import lineobj


class Test_linepos(unittest.TestCase):
    t = "test text"

    def test_NextChar(self):
        t = self.t
        t_line = lineobj.ReadLineTextBuffer(t)
        for i in range(len(t)):
            self.assertEqual(i, t_line.point)
            t_line.point = lineobj.NextChar
        # advance past end of buffer
        t_line.point = lineobj.NextChar
        self.assertEqual(len(t), t_line.point)

    def test_PrevChar(self):
        t = self.t
        t_line = lineobj.ReadLineTextBuffer(t, point=len(t))
        for i in range(len(t)):
            self.assertEqual(len(t) - i, t_line.point)
            t_line.point = lineobj.PrevChar
        # advance past beginning of buffer
        t_line.point = lineobj.PrevChar
        self.assertEqual(0, t_line.point)

    def test_EndOfLine(self):
        t = self.t
        t_line = lineobj.ReadLineTextBuffer(t, point=len(t))
        for i in range(len(t)):
            t_line.point = i
            t_line.point = lineobj.EndOfLine
            self.assertEqual(len(t), t_line.point)

    def test_StartOfLine(self):
        t = self.t
        t_line = lineobj.ReadLineTextBuffer(t, point=len(t))
        for i in range(len(t)):
            t_line.point = i
            t_line.point = lineobj.StartOfLine
            self.assertEqual(0, t_line.point)
