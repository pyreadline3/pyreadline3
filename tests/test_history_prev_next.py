"""Tests of Test_prev_next_history."""

import sys
import unittest

import pyreadline3.logger
from pyreadline3.lineeditor import lineobj
from pyreadline3.lineeditor.line_history import LineHistory

sys.path.append("../..")

pyreadline3.logger.sock_silent = False


RL = lineobj.ReadLineTextBuffer


class Test_prev_next_history(unittest.TestCase):
    t = "test text"

    def setUp(self):
        self.q = q = LineHistory()
        for x in ["aaaa", "aaba", "aaca", "akca", "bbb", "ako"]:
            q.add_history(RL(x))

    def test_previous_history(self):
        hist = self.q
        assert hist.history_cursor == 6
        t_line = RL("")
        hist.previous_history(t_line)
        assert t_line.get_line_text() == "ako"
        hist.previous_history(t_line)
        assert t_line.get_line_text() == "bbb"
        hist.previous_history(t_line)
        assert t_line.get_line_text() == "akca"
        hist.previous_history(t_line)
        assert t_line.get_line_text() == "aaca"
        hist.previous_history(t_line)
        assert t_line.get_line_text() == "aaba"
        hist.previous_history(t_line)
        assert t_line.get_line_text() == "aaaa"
        hist.previous_history(t_line)
        assert t_line.get_line_text() == "aaaa"

    def test_next_history(self):
        hist = self.q
        hist.beginning_of_history()
        assert hist.history_cursor == 0
        t_line = RL("")
        hist.next_history(t_line)
        assert t_line.get_line_text() == "aaba"
        hist.next_history(t_line)
        assert t_line.get_line_text() == "aaca"
        hist.next_history(t_line)
        assert t_line.get_line_text() == "akca"
        hist.next_history(t_line)
        assert t_line.get_line_text() == "bbb"
        hist.next_history(t_line)
        assert t_line.get_line_text() == "ako"
        hist.next_history(t_line)
        assert t_line.get_line_text() == "ako"
