"""Tests of Test_empty_history_search_incr_fwd_backwd."""

import sys
import unittest

import pyreadline3.logger
from pyreadline3.lineeditor import lineobj
from pyreadline3.lineeditor.line_history import LineHistory

sys.path.append("../..")

pyreadline3.logger.sock_silent = False


RL = lineobj.ReadLineTextBuffer


class Test_empty_history_search_incr_fwd_backwd(unittest.TestCase):
    def setUp(self):
        self.q = LineHistory()

    def test_backward_1(self):
        q = self.q
        self.assertEqual(q.reverse_search_history("b"), "")

    def test_forward_1(self):
        q = self.q
        self.assertEqual(q.forward_search_history("a"), "")
