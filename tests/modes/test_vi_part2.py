"""Tests of the vi mode, part 2."""

import unittest

from .common_vi_mode import ViModeTest


class Tests(unittest.TestCase):
    def test_motion_word_multiplier(self):
        r = ViModeTest()
        r._set_line("a b c d e f g h i j k l m n o p q r s t u v w x y z")
        r.input("Escape")
        r.input('"0"')
        r.input('"2"')
        self.assertEqual(0, r.line_cursor)
        r.input('"w"')
        self.assertEqual(4, r.line_cursor)
        r.input('"2"')
        r.input('"0"')
        r.input('"w"')
        self.assertEqual(44, r.line_cursor)
        r.input('"2"')
        r.input('"W"')
        self.assertEqual(48, r.line_cursor)

    def test_motion_end(self):
        """motions: lowercase mode is alpha, digit and _, uppercase is delim by spaces
        e/E: to end of short/long word"""
        r = ViModeTest()
        r._set_line("  abc_123  --def--456.789  x")
        r.input("Escape")
        r.input('"0"')
        r.input('"e"')
        self.assertEqual(8, r.line_cursor)
        r.input('"e"')
        self.assertEqual(12, r.line_cursor)
        r.input('"e"')
        self.assertEqual(15, r.line_cursor)
        r.input('"E"')
        self.assertEqual(24, r.line_cursor)

    def test_motion_end_multiplier(self):
        r = ViModeTest()
        r._set_line("ab cd ef gh ij kl mn op qr st uv wx yz")
        r.input("Escape")
        r.input('"0"')
        r.input('"3"')
        r.input('"e"')
        self.assertEqual(7, r.line_cursor)
        r.input('"4"')
        r.input('"E"')
        self.assertEqual(19, r.line_cursor)

    def test_motion_backward(self):
        """motions: lowercase mode is alpha, digit and _, uppercase is delim by spaces
        b/B: backward short/long word"""
        r = ViModeTest()
        r._set_line("abc_123  def--456.789  x")
        r.input("Escape")
        r.input('"$"')
        self.assertEqual(23, r.line_cursor)
        r.input('"b"')
        self.assertEqual(18, r.line_cursor)
        r.input('"b"')
        self.assertEqual(17, r.line_cursor)
        r.input('"B"')
        self.assertEqual(9, r.line_cursor)
        r.input('"B"')
        self.assertEqual(0, r.line_cursor)

    def test_motion_backward_multiplier(self):
        r = ViModeTest()
        r._set_line("ab cd ef gh ij kl mn op qr st uv wx yz")
        r.input("Escape")
        r.input('"$"')
        self.assertEqual(37, r.line_cursor)
        r.input('"3"')
        r.input('"b"')
        self.assertEqual(30, r.line_cursor)
        r.input('"5"')
        r.input('"b"')
        self.assertEqual(15, r.line_cursor)

    def test_motion_find_char_forward(self):
        r = ViModeTest()
        r._set_line("abc_123  def--456.789  x")
        r.input("Escape")
        r.input('"0"')
        r.input('"f"')
        self.assertEqual(0, r.line_cursor)
        r.input('"c"')
        self.assertEqual(2, r.line_cursor)

    def test_motion_find_char_backward(self):
        r = ViModeTest()
        r._set_line("abc_123  def--456.789  x")
        r.input("Escape")
        r.input('"$"')
        self.assertEqual(23, r.line_cursor)
        r.input('"F"')
        self.assertEqual(23, r.line_cursor)
        r.input('"c"')
        self.assertEqual(2, r.line_cursor)

    def test_motion_find_char_forward_multiplier(self):
        r = ViModeTest()
        r._set_line("ab cd ef 01 23 45 ab cd ef 01 23 45 ab cd ef 01 23 45")
        r.input("Escape")
        r.input('"0"')
        r.input('"2"')
        r.input('"f"')
        r.input('"0"')
        self.assertEqual(27, r.line_cursor)

    def test_motion_find_char_backward_multiplier(self):
        r = ViModeTest()
        r._set_line("ab cd ef 01 23 45 ab cd ef 01 23 45 ab cd ef 01 23 45")
        r.input("Escape")
        r.input('"$"')
        self.assertEqual(52, r.line_cursor)
        r.input('"2"')
        r.input('"F"')
        r.input('"0"')
        self.assertEqual(27, r.line_cursor)

    def test_motion_find_char_again(self):
        r = ViModeTest()
        r._set_line("1234512345123451234512345")
        r.input("Escape")
        r.input('"0"')
        r.input('"2"')
        r.input('"f"')
        r.input('"3"')
        self.assertEqual(7, r.line_cursor)
        r.input('";"')
        self.assertEqual(12, r.line_cursor)
        r.input('"2"')
        r.input('";"')
        self.assertEqual(22, r.line_cursor)
        r.input('","')
        self.assertEqual(17, r.line_cursor)
        r.input('"2"')
        r.input('","')
        self.assertEqual(7, r.line_cursor)

    def test_motion_find_char_opposite(self):
        r = ViModeTest()
        r._set_line("1234512345123451234512345")
        r.input("Escape")
        r.input('"$"')
        r.input('"2"')
        r.input('"F"')
        r.input('"3"')
        self.assertEqual(17, r.line_cursor)
        r.input('";"')
        self.assertEqual(12, r.line_cursor)
        r.input('"2"')
        r.input('";"')
        self.assertEqual(2, r.line_cursor)
        r.input('","')
        self.assertEqual(7, r.line_cursor)
        r.input('"2"')
        r.input('","')
        self.assertEqual(17, r.line_cursor)
        r.input('"2"')
        r.input('","')
        self.assertEqual(17, r.line_cursor)

    def test_motion_to_char_forward(self):
        r = ViModeTest()
        r._set_line("abc_123  def--456.789  x")
        r.input("Escape")
        r.input('"0"')
        r.input('"t"')
        self.assertEqual(0, r.line_cursor)
        r.input('"c"')
        self.assertEqual(1, r.line_cursor)

    def test_motion_to_char_backward(self):
        r = ViModeTest()
        r._set_line("abc_123  def--456.789  x")
        r.input("Escape")
        r.input('"$"')
        self.assertEqual(23, r.line_cursor)
        r.input('"T"')
        self.assertEqual(23, r.line_cursor)
        r.input('"c"')
        self.assertEqual(3, r.line_cursor)

    def test_motion_to_char_forward_multiplier(self):
        r = ViModeTest()
        r._set_line("ab cd ef 01 23 45 ab cd ef 01 23 45 ab cd ef 01 23 45")
        r.input("Escape")
        r.input('"0"')
        r.input('"2"')
        r.input('"t"')
        r.input('"0"')
        self.assertEqual(26, r.line_cursor)

    def test_motion_to_char_backward_multiplier(self):
        r = ViModeTest()
        r._set_line("ab cd ef 01 23 45 ab cd ef 01 23 45 ab cd ef 01 23 45")
        r.input("Escape")
        r.input('"$"')
        self.assertEqual(52, r.line_cursor)
        r.input('"2"')
        r.input('"T"')
        r.input('"0"')
        self.assertEqual(28, r.line_cursor)

    def test_delete_word(self):
        r = ViModeTest()
        r._set_line("abc de fghi jkl mnopq rst")
        r.input("Escape")
        r.input('"0"')
        r.input('"d"')
        r.input('"w"')
        self.assertEqual(0, r.line_cursor)
        self.assertEqual(r.line, "de fghi jkl mnopq rst")
        r.input('"d"')
        r.input('"2"')
        r.input('"w"')
        self.assertEqual(0, r.line_cursor)
        self.assertEqual(r.line, "jkl mnopq rst")
        r.input('"2"')
        r.input('"d"')
        r.input('"w"')
        self.assertEqual(0, r.line_cursor)
        self.assertEqual(r.line, "rst")

    def test_delete_word_two_multipliers(self):
        r = ViModeTest()
        r._set_line("abc de fghi jkl mnopq rst uv wx yz")
        r.input("Escape")
        r.input('"0w"')
        r.input('"2d3w"')
        self.assertEqual(4, r.line_cursor)
        self.assertEqual(r.line, "abc wx yz")

    def test_delete_find_char_forward_two_multipliers(self):
        r = ViModeTest()
        r._set_line(
            "0123456789012345678901234567890123456789012345678901234567890123456789"
        )
        r.input("Escape")
        r.input('"0"')
        r.input('"2d3f4"')
        self.assertEqual(r.line, "567890123456789")

    def test_delete_end_of_line(self):
        r = ViModeTest()
        r._set_line("abc de fghi jkl mnopq rst uv wx yz")
        r.input("Escape")
        r.input('"0w"')
        r.input('"D"')
        self.assertEqual(r.line, "abc ")

    def test_two_lines(self):
        r = ViModeTest()
        r.input('"abcdef"')
        self.assertEqual(r.line, "abcdef")
        r.input("Escape")
        r.input('"0iqq"')
        self.assertEqual(r.line, "qqabcdef")
        r.input("Return")
        self.assertEqual(r.line, "")
        r.input('"xyz"')
        self.assertEqual(r.line, "xyz")
