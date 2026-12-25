"""Tests of TestsKeyinfo."""

import unittest

from ..common_event import keytext_to_keyinfo_and_event


class TestsKeyinfo(unittest.TestCase):
    def test_keyinfo(self):
        _, event = keytext_to_keyinfo_and_event('"d"')
        self.assertEqual("d", event.char)
        _, event = keytext_to_keyinfo_and_event('"D"')
        self.assertEqual("D", event.char)
        _, event = keytext_to_keyinfo_and_event('"$"')
        self.assertEqual("$", event.char)
        _, event = keytext_to_keyinfo_and_event("Escape")
        self.assertEqual("\x1b", event.char)
