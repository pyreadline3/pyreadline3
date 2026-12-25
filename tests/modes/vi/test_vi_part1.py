"""Tests of the vi mode, part 1."""

import unittest

from pyreadline3.modes.vi import (
    vi_is_word,
    vi_pos_back_long,
    vi_pos_back_short,
    vi_pos_end_long,
    vi_pos_end_short,
    vi_pos_find_char_backward,
    vi_pos_find_char_forward,
    vi_pos_to_char_backward,
    vi_pos_to_char_forward,
    vi_pos_word_long,
    vi_pos_word_short,
)

from ..common_event import keytext_to_keyinfo_and_event
from .common_vi_mode import ViModeTest


class Tests(unittest.TestCase):
    def test_keyinfo(self):
        keyinfo, event = keytext_to_keyinfo_and_event('"d"')
        self.assertEqual("d", event.char)
        keyinfo, event = keytext_to_keyinfo_and_event('"D"')
        self.assertEqual("D", event.char)
        keyinfo, event = keytext_to_keyinfo_and_event('"$"')
        self.assertEqual("$", event.char)
        keyinfo, event = keytext_to_keyinfo_and_event("Escape")
        self.assertEqual("\x1b", event.char)

    def test_simple(self):
        r = ViModeTest()
        r._set_line("abc")
        self.assertTrue(r.vi_is_insert_mode)
        r.input('"d"')
        self.assertTrue(r.vi_is_insert_mode)
        self.assertEqual("abcd", r.line)
        r.input("Escape")
        self.assertTrue(not r.vi_is_insert_mode)
        self.assertEqual("abcd", r.line)
        r.input('"i"')
        self.assertTrue(r.vi_is_insert_mode)
        self.assertEqual("abcd", r.line)
        r.input('"x"')
        self.assertEqual("abcxd", r.line)
        r.input('"y"')
        self.assertEqual("abcxyd", r.line)

    def test_begin_and_end(self):
        r = ViModeTest()
        r._set_line("abc")
        self.assertEqual(3, r.line_cursor)
        r.input("Escape")
        self.assertEqual(2, r.line_cursor)
        r.input('"0"')
        self.assertEqual(0, r.line_cursor)
        r.input('"$"')
        self.assertEqual(2, r.line_cursor)
        r.input('"^"')
        self.assertEqual(0, r.line_cursor)

    def test_history_add(self):
        r = ViModeTest()
        r.input('"abc"')
        r.input("Return")
        r.input('"def"')
        r.input("Return")
        r.input("Escape")
        r.input('"k"')
        self.assertEqual("def", r.line)
        r.input('"k"')
        self.assertEqual("abc", r.line)

    def test_history_alpha(self):
        r = ViModeTest()
        r.add_history("abc")
        r.add_history("def")
        r._set_line("ghi")
        r.input("Escape")
        r.input('"k"')
        self.assertEqual(0, r.line_cursor)
        self.assertEqual("def", r.line)
        r.input('"k"')
        self.assertEqual("abc", r.line)
        self.assertEqual(0, r.console.bell_count)
        r.input('"k"')
        self.assertEqual("abc", r.line)
        # TODO up history with no more -> error ?
        # self.assertEqual (1, r.console.bell_count)
        r.input('"j"')
        self.assertEqual("def", r.line)
        self.assertEqual(0, r.line_cursor)
        r.input('"j"')
        self.assertEqual("ghi", r.line)
        # TODO returning to original line loses cursor pos?
        # self.assertEqual (2, r.line_cursor)
        r.input('"j"')
        self.assertEqual("ghi", r.line)
        self.assertEqual(2, r.line_cursor)

    def test_history_arrow(self):
        r = ViModeTest()
        r.add_history("abc")
        r.add_history("def")
        r.input('"ghi"')
        self.assertEqual(3, r.line_cursor)
        r.input("Up")
        self.assertEqual(3, r.line_cursor)
        self.assertEqual("def", r.line)
        r.input("Up")
        self.assertEqual(3, r.line_cursor)
        self.assertEqual("abc", r.line)
        self.assertEqual(0, r.console.bell_count)
        r.input("Up")
        self.assertEqual("abc", r.line)
        # TODO up history with no more -> error ?
        # self.assertEqual (1, r.console.bell_count)
        r.input("Down")
        self.assertEqual("def", r.line)
        self.assertEqual(3, r.line_cursor)
        r.input("Down")
        self.assertEqual("ghi", r.line)
        self.assertEqual(3, r.line_cursor)
        r.input("Down")
        self.assertEqual("ghi", r.line)
        self.assertEqual(3, r.line_cursor)

    def test_history_arrow_after_undo(self):
        r = ViModeTest()
        r.input('"aaa"')
        r.input("Return")
        r.input('"bbb ccc"')
        r.input("Escape")
        r.input('"F D"')
        self.assertEqual(r.line, "bbb")
        r.input('"u"')
        self.assertEqual(r.line, "bbb ccc")
        r.input("Return")
        self.assertEqual(r.console.bell_count, 0)
        r.input('"ddd"')
        r.input("Down")
        self.assertEqual(r.line, "ddd")

        # TODO down history with no more -> error ?
        # self.assertEqual (r.console.bell_count, 1)

    def test_vi_is_word(self):
        self.assertTrue(vi_is_word("a"))
        self.assertTrue(not vi_is_word(" u"))

    def test_pos_word_short(self):
        self.assertEqual(0, vi_pos_word_short(""))
        self.assertEqual(4, vi_pos_word_short("abc def u"))
        self.assertEqual(4, vi_pos_word_short("abc def u", 2))
        self.assertEqual(4, vi_pos_word_short("abc def u", 3))
        self.assertEqual(8, vi_pos_word_short("abc def u", 4))
        self.assertEqual(3, vi_pos_word_short("abc.def u"))
        self.assertEqual(5, vi_pos_word_short("abc..def u", 3))
        self.assertEqual(8, vi_pos_word_short("ab  cd  ef  gh", count=2))
        self.assertEqual(8, vi_pos_word_short("ab  cd  ef  gh", 1, 2))
        self.assertEqual(8, vi_pos_word_short("ab  cd  ef  gh", 3, 2))
        self.assertEqual(14, vi_pos_word_short("ab  cd  ef  gh", count=10))

    def test_pos_word_long(self):
        self.assertEqual(0, vi_pos_word_long(""))
        self.assertEqual(4, vi_pos_word_long("abc def u"))
        self.assertEqual(4, vi_pos_word_long("abc def u", 2))
        self.assertEqual(4, vi_pos_word_long("abc def u", 3))
        self.assertEqual(8, vi_pos_word_long("abc def u", 4))
        self.assertEqual(8, vi_pos_word_long("abc.def u"))
        self.assertEqual(9, vi_pos_word_long("abc..def u", 3))
        self.assertEqual(10, vi_pos_word_long("a.b  c.d  e.f  g.h", count=2))
        self.assertEqual(10, vi_pos_word_long("a.b  c.d  e.f  g.h", 2, 2))
        self.assertEqual(10, vi_pos_word_long("a.b  c.d  e.f  g.h", 4, 2))

    def test_pos_end_short(self):
        self.assertEqual(0, vi_pos_end_short(""))
        self.assertEqual(2, vi_pos_end_short("abc def u"))
        self.assertEqual(6, vi_pos_end_short("abc def u", 2))
        self.assertEqual(6, vi_pos_end_short("abc def u", 3))
        self.assertEqual(6, vi_pos_end_short("abc def u", 4))
        self.assertEqual(2, vi_pos_end_short("abc.def u"))
        self.assertEqual(7, vi_pos_end_short("abc  ...  def u", 3))
        self.assertEqual(7, vi_pos_end_short("abc  ...  def u", 5))
        self.assertEqual(12, vi_pos_end_short("abc  ...  def u", 8))
        self.assertEqual(5, vi_pos_end_short("ab  cd  ef  gh", count=2))
        self.assertEqual(9, vi_pos_end_short("ab  cd  ef  gh", 1, 2))
        self.assertEqual(9, vi_pos_end_short("ab  cd  ef  gh", 3, 2))

    def test_pos_end_long(self):
        self.assertEqual(0, vi_pos_end_long(""))
        self.assertEqual(2, vi_pos_end_long("abc def u"))
        self.assertEqual(6, vi_pos_end_long("abc def u", 2))
        self.assertEqual(6, vi_pos_end_long("abc def u", 3))
        self.assertEqual(6, vi_pos_end_long("abc def u", 4))
        self.assertEqual(6, vi_pos_end_long("abc.def u"))
        self.assertEqual(10, vi_pos_end_long("  abc...def u"))
        self.assertEqual(10, vi_pos_end_long("abc  ...def u", 5))
        self.assertEqual(7, vi_pos_end_long("a.b  c.d  e.f  g.h", count=2))
        self.assertEqual(12, vi_pos_end_long("a.b  c.d  e.f  g.h", 2, 2))
        self.assertEqual(12, vi_pos_end_long("a.b  c.d  e.f  g.h", 4, 2))

    def test_pos_back_short(self):
        self.assertEqual(0, vi_pos_back_short(""))
        self.assertEqual(4, vi_pos_back_short("abc def", 6))
        self.assertEqual(4, vi_pos_back_short("abc def", 5))
        self.assertEqual(0, vi_pos_back_short("abc def", 4))
        self.assertEqual(0, vi_pos_back_short("abc def", 3))
        self.assertEqual(8, vi_pos_back_short("abc  ...def u", 11))
        self.assertEqual(5, vi_pos_back_short("abc  ...def u", 8))
        self.assertEqual(0, vi_pos_back_short("abc  ...def u", 5))
        self.assertEqual(0, vi_pos_back_short("abc  ...def u"))
        self.assertEqual(8, vi_pos_back_short("abc  def... u", 11))
        self.assertEqual(5, vi_pos_back_short("abc  def... u", 8))
        self.assertEqual(0, vi_pos_back_short("abc  def... u", 5))
        self.assertEqual(11, vi_pos_back_short("abc def... ghi...", 16, count=2))
        self.assertEqual(0, vi_pos_back_short("abc def... ghi...", 11, count=3))

    def test_pos_back_long(self):
        self.assertEqual(0, vi_pos_back_long(""))
        self.assertEqual(4, vi_pos_back_long("abc def", 6))
        self.assertEqual(4, vi_pos_back_long("abc def", 5))
        self.assertEqual(0, vi_pos_back_long("abc def", 4))
        self.assertEqual(0, vi_pos_back_long("abc def", 3))
        self.assertEqual(5, vi_pos_back_long("abc  ...def u", 11))
        self.assertEqual(0, vi_pos_back_long("abc  ...def u", 5))
        self.assertEqual(0, vi_pos_back_long("abc  ...def u"))
        self.assertEqual(5, vi_pos_back_long("abc  def... u", 11))
        self.assertEqual(0, vi_pos_back_long("abc  def... u", 5))
        self.assertEqual(4, vi_pos_back_long("abc def... ghi...", 16, count=2))

    def test_pos_find_char_forward(self):
        self.assertEqual(-1, vi_pos_find_char_forward("", "x"))
        self.assertEqual(-1, vi_pos_find_char_forward("abc def", "x"))
        self.assertEqual(4, vi_pos_find_char_forward("abc def", "d"))
        self.assertEqual(4, vi_pos_find_char_forward("abc def", "d", 3))
        self.assertEqual(-1, vi_pos_find_char_forward("abc def", "d", 4))
        self.assertEqual(-1, vi_pos_find_char_forward("abc def", "d", count=2))
        self.assertEqual(12, vi_pos_find_char_forward("abc def abc def", "d", count=2))

    def test_pos_find_char_backward(self):
        self.assertEqual(-1, vi_pos_find_char_backward("", "x"))
        self.assertEqual(-1, vi_pos_find_char_backward("abc def", "x", 6))
        self.assertEqual(4, vi_pos_find_char_backward("abc def", "d", 6))
        self.assertEqual(4, vi_pos_find_char_backward("abc def", "d", 5))
        self.assertEqual(-1, vi_pos_find_char_backward("abc def", "d", 4))
        self.assertEqual(-1, vi_pos_find_char_backward("abc def", "d", 6, count=2))
        self.assertEqual(
            4, vi_pos_find_char_backward("abc def abc def", "d", 14, count=2)
        )

    def test_pos_to_char_forward(self):
        self.assertEqual(-1, vi_pos_to_char_forward("", "x"))
        self.assertEqual(-1, vi_pos_to_char_forward("abc def", "x"))
        self.assertEqual(3, vi_pos_to_char_forward("abc def", "d"))
        self.assertEqual(3, vi_pos_to_char_forward("abc def", "d", 2))
        self.assertEqual(-1, vi_pos_to_char_forward("abc def", "d", 4))
        self.assertEqual(-1, vi_pos_to_char_forward("abc def", "d", count=2))
        self.assertEqual(11, vi_pos_to_char_forward("abc def abc def", "d", count=2))

    def test_pos_to_char_backward(self):
        self.assertEqual(-1, vi_pos_to_char_backward("", "x"))
        self.assertEqual(-1, vi_pos_to_char_backward("abc def", "x", 6))
        self.assertEqual(5, vi_pos_to_char_backward("abc def", "d", 6))
        self.assertEqual(5, vi_pos_to_char_backward("abc def", "d", 5))
        self.assertEqual(-1, vi_pos_to_char_backward("abc def", "d", 4))
        self.assertEqual(-1, vi_pos_to_char_backward("abc def", "d", 6, count=2))
        self.assertEqual(
            5, vi_pos_to_char_backward("abc def abc def", "d", 14, count=2)
        )

    def test_motion_word(self):
        """motions: lowercase mode is alpha, digit and _, uppercase is delim by spaces
        w/W: forward short/long word"""
        r = ViModeTest()
        r._set_line("abc_123  def--456.789  x")
        r.input("Escape")
        r.input('"0"')
        r.input('"w"')
        self.assertEqual(9, r.line_cursor)
        r.input('"w"')
        self.assertEqual(12, r.line_cursor)
        r.input('"w"')
        self.assertEqual(14, r.line_cursor)
        r.input('"W"')
        self.assertEqual(23, r.line_cursor)
