"""Tests of Test_movement."""

import unittest

from pyreadline3.errors import NotAWordError
from pyreadline3.lineeditor import (
    EndOfLine,
    NextChar,
    NextWordEnd,
    NextWordStart,
    Point,
    PrevChar,
    PrevWordEnd,
    PrevWordStart,
    StartOfLine,
    WordEnd,
    WordStart,
    lineobj,
)


class Test_movement(unittest.TestCase):
    def test_NextChar(self):
        cmd = NextChar
        tests = [
            # "First"
            (cmd, "First", "#     ", " #    "),
            (cmd, "First", "    # ", "     #"),
            (cmd, "First", "     #", "     #"),
        ]
        for cmd, text, init_point, expected_point in tests:
            t_line = lineobj.ReadLineTextBuffer(text, get_point_pos(init_point))
            t_line.point = cmd
            self.assertEqual(get_point_pos(expected_point), t_line.point)

    def test_PrevChar(self):
        cmd = PrevChar
        tests = [
            # "First"
            (cmd, "First", "     #", "    # "),
            (cmd, "First", " #   ", "#    "),
            (cmd, "First", "#     ", "#     "),
        ]
        for cmd, text, init_point, expected_point in tests:
            t_line = lineobj.ReadLineTextBuffer(text, get_point_pos(init_point))
            t_line.point = cmd
            self.assertEqual(get_point_pos(expected_point), t_line.point)

    def test_PrevWordStart(self):
        cmd = PrevWordStart
        tests = [
            # "First Second Third"
            (cmd, "First Second Third", "                  #", "             #     "),
            (cmd, "First Second Third", "             #     ", "      #            "),
            (cmd, "First Second Third", "     #             ", "#                  "),
            (cmd, "First Second Third", "#                  ", "#                  "),
        ]
        for cmd, text, init_point, expected_point in tests:
            t_line = lineobj.ReadLineTextBuffer(text, get_point_pos(init_point))
            t_line.point = cmd
            self.assertEqual(get_point_pos(expected_point), t_line.point)

    def test_NextWordStart(self):
        cmd = NextWordStart
        tests = [
            # "First Second Third"
            (cmd, "First Second Third", "#                 ", "      #           "),
            (cmd, "First Second Third", "    #             ", "      #           "),
            (cmd, "First Second Third", "      #            ", "             #     "),
            (cmd, "First Second Third", "              #    ", "                  #"),
        ]
        for cmd, text, init_point, expected_point in tests:
            t_line = lineobj.ReadLineTextBuffer(text, get_point_pos(init_point))
            t_line.point = cmd
            self.assertEqual(get_point_pos(expected_point), t_line.point)

    def test_NextWordEnd(self):
        cmd = NextWordEnd
        tests = [
            # "First Second Third"
            (cmd, "First Second Third", "#                 ", "     #            "),
            (cmd, "First Second Third", "    #             ", "     #            "),
            (cmd, "First Second Third", "      #            ", "            #      "),
            (cmd, "First Second Third", "              #    ", "                  #"),
        ]
        for cmd, text, init_point, expected_point in tests:
            t_line = lineobj.ReadLineTextBuffer(text, get_point_pos(init_point))
            t_line.point = cmd
            self.assertEqual(get_point_pos(expected_point), t_line.point)

    def test_PrevWordEnd(self):
        cmd = PrevWordEnd
        tests = [
            # "First Second Third"
            (cmd, "First Second Third", "                  #", "            #      "),
            (cmd, "First Second Third", "            #      ", "     #             "),
            (cmd, "First Second Third", "     #             ", "#                  "),
            (cmd, "First Second Third", "#                  ", "#                  "),
        ]
        for cmd, text, init_point, expected_point in tests:
            t_line = lineobj.ReadLineTextBuffer(text, get_point_pos(init_point))
            t_line.point = cmd
            self.assertEqual(get_point_pos(expected_point), t_line.point)

    def test_WordEnd_1(self):
        cmd = WordEnd
        tests = [
            # "First Second Third"
            (cmd, "First Second Third", "#                  ", "     #             "),
            (cmd, "First Second Third", " #                 ", "     #             "),
            (cmd, "First Second Third", "             #     ", "                  #"),
        ]
        for cmd, text, init_point, expected_point in tests:
            t_line = lineobj.ReadLineTextBuffer(text, get_point_pos(init_point))
            t_line.point = cmd
            self.assertEqual(get_point_pos(expected_point), t_line.point)

    def test_WordEnd_2(self):
        cmd = WordEnd
        tests = [
            # "First Second Third"
            (cmd, "First Second Third", "     #             "),
            (cmd, "First Second Third", "            #      "),
            (cmd, "First Second Third", "                  #"),
        ]

        for cmd, text, init_point in tests:
            t_line = lineobj.ReadLineTextBuffer(text, get_point_pos(init_point))
            self.assertRaises(NotAWordError, cmd, t_line)

    def test_WordStart_1(self):
        cmd = WordStart
        tests = [
            # "First Second Third"
            (cmd, "First Second Third", "#                  ", "#                  "),
            (cmd, "First Second Third", " #                 ", "#                  "),
            (cmd, "First Second Third", "               #   ", "             #     "),
        ]
        for cmd, text, init_point, expected_point in tests:
            t_line = lineobj.ReadLineTextBuffer(text, get_point_pos(init_point))
            t_line.point = cmd
            self.assertEqual(get_point_pos(expected_point), t_line.point)

    def test_WordStart_2(self):
        cmd = WordStart
        tests = [
            # "First Second Third"
            (cmd, "First Second Third", "     #             "),
            (cmd, "First Second Third", "            #      "),
            (cmd, "First Second Third", "                  #"),
        ]

        for cmd, text, init_point in tests:
            t_line = lineobj.ReadLineTextBuffer(text, get_point_pos(init_point))
            self.assertRaises(NotAWordError, cmd, t_line)

    def test_StartOfLine(self):
        cmd = StartOfLine
        tests = [
            # "First Second Third"
            (cmd, "First Second Third", "#                 ", "#                 "),
            (cmd, "First Second Third", "         #         ", "#                  "),
            (cmd, "First Second Third", "                  #", "#                  "),
        ]
        for cmd, text, init_point, expected_point in tests:
            t_line = lineobj.ReadLineTextBuffer(text, get_point_pos(init_point))
            t_line.point = cmd
            self.assertEqual(get_point_pos(expected_point), t_line.point)

    def test_EndOfLine(self):
        cmd = EndOfLine
        tests = [
            # "First Second Third"
            (cmd, "First Second Third", "#                 ", "                  #"),
            (cmd, "First Second Third", "         #         ", "                  #"),
            (cmd, "First Second Third", "                  #", "                  #"),
        ]
        for cmd, text, init_point, expected_point in tests:
            t_line = lineobj.ReadLineTextBuffer(text, get_point_pos(init_point))
            t_line.point = cmd
            self.assertEqual(get_point_pos(expected_point), t_line.point)

    def test_Point(self):
        cmd = Point
        tests = [
            # "First Second Third"
            (cmd, "First Second Third", 0),
            (cmd, "First Second Third", 12),
            (cmd, "First Second Third", 18),
        ]
        for cmd, text, p in tests:
            t_line = lineobj.ReadLineTextBuffer(text, p)
            self.assertEqual(p, cmd(t_line))


def get_point_pos(pstr):
    return pstr.index("#")


def get_mark_pos(mstr):
    try:
        return mstr.index("#")
    except ValueError:
        return -1
